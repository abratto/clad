#!/usr/bin/env python3
"""Validate CLAD's Agent Skills against the canonical agentskills.io format.

Checks the `.agents/skills/` tree: one `SKILL.md` per skill folder, valid
frontmatter (`name` matches folder, lowercase/hyphenated, <=64 chars;
`description` non-empty and <=1024 chars), concise body (<=500 lines), and
that every stage contract `Skill:` entry resolves to an existing skill.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPO_ROOT / ".agents" / "skills"
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_ENTRY_RE = re.compile(r"Skill:\s*`([a-z0-9-]+)`")
CONTRACT_ROOTS = (
    REPO_ROOT / "templates" / "feature-skeleton",
    REPO_ROOT / "examples" / "UC-00-login",
    REPO_ROOT / "features" / "_system",
)


def parse_skill(path):
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, None, text
    frontmatter, body = match.groups()
    name = re.search(r"^name:\s*(.+?)\s*$", frontmatter, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+?)\s*$", frontmatter, re.MULTILINE)
    return (
        name.group(1).strip().strip("\"'") if name else None,
        desc.group(1).strip().strip("\"'") if desc else None,
        body,
    )


class AgentSkillsFormatTests(unittest.TestCase):

    def test_skills_root_exists_and_each_folder_has_skill_md(self):
        self.assertTrue(SKILLS_ROOT.is_dir(),
                        f"missing canonical skills root: {SKILLS_ROOT}")
        skill_dirs = sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir())
        self.assertTrue(skill_dirs, "no skill directories found")
        for directory in skill_dirs:
            self.assertTrue((directory / "SKILL.md").is_file(),
                            f"{directory.name}: missing SKILL.md")

    def test_frontmatter_name_description_and_body_limits(self):
        offenders = []
        for directory in sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir()):
            path = directory / "SKILL.md"
            if not path.is_file():
                continue
            name, description, body = parse_skill(path)
            if name is None or description is None:
                offenders.append(f"{directory.name}: missing or unparseable frontmatter")
                continue
            if name != directory.name:
                offenders.append(
                    f"{directory.name}: name {name!r} does not match directory")
            if len(name) > 64 or not NAME_RE.fullmatch(name):
                offenders.append(f"{directory.name}: invalid skill name {name!r}")
            if not description or len(description) > 1024:
                offenders.append(
                    f"{directory.name}: description length {len(description)}")
            if "Use when" not in description:
                offenders.append(
                    f"{directory.name}: description does not state when to use the skill")
            line_count = len(body.splitlines())
            if line_count > 500:
                offenders.append(
                    f"{directory.name}: SKILL.md body {line_count} lines > 500")
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_stage_skill_entries_resolve_to_canonical_skills(self):
        missing = []
        for root in CONTRACT_ROOTS:
            for path in sorted(root.rglob("CONTEXT.md")):
                text = path.read_text(encoding="utf-8")
                for name in SKILL_ENTRY_RE.findall(text):
                    skill = SKILLS_ROOT / name / "SKILL.md"
                    if not skill.is_file():
                        missing.append(
                            f"{path.relative_to(REPO_ROOT)} -> {name}")
                    else:
                        parsed_name, _, _ = parse_skill(skill)
                        if parsed_name != name:
                            missing.append(
                                f"{path.relative_to(REPO_ROOT)} -> {name} "
                                f"(frontmatter name {parsed_name!r})")
        self.assertEqual(missing, [], "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
