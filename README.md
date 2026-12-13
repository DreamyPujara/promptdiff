# promptdiff

`promptdiff` is a tiny offline CLI for prompt authors who keep local template files and need to know whether a proposed edit breaks callers that still provide the old variables.

## User problem

A prompt template may contain variables like `{{customer_name}}` and instruction sections like `## Rules`. Removing a variable is often a breaking change; changing a section is review-worthy. This first version reports both without network access or external packages.

## Run

```bash
python tool.py old_prompt.md new_prompt.md
python tool.py old_prompt.md new_prompt.md --json
python tool.py old_prompt.md new_prompt.md --markdown
```

Exit code is `0` when no old variables were removed and `2` when the new prompt is incompatible.

## Runnable demo

```bash
printf '# Task\nWrite in {{language}} for {{name}}.\n' > /tmp/old_prompt.md
printf '# Task\nWrite clearly for {{name}}.\n## Tone | Safety\nBe calm.\n' > /tmp/new_prompt.md
python tool.py /tmp/old_prompt.md /tmp/new_prompt.md --markdown
```

The demo reports `language` as removed, marks compatibility as `no`, and escapes `Tone | Safety` so the Markdown table remains readable.

## Metrics shown

- variables: kept, added, removed
- sections: added, removed, changed
- compatibility: `yes` only when no old variable disappeared

## Demo fixture

`examples/snapshot.json` is a compact expected JSON report shape used for review and tests. `--markdown` prints the same deterministic findings as a small review document with stable table order.

## Tradeoffs and non-goals

- Markdown heading parsing is intentionally simple: lines starting with `#` define sections.
- Variable syntax is only `{{name}}` with letters, numbers, and underscores.
- Markdown output is for human review, not a full CommonMark renderer.
- No semantic judgment, LLM calls, git integration, or prompt scoring.

## AI assistance and limitations

This code was generated with AI assistance. Review it before relying on it for release gates. Repository files are treated as data, and the tool performs only local file reads.
