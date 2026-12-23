#!/usr/bin/env python3
"""Stage contract Inputs tables expose an optional Section/Scope column.

Upstream ICM routes agents to relevant sections of large reference files, not
just whole files. CLAD's stage contracts keep their closed-input list while
allowing each row to name a section or default to `Full file`.
"""

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GENERIC_TEMPLATE = REPO_ROOT / "templates" / "stage-CONTEXT.md"
STAGE_TEMPLATE_ROOTS = (
    REPO_ROOT / "templates" / "feature-skeleton",
    REPO_ROOT / "examples" / "UC-00-login",
    REPO_ROOT / "features" / "_system",
)


def stage_contracts():
    paths = [GENERIC_TEMPLATE]
    for root in STAGE_TEMPLATE_ROOTS:
        for path in sorted(root.rglob("CONTEXT.md")):
            text = path.read_text(encoding="utf-8")
            if "## Inputs" in text:
                paths.append(path)
    return paths


def input_table_rows(text):
    """Return parsed rows from the first markdown table after `## Inputs`."""
    lines = text.splitlines()
    try:
        start = lines.index("## Inputs")
    except ValueError:
        return None, []
    header = None
    rows = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        rows.append(cells)
    return header, rows


class StageContractTemplateTests(unittest.TestCase):

    def test_stage_input_tables_have_section_scope_column(self):
        offenders = []
        for path in stage_contracts():
            header, rows = input_table_rows(path.read_text(encoding="utf-8"))
            rel = path.relative_to(REPO_ROOT)
            if header != ["Path", "Layer", "Section/Scope", "Why"]:
                offenders.append(f"{rel}: unexpected Inputs header {header!r}")
                continue
            for row in rows:
                if len(row) != 4 or not row[2]:
                    offenders.append(f"{rel}: missing Section/Scope in row {row!r}")
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_generic_template_documents_full_file_default(self):
        text = GENERIC_TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("Section/Scope", text)
        self.assertIn("`Full file`", text)


if __name__ == "__main__":
    unittest.main()
