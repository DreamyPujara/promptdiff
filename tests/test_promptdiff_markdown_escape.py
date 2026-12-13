import unittest

import tool


class MarkdownEscapeTests(unittest.TestCase):
    def test_section_heading_pipes_are_escaped_in_markdown_table(self):
        report = tool.compare(
            "# Task\nUse {{name}}.\n",
            "# Task\nUse {{name}}.\n## Tone | Safety\nBe calm.\n",
        )

        markdown = tool.format_markdown(report)

        self.assertIn("| added | tone \\| safety |", markdown)
        self.assertNotIn("| added | tone | safety |", markdown)
        self.assertTrue(report["compatible"])


if __name__ == "__main__":
    unittest.main()
