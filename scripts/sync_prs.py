#!/usr/bin/env python3
"""Minimal stdlib-only sync & check script for README.md merged PRs marker block."""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
CONFIG_PATH = ROOT / "data" / "prs.toml"

START_MARKER = "<!-- START:MERGED_PRS -->"
END_MARKER = "<!-- END:MERGED_PRS -->"
USER_AGENT = "3y3y3y-huaiji-profile-sync/1.0"
BORS_LOGIN = "mathlib-bors[bot]"
BORS_PATTERNS = (
    re.compile(r"\bpull request successfully merged\b", re.IGNORECASE),
    re.compile(r"\bmerged\b.*\bmaster\b", re.IGNORECASE),
)


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    with path.open("rb") as f:
        data = tomllib.load(f)
    if not isinstance(data.get("upstream_prs"), list):
        raise ValueError("data/prs.toml must define [[upstream_prs]]")
    return data


def _gh_get(url: str, token: str | None) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _bors_confirmed(repo: str, number: int, token: str | None) -> bool:
    comments = _gh_get(
        f"https://api.github.com/repos/{repo}/issues/{number}/comments?per_page=100",
        token,
    )
    if not isinstance(comments, list):
        return False
    for c in comments:
        login = (c.get("user") or {}).get("login")
        body = c.get("body") or ""
        if login == BORS_LOGIN and any(p.search(body) for p in BORS_PATTERNS):
            return True
    return False


def fetch_merged_prs(config: dict[str, Any], token: str | None) -> list[dict[str, str]]:
    bors_repos = set(config.get("bors_repos") or [])
    rows: list[dict[str, str]] = []
    for entry in config["upstream_prs"]:
        repo = str(entry["repo"])
        number = int(entry["number"])
        pr = _gh_get(f"https://api.github.com/repos/{repo}/pulls/{number}", token)
        title = " ".join(str(pr.get("title") or "").split())
        html_url = str(pr.get("html_url") or f"https://github.com/{repo}/pull/{number}")

        if pr.get("merged_at"):
            status = "Merged"
        elif repo in bors_repos and _bors_confirmed(repo, number, token):
            status = "Merged (Bors)"
        else:
            continue

        rows.append(
            {
                "repo": repo,
                "number": str(number),
                "url": html_url,
                "status": status,
                "title": title,
            }
        )
    return rows


def render_pr_table(rows: list[dict[str, str]]) -> str:
    lines = [
        "| PR | Status | Summary |",
        "| --- | --- | --- |",
    ]
    for r in rows:
        safe_title = re.sub(r"(?<!\\)\|", r"\\|", r["title"])
        lines.append(
            f"| [{r['repo']}#{r['number']}]({r['url']}) | {r['status']} | {safe_title} |"
        )
    return "\n".join(lines)


def replace_marker_block(text: str, replacement: str) -> str:
    if text.count(START_MARKER) != 1 or text.count(END_MARKER) != 1:
        raise ValueError("README.md must contain exactly one START/END MERGED_PRS marker pair")
    start_idx = text.index(START_MARKER)
    end_idx = text.index(END_MARKER)
    if end_idx < start_idx:
        raise ValueError("END:MERGED_PRS marker appears before START:MERGED_PRS")
    before = text[: start_idx + len(START_MARKER)]
    after = text[end_idx:]
    return f"{before}\n{replacement}\n{after}"


def atomic_write(path: Path, content: str) -> None:
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".readme_tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def check_readme(text: str, config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if text.count(START_MARKER) != 1 or text.count(END_MARKER) != 1:
        errors.append("Missing or duplicate START/END MERGED_PRS markers")
    elif text.index(END_MARKER) < text.index(START_MARKER):
        errors.append("END:MERGED_PRS marker appears before START:MERGED_PRS")

    h1_lines = [ln for ln in text.splitlines() if re.match(r"^# [^#]", ln)]
    if len(h1_lines) != 1:
        errors.append(f"Expected exactly 1 H1 heading, found {len(h1_lines)}")

    for ln in text.splitlines():
        if ln.startswith("|") and ln.endswith("|"):
            cols = len(re.split(r"(?<!\\)\|", ln[1:-1]))
            if cols > 3:
                errors.append(f"Table row exceeds 3 columns ({cols}): {ln}")

    if "</summary>\n\n" not in text and "</summary>" in text:
        errors.append("Expected blank line after </summary>")
    if "\n\n</details>" not in text and "</details>" in text:
        errors.append("Expected blank line before </details>")

    for banned in config.get("retired_denylist") or []:
        if str(banned) in text:
            errors.append(f"Denylisted text found in README.md: {banned}")

    return errors


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "check"
    config = load_config()
    text = README_PATH.read_text(encoding="utf-8")

    if cmd == "check":
        errors = check_readme(text, config)
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print("OK: README.md passed offline checks.")
        return 0

    if cmd == "sync":
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        try:
            rows = fetch_merged_prs(config, token)
        except urllib.error.URLError as exc:
            print(f"ERROR: GitHub API request failed: {exc}", file=sys.stderr)
            return 1
        if not rows:
            print("ERROR: No merged PRs resolved; refusing to overwrite README.md", file=sys.stderr)
            return 1
        updated = replace_marker_block(text, render_pr_table(rows))
        errors = check_readme(updated, config)
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        if updated != text:
            atomic_write(README_PATH, updated)
            print(f"Updated README.md with {len(rows)} merged PRs.")
        else:
            print("Already up to date.")
        return 0

    print(f"Usage: {argv[0]} [check|sync]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
