# Repository Operating Contract (`3y3y3y-huaiji/3y3y3y-huaiji`)

- Edit `README.md` directly for bio, links, projects, and the collapsed Chinese section.
- Only the block between `<!-- START:MERGED_PRS -->` and `<!-- END:MERGED_PRS -->` is auto-updated from the curated allowlist in `data/prs.toml` by `scripts/sync_prs.py` (stdlib-only Python 3.11+).
- Offline checks:
  - `python3 scripts/sync_prs.py check`
  - `python3 -m unittest discover -s tests`
- Keep `ci.yml` 100% offline/deterministic and all GitHub Actions pinned to 40-char commit SHAs.
- Never push directly to `main`, enable Discussions links (`has_discussions: false`), or add a `LICENSE` file without explicit owner approval.
- Keep Markdown tables ≤ 3 columns, keep one `#` H1 across the entire README, and keep a blank line after every `</summary>` and before every `</details>`.
