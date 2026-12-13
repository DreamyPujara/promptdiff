#!/usr/bin/env python3
"""promptdiff: compare two local prompt templates offline."""
import argparse
import json
import re
import sys
from pathlib import Path

VAR_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def variables(text):
    return sorted(set(VAR_RE.findall(text)))


def sections(text):
    """Return {heading: body} for markdown-like headings; preface is ignored."""
    found = {}
    current = None
    buf = []
    for line in text.splitlines():
        m = HEAD_RE.match(line)
        if m:
            if current is not None:
                found[current] = "\n".join(buf).strip()
            current = m.group(2).strip().lower()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        found[current] = "\n".join(buf).strip()
    return found


def compare(old_text, new_text):
    old_vars, new_vars = set(variables(old_text)), set(variables(new_text))
    old_secs, new_secs = sections(old_text), sections(new_text)
    changed = sorted(
        name for name in (old_secs.keys() & new_secs.keys())
        if old_secs[name] != new_secs[name]
    )
    result = {
        "variables": {
            "kept": sorted(old_vars & new_vars),
            "removed": sorted(old_vars - new_vars),
            "added": sorted(new_vars - old_vars),
        },
        "sections": {
            "kept": sorted(old_secs.keys() & new_secs.keys()),
            "removed": sorted(old_secs.keys() - new_secs.keys()),
            "added": sorted(new_secs.keys() - old_secs.keys()),
            "changed": changed,
        },
    }
    result["compatible"] = not result["variables"]["removed"]
    return result


def format_text(report):
    v, s = report["variables"], report["sections"]
    lines = ["compatible: " + ("yes" if report["compatible"] else "no")]
    for label in ("removed", "added", "kept"):
        vals = ", ".join(v[label]) if v[label] else "-"
        lines.append(f"variables {label}: {vals}")
    for label in ("removed", "added", "changed"):
        vals = ", ".join(s[label]) if s[label] else "-"
        lines.append(f"sections {label}: {vals}")
    return "\n".join(lines)


def _escape_markdown_cell(value):
    return value.replace("\\", "\\\\").replace("|", "\\|")


def _cell(values):
    return ", ".join(_escape_markdown_cell(v) for v in values) if values else "-"


def format_markdown(report):
    """Return a deterministic Markdown report for reviews and snapshot tests."""
    v, s = report["variables"], report["sections"]
    status = "yes" if report["compatible"] else "no"
    lines = [
        "# promptdiff report",
        "",
        f"**Compatible:** {status}",
        "",
        "## Variables",
        "",
        "| status | names |",
        "| --- | --- |",
    ]
    for label in ("removed", "added", "kept"):
        lines.append(f"| {label} | {_cell(v[label])} |")
    lines += [
        "",
        "## Sections",
        "",
        "| status | headings |",
        "| --- | --- |",
    ]
    for label in ("removed", "added", "changed", "kept"):
        lines.append(f"| {label} | {_cell(s[label])} |")
    return "\n".join(lines)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare two local prompt templates for variable compatibility."
    )
    parser.add_argument("old", help="old prompt template path")
    parser.add_argument("new", help="new prompt template path")
    out = parser.add_mutually_exclusive_group()
    out.add_argument("--json", action="store_true", help="print machine-readable JSON")
    out.add_argument("--markdown", action="store_true", help="print deterministic Markdown")
    args = parser.parse_args(argv)
    report = compare(read(args.old), read(args.new))
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.markdown:
        print(format_markdown(report))
    else:
        print(format_text(report))
    return 0 if report["compatible"] else 2


if __name__ == "__main__":
    sys.exit(main())
