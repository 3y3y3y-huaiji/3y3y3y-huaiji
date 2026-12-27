"""Deterministic generator, fail-closed SSOT syncer, and CI verifier for 3y3y3y-huaiji profile.

Commands:
  sync          Fetch aixiv-research + GitHub caches with fail-closed & atomic writes.
  render        Render README.md deterministically from data/profile.toml + data/*_cache.json.
  check         100% offline gate: schema, drift, single H1, <details>, footnotes, denylist.
  probe-prs     Read-only GitHub Search discovery probe (never modifies tracked files).
  check-links   Non-blocking HTTP(S) check for links in README.md.
  check-zenodo  Verify all Zenodo DOIs in README.md via the official Zenodo REST API.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import os
import re
import sys
import tomllib
import urllib.parse
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import httpx
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PROFILE_PATH = ROOT_DIR / "data" / "profile.toml"
DEFAULT_AIXIV_CACHE_PATH = ROOT_DIR / "data" / "aixiv_cache.json"
DEFAULT_GITHUB_CACHE_PATH = ROOT_DIR / "data" / "github_cache.json"
DEFAULT_TEMPLATE_PATH = ROOT_DIR / "templates" / "README.md.j2"
DEFAULT_README_PATH = ROOT_DIR / "README.md"

ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")
AIXIV_ID_RE = re.compile(r"^\d{4}\.\d{5}$")
DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}):\s*")
SLUG_DATE_RE = re.compile(r"^(\d{4}-\d{2})-")
URL_RE = re.compile(r"https?://[^\s)\]>\"'`]+")
ZENODO_DOI_URL_RE = re.compile(r"^https?://doi\.org/10\.5281/zenodo\.(\d+)$")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
HTML_TAG_RE = re.compile(r"<[^>]+>")
CTRL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
SUMMARY_NO_BLANK_RE = re.compile(r"</summary>\r?\n(?!\r?\n)")
CLOSE_DETAILS_NO_BLANK_RE = re.compile(r"(?<!\n)\r?\n</details>")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([^\]]+)\]:", re.MULTILINE)
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]]+)\](?!:)")
MAX_SHRINK_RATIO = 0.20


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProfileMeta(StrictModel):
    name_zh: str
    name_en: str
    handle: str
    alias_zh: str
    orcid: str
    email: str
    blog_url: HttpUrl
    blog_label: str
    ssot_repo: str
    ssot_branch: str = "main"
    primary_release_repo: str
    bors_repos: list[str] = Field(default_factory=list)
    search_exclude_owners: list[str] = Field(default_factory=list)
    retired_denylist: list[str] = Field(default_factory=list)

    @field_validator("orcid")
    @classmethod
    def validate_orcid(cls, value: str) -> str:
        if not ORCID_RE.match(value):
            raise ValueError(f"Invalid ORCID format: {value!r}")
        return value


class StandalonePaper(StrictModel):
    slug: str
    title: str
    date: str
    url: HttpUrl
    aixiv_id: str | None = None
    zenodo_doi: str | None = None

    @field_validator("aixiv_id")
    @classmethod
    def validate_aixiv_id(cls, value: str | None) -> str | None:
        if value is not None and not AIXIV_ID_RE.match(value):
            raise ValueError(f"Invalid aiXiv ID format: {value!r}")
        return value

    @field_validator("zenodo_doi")
    @classmethod
    def validate_doi(cls, value: str | None) -> str | None:
        if value is not None and not DOI_RE.match(value):
            raise ValueError(f"Invalid DOI format: {value!r}")
        return value


class TrackedPR(StrictModel):
    repo: str
    number: int = Field(gt=0)


class ProfileConfig(StrictModel):
    profile: ProfileMeta
    standalone_papers: list[StandalonePaper] = Field(default_factory=list)
    upstream_prs: list[TrackedPR]


class CachedPaper(StrictModel):
    slug: str
    title: str
    date: str
    aixiv_id: str | None = None
    zenodo_doi: str | None = None
    repository_url: HttpUrl | None = None

    @field_validator("aixiv_id")
    @classmethod
    def validate_aixiv_id(cls, value: str | None) -> str | None:
        if value is not None and not AIXIV_ID_RE.match(value):
            raise ValueError(f"Invalid aiXiv ID format: {value!r}")
        return value

    @field_validator("zenodo_doi")
    @classmethod
    def validate_doi(cls, value: str | None) -> str | None:
        if value is not None and not DOI_RE.match(value):
            raise ValueError(f"Invalid DOI format: {value!r}")
        return value


class AixivCache(StrictModel):
    ssot_repo: str
    ssot_branch: str
    fetched_at: str
    papers: list[CachedPaper]


class CachedPR(StrictModel):
    repo: str
    number: int = Field(gt=0)
    url: HttpUrl
    title: str
    merge_method: Literal["github_merge", "bors"]
    merged_date: str | None = None


class GithubCache(StrictModel):
    release_repo: str
    latest_release_tag: str
    fetched_at: str
    upstream_prs: list[CachedPR]


@dataclass(frozen=True)
class LinkCheckResult:
    url: str
    status: int | None
    outcome: Literal["ok", "warn", "error"]
    detail: str


def sanitize_untrusted_text(raw: str) -> str:
    """Neutralize control chars, HTML tags/comments, and Markdown table/link breakout chars."""
    text = CTRL_CHAR_RE.sub(" ", raw)
    text = HTML_COMMENT_RE.sub("", text)
    text = HTML_TAG_RE.sub("", text)
    text = " ".join(text.split())
    for ch in ("\\", "|", "[", "]", "`", "<", ">"):
        text = text.replace(ch, f"\\{ch}" if ch in {"|", "[", "]"} else "")
    return text.strip()


def clean_paper_title_and_date(
    raw_title: str,
    raw_short_title: str | None,
    raw_date: str | None,
    slug: str,
) -> tuple[str, str]:
    candidate = (raw_short_title or raw_title).strip()
    date_match = DATE_PREFIX_RE.match(candidate)
    extracted_date: str | None = None
    if date_match:
        extracted_date = date_match.group(1)
        candidate = candidate[date_match.end() :].strip()
    if raw_date and raw_date.strip():
        date_val = raw_date.strip()[:10]
    elif extracted_date:
        date_val = extracted_date
    else:
        slug_match = SLUG_DATE_RE.match(slug)
        date_val = slug_match.group(1) if slug_match else "—"
    return (sanitize_untrusted_text(candidate), date_val)


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _today_iso() -> str:
    return dt.datetime.now(dt.UTC).date().isoformat()


def _github_headers() -> dict[str, str]:
    headers = {
        "User-Agent": "3y3y3y-huaiji-profile-manager/0.2",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(content, encoding="utf-8", newline="\n")
    os.replace(tmp_path, path)


def check_shrink_guard(prev_count: int, new_count: int, label: str, allow_shrink: bool) -> None:
    if prev_count <= 0:
        return
    if new_count == 0:
        raise RuntimeError(f"Refusing to shrink {label} from {prev_count} to 0.")
    if not allow_shrink and new_count < prev_count * (1.0 - MAX_SHRINK_RATIO):
        raise RuntimeError(
            f"Shrink guard triggered for {label}: {prev_count} -> {new_count} "
            f"(>{int(MAX_SHRINK_RATIO * 100)}% drop). Pass --allow-shrink to override."
        )


def load_profile_config(path: Path) -> ProfileConfig:
    return ProfileConfig.model_validate(tomllib.loads(path.read_text(encoding="utf-8")))


def load_aixiv_cache(path: Path) -> AixivCache:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run `profile_manager.py sync` first.")
    return AixivCache.model_validate(json.loads(path.read_text(encoding="utf-8")))


def load_github_cache(path: Path) -> GithubCache:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run `profile_manager.py sync` first.")
    return GithubCache.model_validate(json.loads(path.read_text(encoding="utf-8")))


def save_aixiv_cache(path: Path, cache: AixivCache) -> None:
    payload = AixivCache(
        ssot_repo=cache.ssot_repo,
        ssot_branch=cache.ssot_branch,
        fetched_at=cache.fetched_at,
        papers=sorted(cache.papers, key=lambda p: p.slug),
    )
    text = json.dumps(payload.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n"
    atomic_write_text(path, text)


def save_github_cache(path: Path, cache: GithubCache) -> None:
    payload = GithubCache(
        release_repo=cache.release_repo,
        latest_release_tag=cache.latest_release_tag,
        fetched_at=cache.fetched_at,
        upstream_prs=cache.upstream_prs,
    )
    text = json.dumps(payload.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n"
    atomic_write_text(path, text)


def verify_pr_merged(
    repo: str,
    pr_data: dict[str, Any],
    comments: Sequence[dict[str, Any]],
    bors_repos: Sequence[str],
) -> Literal["github_merge", "bors"] | None:
    """Return merge method only when merge is authoritatively verified."""
    if pr_data.get("merged_at"):
        return "github_merge"
    if repo in bors_repos and pr_data.get("state") == "closed":
        for comment in comments:
            user = comment.get("user")
            login = user.get("login") if isinstance(user, dict) else None
            body = str(comment.get("body") or "")
            if login in {"mathlib-bors[bot]", "bors[bot]"} and (
                "Pull request successfully merged" in body
            ):
                return "bors"
    return None


def _build_template_context(
    config: ProfileConfig,
    aixiv_cache: AixivCache,
    github_cache: GithubCache,
) -> dict[str, Any]:
    seen_dois: set[str] = set()
    doi_catalog: list[dict[str, str]] = []

    for paper in aixiv_cache.papers:
        if paper.zenodo_doi is None:
            continue
        if paper.zenodo_doi in seen_dois:
            raise ValueError(f"Duplicate Zenodo DOI in aixiv cache: {paper.zenodo_doi!r}")
        seen_dois.add(paper.zenodo_doi)
        title_url = (
            f"https://aixiv.online/abs/{paper.aixiv_id}"
            if paper.aixiv_id is not None
            else (
                str(paper.repository_url)
                if paper.repository_url is not None
                else f"https://doi.org/{paper.zenodo_doi}"
            )
        )
        safe_title = sanitize_untrusted_text(paper.title)
        doi_catalog.append(
            {
                "sort_key": paper.aixiv_id or paper.slug,
                "title_cell": f"[{safe_title}]({title_url})",
                "date_cell": sanitize_untrusted_text(paper.date),
                "doi_cell": f"[`{paper.zenodo_doi}`](https://doi.org/{paper.zenodo_doi})",
            }
        )

    for sp in config.standalone_papers:
        if sp.zenodo_doi is None:
            continue
        if sp.zenodo_doi in seen_dois:
            raise ValueError(f"Duplicate Zenodo DOI across sources: {sp.zenodo_doi!r}")
        seen_dois.add(sp.zenodo_doi)
        safe_title = sanitize_untrusted_text(sp.title)
        doi_catalog.append(
            {
                "sort_key": sp.aixiv_id or sp.slug,
                "title_cell": f"[{safe_title}]({sp.url})",
                "date_cell": sanitize_untrusted_text(sp.date),
                "doi_cell": f"[`{sp.zenodo_doi}`](https://doi.org/{sp.zenodo_doi})",
            }
        )

    doi_catalog.sort(key=lambda row: row["sort_key"], reverse=True)

    rendered_prs = [
        {
            "repo": pr.repo,
            "number": pr.number,
            "url": str(pr.url),
            "status_label": "Merged (Bors)" if pr.merge_method == "bors" else "Merged",
            "title_cell": sanitize_untrusted_text(pr.title),
        }
        for pr in github_cache.upstream_prs
    ]

    aixiv_doi_count = sum(1 for p in aixiv_cache.papers if p.zenodo_doi is not None)
    synced_date = max(aixiv_cache.fetched_at, github_cache.fetched_at)

    return {
        "profile": config.profile.model_dump(mode="json"),
        "latest_release_tag": sanitize_untrusted_text(github_cache.latest_release_tag),
        "aixiv_paper_count": len(aixiv_cache.papers),
        "aixiv_doi_count": aixiv_doi_count,
        "synced_date": synced_date,
        "upstream_prs": rendered_prs,
        "doi_catalog": doi_catalog,
    }


def render_readme(
    config: ProfileConfig,
    aixiv_cache: AixivCache,
    github_cache: GithubCache,
    template_path: Path,
) -> str:
    env = Environment(
        loader=FileSystemLoader(str(template_path.parent)),
        autoescape=False,
        trim_blocks=False,
        lstrip_blocks=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    rendered = env.get_template(template_path.name).render(
        _build_template_context(config, aixiv_cache, github_cache)
    )
    normalized = _normalize_newlines(rendered)
    return re.sub(r"\n{3,}", "\n\n", normalized).rstrip("\n") + "\n"


def validate_markdown_structure(content: str, denylist: Sequence[str] = ()) -> list[str]:
    issues: list[str] = []

    h1_lines = [line for line in content.splitlines() if line.startswith("# ")]
    if len(h1_lines) != 1:
        issues.append(f"Expected exactly 1 H1 heading, found {len(h1_lines)}.")

    if content.count("<details>") != content.count("</details>"):
        issues.append("Unbalanced <details> / </details> tags.")
    if SUMMARY_NO_BLANK_RE.search(content):
        issues.append("Every </summary> tag must be followed by a blank line for GFM.")
    if CLOSE_DETAILS_NO_BLANK_RE.search(content):
        issues.append("Every </details> tag must be preceded by a blank line for GFM.")

    # Verify footnotes are defined strictly outside <details> blocks and match refs.
    without_details = re.sub(r"<details>.*?</details>", "", content, flags=re.DOTALL)
    defs_all = set(FOOTNOTE_DEF_RE.findall(content))
    defs_outside = set(FOOTNOTE_DEF_RE.findall(without_details))
    refs_all = set(FOOTNOTE_REF_RE.findall(content))
    if defs_all != defs_outside:
        issues.append("Footnote definitions must be placed outside <details> blocks.")
    missing_defs = sorted(refs_all - defs_all)
    if missing_defs:
        issues.append(f"Footnote references missing definitions: {missing_defs}")
    unused_defs = sorted(defs_all - refs_all)
    if unused_defs:
        issues.append(f"Unused footnote definitions: {unused_defs}")

    # Enforce Markdown table column ceiling <= 3.
    for lineno, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = re.split(r"(?<!\\)\|", stripped[1:-1])
            if len(cells) > 3:
                issues.append(f"Line {lineno}: table has {len(cells)} columns (max 3).")

    for banned in denylist:
        if banned and banned in content:
            issues.append(f"Denied string found in README: {banned!r}")

    return issues


def validate_repo_denylist(root: Path, denylist: Sequence[str]) -> list[str]:
    issues: list[str] = []
    targets = [
        root / "templates" / "README.md.j2",
        root / "AGENTS.md",
    ]
    for path in targets:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for banned in denylist:
            if banned and banned in text:
                issues.append(f"Denied string {banned!r} found in {path.name}")
    # Ensure profile.toml does not reference retired terms outside retired_denylist itself.
    profile_path = root / "data" / "profile.toml"
    if profile_path.exists():
        raw_lines = profile_path.read_text(encoding="utf-8").splitlines()
        in_denylist = False
        for lineno, line in enumerate(raw_lines, start=1):
            stripped = line.strip()
            if stripped.startswith("retired_denylist"):
                in_denylist = True
                continue
            if in_denylist:
                if stripped == "]":
                    in_denylist = False
                continue
            for banned in denylist:
                if banned and banned in line:
                    issues.append(f"Denied string {banned!r} found in profile.toml:{lineno}")
    return issues


def extract_urls(markdown: str) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()
    for match in URL_RE.findall(markdown):
        url = match.rstrip(".,;:!?")
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def extract_zenodo_ids(markdown: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for url in extract_urls(markdown):
        match = ZENODO_DOI_URL_RE.match(url)
        if match and url not in seen:
            seen.add(url)
            found.append((url, match.group(1)))
    return found


async def sync_aixiv_ssot(config: ProfileConfig) -> AixivCache:
    repo = config.profile.ssot_repo
    branch = config.profile.ssot_branch
    tree_url = f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1"

    async with httpx.AsyncClient(
        timeout=20.0, headers=_github_headers(), follow_redirects=True
    ) as client:
        tree_resp = await client.get(tree_url)
        tree_resp.raise_for_status()
        tree_data = tree_resp.json()
        if tree_data.get("truncated") is True:
            raise RuntimeError(f"GitHub tree response for {repo}@{branch} was truncated.")
        manifest_paths = sorted(
            item["path"]
            for item in tree_data["tree"]
            if isinstance(item, dict)
            and isinstance(item.get("path"), str)
            and item["path"].startswith("papers/")
            and item["path"].endswith("/aixiv.json")
        )

        semaphore = asyncio.Semaphore(8)

        async def fetch_manifest(manifest_path: str) -> CachedPaper:
            slug = manifest_path.split("/")[1]
            raw_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{manifest_path}"
            async with semaphore:
                resp = await client.get(raw_url)
                resp.raise_for_status()
                data = resp.json()
            clean_title, clean_date = clean_paper_title_and_date(
                raw_title=str(data.get("title") or slug),
                raw_short_title=data.get("short_title")
                if isinstance(data.get("short_title"), str)
                else None,
                raw_date=data.get("date") if isinstance(data.get("date"), str) else None,
                slug=slug,
            )
            aixiv_id_raw = data.get("aixiv_id")
            aixiv_id = (
                str(aixiv_id_raw).strip()
                if isinstance(aixiv_id_raw, str) and aixiv_id_raw.strip()
                else None
            )
            doi_raw = data.get("zenodo_doi")
            zenodo_doi = (
                str(doi_raw).strip() if isinstance(doi_raw, str) and doi_raw.strip() else None
            )
            repo_url_raw = data.get("repository_url")
            repository_url = (
                str(repo_url_raw).strip()
                if isinstance(repo_url_raw, str) and repo_url_raw.strip()
                else None
            )
            return CachedPaper.model_validate(
                {
                    "slug": slug,
                    "title": clean_title,
                    "date": clean_date,
                    "aixiv_id": aixiv_id,
                    "zenodo_doi": zenodo_doi,
                    "repository_url": repository_url,
                }
            )

        papers = await asyncio.gather(*(fetch_manifest(p) for p in manifest_paths))

    return AixivCache(
        ssot_repo=repo,
        ssot_branch=branch,
        fetched_at=_today_iso(),
        papers=list(papers),
    )


async def sync_github_data(config: ProfileConfig) -> GithubCache:
    release_repo = config.profile.primary_release_repo
    bors_repos = config.profile.bors_repos

    async with httpx.AsyncClient(
        timeout=20.0, headers=_github_headers(), follow_redirects=True
    ) as client:
        rel_resp = await client.get(f"https://api.github.com/repos/{release_repo}/releases/latest")
        rel_resp.raise_for_status()
        latest_tag = str(rel_resp.json()["tag_name"]).strip()
        if not latest_tag:
            raise RuntimeError(f"Empty latest release tag for {release_repo}")

        verified_prs: list[CachedPR] = []
        for tracked in config.upstream_prs:
            pr_url = f"https://api.github.com/repos/{tracked.repo}/pulls/{tracked.number}"
            pr_resp = await client.get(pr_url)
            pr_resp.raise_for_status()
            pr_data = pr_resp.json()

            comments: list[dict[str, Any]] = []
            if not pr_data.get("merged_at") and tracked.repo in bors_repos:
                c_url = f"https://api.github.com/repos/{tracked.repo}/issues/{tracked.number}/comments?per_page=100"
                c_resp = await client.get(c_url)
                c_resp.raise_for_status()
                comments = list(c_resp.json())

            method = verify_pr_merged(tracked.repo, pr_data, comments, bors_repos)
            if method is None:
                raise RuntimeError(
                    f"Allowlisted PR {tracked.repo}#{tracked.number} is not verified merged."
                )

            title = str(pr_data.get("title") or "").strip()
            title = re.sub(r"^\[Merged by Bors\]\s*-\s*", "", title).strip()
            merged_at_raw = pr_data.get("merged_at")
            merged_date = str(merged_at_raw)[:10] if isinstance(merged_at_raw, str) else None
            verified_prs.append(
                CachedPR.model_validate(
                    {
                        "repo": tracked.repo,
                        "number": tracked.number,
                        "url": pr_data["html_url"],
                        "title": sanitize_untrusted_text(title),
                        "merge_method": method,
                        "merged_date": merged_date,
                    }
                )
            )

    return GithubCache(
        release_repo=release_repo,
        latest_release_tag=sanitize_untrusted_text(latest_tag),
        fetched_at=_today_iso(),
        upstream_prs=verified_prs,
    )


async def probe_candidate_prs(config: ProfileConfig) -> list[str]:
    known = {(pr.repo.lower(), pr.number) for pr in config.upstream_prs}
    terms = [f"is:pr is:merged author:{config.profile.handle}"]
    for owner in config.profile.search_exclude_owners:
        terms.append(f"-user:{owner}")
    query = " ".join(terms)
    url = f"https://api.github.com/search/issues?q={urllib.parse.quote(query)}&per_page=50"

    async with httpx.AsyncClient(
        timeout=20.0, headers=_github_headers(), follow_redirects=True
    ) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()

    if data.get("incomplete_results") is True:
        raise RuntimeError("GitHub Search API returned incomplete_results=true.")

    candidates: list[str] = []
    for item in data.get("items", []):
        repo = str(item.get("repository_url", "")).replace("https://api.github.com/repos/", "")
        number = int(item["number"])
        if (repo.lower(), number) in known:
            continue
        title = sanitize_untrusted_text(str(item.get("title") or ""))
        candidates.append(f"- `{repo}#{number}` — {title} ({item.get('html_url')})")
    return candidates


async def check_links(
    urls: Sequence[str], skip_zenodo: bool = False, concurrency: int = 8
) -> list[LinkCheckResult]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; 3y3y3y-huaiji-profile-check/0.2; "
            "+https://github.com/3y3y3y-huaiji/3y3y3y-huaiji)"
        ),
        "Accept": "text/html,application/xhtml+xml,application/json,*/*;q=0.8",
    }
    semaphore = asyncio.Semaphore(concurrency)

    async def probe(client: httpx.AsyncClient, url: str) -> LinkCheckResult:
        if skip_zenodo and ZENODO_DOI_URL_RE.match(url):
            return LinkCheckResult(
                url=url, status=None, outcome="ok", detail="Skipped (checked via check-zenodo)"
            )
        async with semaphore:
            try:
                resp = await client.head(url)
                if resp.status_code in {400, 403, 405, 501}:
                    resp = await client.get(url)
                code = resp.status_code
                if 200 <= code < 400:
                    return LinkCheckResult(url=url, status=code, outcome="ok", detail="OK")
                if code in {403, 429}:
                    return LinkCheckResult(
                        url=url,
                        status=code,
                        outcome="warn",
                        detail=f"HTTP {code} (possible bot challenge / rate limit)",
                    )
                return LinkCheckResult(url=url, status=code, outcome="error", detail=f"HTTP {code}")
            except httpx.HTTPError as exc:
                return LinkCheckResult(
                    url=url, status=None, outcome="error", detail=f"{type(exc).__name__}: {exc}"
                )

    async with httpx.AsyncClient(timeout=20.0, headers=headers, follow_redirects=True) as client:
        return list(await asyncio.gather(*(probe(client, u) for u in urls)))


async def check_zenodo_dois(pairs: Sequence[tuple[str, str]]) -> list[LinkCheckResult]:
    semaphore = asyncio.Semaphore(6)

    async def probe(client: httpx.AsyncClient, doi_url: str, record_id: str) -> LinkCheckResult:
        api_url = f"https://zenodo.org/api/records/{record_id}"
        async with semaphore:
            try:
                resp = await client.get(api_url)
                if resp.status_code == 200:
                    return LinkCheckResult(
                        url=doi_url, status=200, outcome="ok", detail="OK (Zenodo API)"
                    )
                return LinkCheckResult(
                    url=doi_url,
                    status=resp.status_code,
                    outcome="error",
                    detail=f"Zenodo API HTTP {resp.status_code}",
                )
            except httpx.HTTPError as exc:
                return LinkCheckResult(
                    url=doi_url,
                    status=None,
                    outcome="error",
                    detail=f"{type(exc).__name__}: {exc}",
                )

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        return list(await asyncio.gather(*(probe(client, u, rid) for u, rid in pairs)))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage 3y3y3y-huaiji GitHub profile README.")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE_PATH)
    parser.add_argument("--aixiv-cache", type=Path, default=DEFAULT_AIXIV_CACHE_PATH)
    parser.add_argument("--github-cache", type=Path, default=DEFAULT_GITHUB_CACHE_PATH)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE_PATH)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README_PATH)

    subparsers = parser.add_subparsers(dest="command", required=True)
    sync_p = subparsers.add_parser("sync", help="Sync aixiv-research and GitHub caches.")
    sync_p.add_argument("--allow-shrink", action="store_true")
    subparsers.add_parser("render", help="Render README.md from TOML + caches.")
    subparsers.add_parser("check", help="Run fully offline checks.")
    subparsers.add_parser("probe-prs", help="Read-only candidate upstream PR discovery.")
    link_p = subparsers.add_parser("check-links", help="Check HTTP(S) URLs in README.md.")
    link_p.add_argument("--skip-zenodo", action="store_true")
    link_p.add_argument("--strict-warn", action="store_true")
    subparsers.add_parser("check-zenodo", help="Verify Zenodo DOIs via REST API.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = load_profile_config(args.profile)

    if args.command == "sync":
        prev_aixiv = (
            len(load_aixiv_cache(args.aixiv_cache).papers) if args.aixiv_cache.exists() else 0
        )
        prev_prs = (
            len(load_github_cache(args.github_cache).upstream_prs)
            if args.github_cache.exists()
            else 0
        )
        new_aixiv = asyncio.run(sync_aixiv_ssot(config))
        check_shrink_guard(prev_aixiv, len(new_aixiv.papers), "aixiv_cache", args.allow_shrink)
        save_aixiv_cache(args.aixiv_cache, new_aixiv)

        new_github = asyncio.run(sync_github_data(config))
        check_shrink_guard(prev_prs, len(new_github.upstream_prs), "github_prs", args.allow_shrink)
        save_github_cache(args.github_cache, new_github)

        doi_count = sum(1 for p in new_aixiv.papers if p.zenodo_doi is not None)
        print(
            f"Synced aixiv ({len(new_aixiv.papers)} papers, {doi_count} DOI) "
            f"and GitHub ({new_github.latest_release_tag}, {len(new_github.upstream_prs)} PRs)."
        )
        return 0

    if args.command == "probe-prs":
        candidates = asyncio.run(probe_candidate_prs(config))
        if not candidates:
            print("No new candidate external merged PRs found.")
        else:
            print("Candidate external merged PRs (review manually before adding to profile.toml):")
            for line in candidates:
                print(line)
        return 0

    if args.command in {"check-links", "check-zenodo"}:
        markdown = args.readme.read_text(encoding="utf-8")
        if args.command == "check-zenodo":
            results = asyncio.run(check_zenodo_dois(extract_zenodo_ids(markdown)))
            label = "Zenodo DOIs"
        else:
            results = asyncio.run(check_links(extract_urls(markdown), skip_zenodo=args.skip_zenodo))
            label = "unique URLs"
        errors = [r for r in results if r.outcome == "error"]
        warns = [r for r in results if r.outcome == "warn"]
        for res in warns:
            print(f"WARN:  {res.url} -> {res.detail}")
        for res in errors:
            print(f"ERROR: {res.url} -> {res.detail}", file=sys.stderr)
        print(
            f"Checked {len(results)} {label}: "
            f"{len(results) - len(errors) - len(warns)} ok, "
            f"{len(warns)} warn, {len(errors)} error."
        )
        if errors or (getattr(args, "strict_warn", False) and warns):
            return 1
        return 0

    aixiv_cache = load_aixiv_cache(args.aixiv_cache)
    github_cache = load_github_cache(args.github_cache)
    expected = render_readme(config, aixiv_cache, github_cache, args.template)

    if args.command == "render":
        atomic_write_text(args.readme, expected)
        print(f"Rendered {args.readme} ({len(expected)} chars)")
        return 0

    if args.command == "check":
        issues = validate_markdown_structure(expected, config.profile.retired_denylist)
        issues.extend(
            validate_repo_denylist(args.profile.parent.parent, config.profile.retired_denylist)
        )
        if not args.readme.exists():
            issues.append(f"Missing {args.readme}; run `render` first.")
        else:
            actual = _normalize_newlines(args.readme.read_text(encoding="utf-8"))
            if actual != expected:
                issues.append(
                    f"{args.readme} is out of date with data caches. "
                    "Run `uv run python scripts/profile_manager.py render`."
                )
        if issues:
            for issue in issues:
                print(f"ERROR: {issue}", file=sys.stderr)
            return 1
        print(f"OK: {args.readme} passes all offline checks.")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
