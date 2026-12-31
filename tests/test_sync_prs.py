from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import sync_prs  # noqa: E402


class TestSyncPrs(unittest.TestCase):
    def test_replace_marker_block_preserves_surrounding_text(self) -> None:
        sample = (
            "# Title\n\nIntro\n\n"
            f"{sync_prs.START_MARKER}\nold\n{sync_prs.END_MARKER}\n\nFooter\n"
        )
        updated = sync_prs.replace_marker_block(sample, "| A | B | C |")
        self.assertIn("# Title\n\nIntro\n\n", updated)
        self.assertIn("| A | B | C |", updated)
        self.assertNotIn("\nold\n", updated)
        self.assertTrue(updated.endswith("\n\nFooter\n"))

    def test_replace_marker_block_rejects_missing_markers(self) -> None:
        with self.assertRaises(ValueError):
            sync_prs.replace_marker_block("# No markers here\n", "| A | B | C |")

    def test_render_pr_table_escapes_pipes(self) -> None:
        table = sync_prs.render_pr_table(
            [
                {
                    "repo": "foo/bar",
                    "number": "1",
                    "url": "https://github.com/foo/bar/pull/1",
                    "status": "Merged",
                    "title": "fix: a | b",
                }
            ]
        )
        self.assertIn("fix: a \\| b", table)

    def test_check_readme_passes_live_repo_readme(self) -> None:
        config = sync_prs.load_config()
        text = sync_prs.README_PATH.read_text(encoding="utf-8")
        self.assertEqual(sync_prs.check_readme(text, config), [])

    def test_check_readme_rejects_denylist(self) -> None:
        config = {"retired_denylist": ["BAD_TOKEN"]}
        text = (
            "# Title\n\n"
            f"{sync_prs.START_MARKER}\n| a | b | c |\n{sync_prs.END_MARKER}\n"
            "BAD_TOKEN\n"
        )
        errors = sync_prs.check_readme(text, config)
        self.assertTrue(any("BAD_TOKEN" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
