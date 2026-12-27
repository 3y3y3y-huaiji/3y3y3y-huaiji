# Repository Operating Contract (`3y3y3y-huaiji/3y3y3y-huaiji`)

- `README.md` is a generated artifact. Never edit it directly.
- Edit `data/profile.toml` (stable metadata & curated allowlists) or `templates/README.md.j2` (layout/copy).
- After edits, regenerate and run all offline gates:
  - `uv run python scripts/profile_manager.py render`
  - `uv run ruff check scripts tests`
  - `uv run ruff format --check scripts tests`
  - `uv run mypy scripts tests`
  - `uv run pytest`
  - `uv run python scripts/profile_manager.py check`
- Data sync boundaries:
  - `data/aixiv_cache.json` and `data/github_cache.json` are written by `sync` with fail-closed `truncated`/`incomplete_results` guards, shrink-ratio circuit breakers, and atomic `os.replace()`.
  - Upstream PRs come only from the curated allowlist in `data/profile.toml`, verified via REST (`merged_at != null` or `mathlib-bors[bot]` confirmation for `bors_repos`). Open/unmerged PRs are excluded.
  - GitHub Search (`probe-prs`) is strictly a read-only discovery probe written to Actions Step Summary; never auto-publish Search results.
- Keep `ci.yml` 100% offline/deterministic and all GitHub Actions pinned to 40-char commit SHAs.
- Because no `CI_BOT_TOKEN` is provisioned, `sync.yml` must run the full offline check suite inline before committing.
- Never push directly to `main`, enable Discussions links (`has_discussions: false`), or add a `LICENSE` file without explicit owner approval.
- Keep Markdown tables ≤ 3 columns, keep one `#` H1 across the entire README, keep a blank line after every `</summary>` and before every `</details>`, and keep all `[^n]` footnotes outside `<details>`.
