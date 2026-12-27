from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import profile_manager as pm


def _sample_config() -> pm.ProfileConfig:
    return pm.ProfileConfig.model_validate(
        {
            "profile": {
                "name_zh": "苏铭楷",
                "name_en": "MingKai Su",
                "handle": "3y3y3y-huaiji",
                "alias_zh": "安卓人",
                "orcid": "0009-0008-2312-6913",
                "email": "sumingkai1@outlook.com",
                "blog_url": "https://blog.sumingkai.de5.net/",
                "blog_label": "blog.sumingkai.de5.net",
                "ssot_repo": "androidpoeple-research-bot/aixiv-research",
                "primary_release_repo": "fermix-lang/fermix",
                "bors_repos": ["leanprover-community/mathlib4"],
                "retired_denylist": ["BANNED_TOKEN"],
            },
            "standalone_papers": [
                {
                    "slug": "mahler32",
                    "title": "Mahler 3/2 | Recursion",
                    "date": "2026-11",
                    "aixiv_id": "2611.03037",
                    "zenodo_doi": "10.5281/zenodo.24491264",
                    "url": "https://github.com/3y3y3y-huaiji/mahler32",
                }
            ],
            "upstream_prs": [
                {"repo": "leanprover-community/mathlib4", "number": 44798},
                {"repo": "ludocode/mpack", "number": 132},
            ],
        }
    )


def _sample_aixiv_cache() -> pm.AixivCache:
    return pm.AixivCache(
        ssot_repo="androidpoeple-research-bot/aixiv-research",
        ssot_branch="main",
        fetched_at="2026-12-27",
        papers=[
            pm.CachedPaper(
                slug="2026-12-sample",
                title="Sample Paper Title",
                date="2026-12",
                aixiv_id="2612.09079",
                zenodo_doi="10.5281/zenodo.25550061",
            ),
            pm.CachedPaper(
                slug="2026-12-no-doi",
                title="Draft Without DOI",
                date="2026-12",
                aixiv_id="2612.10260",
            ),
        ],
    )


def _sample_github_cache() -> pm.GithubCache:
    return pm.GithubCache.model_validate(
        {
            "release_repo": "fermix-lang/fermix",
            "latest_release_tag": "v1.0.0-beta.2",
            "fetched_at": "2026-12-27",
            "upstream_prs": [
                {
                    "repo": "leanprover-community/mathlib4",
                    "number": 44798,
                    "url": "https://github.com/leanprover-community/mathlib4/pull/44798",
                    "title": "style(Order/Heyting): rename inf_himp to inf_himp_self",
                    "merge_method": "bors",
                    "merged_date": None,
                },
                {
                    "repo": "ludocode/mpack",
                    "number": 132,
                    "url": "https://github.com/ludocode/mpack/pull/132",
                    "title": "Fix mpack_expect_str_match() on non-ASCII strings",
                    "merge_method": "github_merge",
                    "merged_date": "2026-12-25",
                },
            ],
        }
    )


def test_render_structure_single_h1_shared_catalog_and_footnotes() -> None:
    rendered = pm.render_readme(
        _sample_config(),
        _sample_aixiv_cache(),
        _sample_github_cache(),
        pm.DEFAULT_TEMPLATE_PATH,
    )
    assert pm.validate_markdown_structure(rendered, ["BANNED_TOKEN"]) == []
    assert "v1.0.0-beta.2" in rendered
    assert "Merged (Bors)" in rendered
    assert "2026-12:" not in rendered
    assert r"Mahler 3/2 \| Recursion" in rendered
    assert '<a id="doi-catalog"></a>' in rendered
    assert "## English" in rendered
    # Only one top-level H1 heading.
    assert len([line for line in rendered.splitlines() if line.startswith("# ")]) == 1
    # Count distinguishes total archived manifests (2) vs DOI-bearing cached entries (1).
    assert "当前归档 2 篇，其中 1 篇含 Zenodo DOI" in rendered  # noqa: RUF001
    # Total shared catalog has 1 cached DOI + 1 standalone DOI = 2.
    assert "共 2 篇" in rendered


def test_sanitize_untrusted_text_blocks_html_and_markdown_breakout() -> None:
    dirty = "Fix bug\n<!-- AUTO:END --> </details> | [evil](x) `cmd`"
    cleaned = pm.sanitize_untrusted_text(dirty)
    assert "<!--" not in cleaned
    assert "</details>" not in cleaned
    assert "`" not in cleaned
    assert "\n" not in cleaned
    assert r"\|" in cleaned
    assert r"\[" in cleaned
    assert r"\]" in cleaned


def test_clean_paper_title_and_date_strips_prefix() -> None:
    title, date = pm.clean_paper_title_and_date(
        raw_title="Full Title",
        raw_short_title="2026-12: Exact Anti-Ramsey ar*(7) = 17",
        raw_date=None,
        slug="2026-12-anti-ramsey",
    )
    assert title == "Exact Anti-Ramsey ar*(7) = 17"
    assert date == "2026-12"


def test_verify_pr_merged_bors_requires_bot_confirmation() -> None:
    bors_repos = ["leanprover-community/mathlib4"]
    # Title spoofing alone must be rejected.
    spoof = {"state": "closed", "merged_at": None, "title": "[Merged by Bors] - fake"}
    assert pm.verify_pr_merged(bors_repos[0], spoof, [], bors_repos) is None
    assert (
        pm.verify_pr_merged(
            bors_repos[0],
            spoof,
            [{"user": {"login": "random-user"}, "body": "Pull request successfully merged"}],
            bors_repos,
        )
        is None
    )
    # Authoritative mathlib-bors[bot] confirmation passes.
    assert (
        pm.verify_pr_merged(
            bors_repos[0],
            spoof,
            [
                {
                    "user": {"login": "mathlib-bors[bot]"},
                    "body": "Pull request successfully merged into master.",
                }
            ],
            bors_repos,
        )
        == "bors"
    )
    # Open PR always rejected.
    assert pm.verify_pr_merged("richgel999/miniz", {"state": "open"}, [], bors_repos) is None
    # Normal merged_at passes.
    assert (
        pm.verify_pr_merged(
            "ludocode/mpack",
            {"state": "closed", "merged_at": "2026-12-25T20:37:09Z"},
            [],
            bors_repos,
        )
        == "github_merge"
    )


def test_shrink_guard_blocks_zero_and_large_drop() -> None:
    with pytest.raises(RuntimeError, match="to 0"):
        pm.check_shrink_guard(25, 0, "aixiv_cache", allow_shrink=True)
    with pytest.raises(RuntimeError, match="Shrink guard"):
        pm.check_shrink_guard(25, 19, "aixiv_cache", allow_shrink=False)
    pm.check_shrink_guard(25, 19, "aixiv_cache", allow_shrink=True)
    pm.check_shrink_guard(25, 24, "aixiv_cache", allow_shrink=False)


def test_validate_markdown_structure_flags_footnotes_and_columns() -> None:
    bad = (
        "# Only H1\n\n"
        "Ref [^1] and [^2].\n\n"
        "| a | b | c | d |\n"
        "| --- | --- | --- | --- |\n"
        "| 1 | 2 | 3 | 4 |\n\n"
        "<details>\n"
        "<summary>Test</summary>\n"
        "[^1]: Inside details is illegal.\n"
        "</details>\n\n"
        "[^3]: Unused.\n"
    )
    issues = pm.validate_markdown_structure(bad, ["Only H1"])
    assert any("blank line" in i for i in issues)
    assert any("outside <details>" in i for i in issues)
    assert any("missing definitions" in i for i in issues)
    assert any("Unused footnote" in i for i in issues)
    assert any("4 columns" in i for i in issues)
    assert any("Denied string" in i for i in issues)


def test_duplicate_doi_and_invalid_orcid_rejected() -> None:
    with pytest.raises(ValidationError):
        pm.ProfileMeta.model_validate(
            {
                "name_zh": "苏铭楷",
                "name_en": "MingKai Su",
                "handle": "3y3y3y-huaiji",
                "alias_zh": "安卓人",
                "orcid": "invalid",
                "email": "a@example.com",
                "blog_url": "https://blog.sumingkai.de5.net/",
                "blog_label": "blog",
                "ssot_repo": "o/r",
                "primary_release_repo": "f/f",
            }
        )
    dup_cache = pm.AixivCache(
        ssot_repo="androidpoeple-research-bot/aixiv-research",
        ssot_branch="main",
        fetched_at="2026-12-27",
        papers=[
            pm.CachedPaper(
                slug="dup",
                title="Dup",
                date="2026-12",
                zenodo_doi="10.5281/zenodo.24491264",
            )
        ],
    )
    with pytest.raises(ValueError, match="Duplicate Zenodo DOI"):
        pm.render_readme(
            _sample_config(), dup_cache, _sample_github_cache(), pm.DEFAULT_TEMPLATE_PATH
        )


def test_atomic_write_and_zenodo_extraction(tmp_path: Path) -> None:
    target = tmp_path / "out.txt"
    pm.atomic_write_text(target, "hello\n")
    assert target.read_text(encoding="utf-8") == "hello\n"
    assert not target.with_suffix(".txt.tmp").exists()

    md = "See https://doi.org/10.5281/zenodo.25445877 and https://example.com"
    assert pm.extract_zenodo_ids(md) == [("https://doi.org/10.5281/zenodo.25445877", "25445877")]
