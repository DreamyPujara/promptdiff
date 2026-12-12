import unittest

import tool


OLD_PROMPT = """# Task
Greet {{name}} in {{language}}.

## Rules
Be concise.
"""

NEW_PROMPT = """# Task
Greet {{name}} warmly.

## Rules
Be concise and friendly.

## Tone
Warm.
"""


class MarkdownReportTests(unittest.TestCase):
    def test_markdown_report_is_deterministic_snapshot(self):
        report = tool.compare(OLD_PROMPT, NEW_PROMPT)

        self.assertEqual(
            tool.format_markdown(report),
            "# promptdiff report\n"
            "\n"
            "**Compatible:** no\n"
            "\n"
            "## Variables\n"
            "\n"
            "| status | names |\n"
            "| --- | --- |\n"
            "| removed | language |\n"
            "| added | - |\n"
            "| kept | name |\n"
            "\n"
            "## Sections\n"
            "\n"
            "| status | headings |\n"
            "| --- | --- |\n"
            "| removed | - |\n"
            "| added | tone |\n"
            "| changed | rules, task |\n"
            "| kept | rules, task |",
        )


if __name__ == "__main__":
    unittest.main()
