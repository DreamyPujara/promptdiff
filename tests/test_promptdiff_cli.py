import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tool


class PromptDiffTests(unittest.TestCase):
    def test_compare_flags_removed_variable_and_changed_section(self):
        old = "# Task\nSay hi to {{name}} in {{language}}.\n## Rules\nBe brief.\n"
        new = "# Task\nSay hi to {{name}}.\n## Rules\nBe warm.\n## Tone\nFriendly.\n"
        report = tool.compare(old, new)
        self.assertFalse(report["compatible"])
        self.assertEqual(report["variables"]["removed"], ["language"])
        self.assertEqual(report["variables"]["kept"], ["name"])
        self.assertEqual(report["sections"]["added"], ["tone"])
        self.assertEqual(report["sections"]["changed"], ["rules", "task"])

    def test_cli_json_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            old = Path(d) / "old.md"
            new = Path(d) / "new.md"
            old.write_text("# Task\nUse {{name}}.\n", encoding="utf-8")
            new.write_text("# Task\nUse {{name}} and {{day}}.\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "tool.py", str(old), str(new), "--json"],
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertTrue(data["compatible"])
        self.assertEqual(data["variables"]["added"], ["day"])

    def test_snapshot_fixture_matches_current_schema(self):
        data = json.loads(Path("examples/snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(data), ["compatible", "sections", "variables"])
        self.assertIn("removed", data["variables"])
        self.assertIn("changed", data["sections"])


if __name__ == "__main__":
    unittest.main()
