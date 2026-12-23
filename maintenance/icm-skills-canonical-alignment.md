# Maintenance change — `icm-skills-canonical-alignment`

- **Rulebook:** `methodology/core/ITERATIVE_CHANGES.md`
- **Change class:** `platform`
- **Status:** `closed`
- **Affected profile(s):** `all profiles` (methodology, templates, skills, quality-gate tests)
- **Feature-contract impact:** `preserved`
- **Design gate:** `approved`
- **Evidence gate:** `approved`
- **Change summary:** Align CLAD's ICM and Agent Skills usage with current upstream conventions: optional section-scoped inputs in stage contracts, `.agents/skills/` discovery layout, mechanical skill-format validation, and the corrected ICM repository citation.
- **Dependent re-entry:** `none`

## Mechanism

Documentation, template, skill-layout, and quality-gate-test changes only;
no engine, profile, runtime, or observable feature contract is changed.

- Stage contract templates add an optional `Section/Scope` column to `Inputs`, defaulting to `Full file`, so long shared references can be loaded by section while preserving the closed-input rule — enforced by `quality-gate/tests/test_stage_contract_templates.py#StageContractTemplateTests`.
- Agent Skills move from `skills/<name>/SKILL.md` to the cross-client project convention `.agents/skills/<name>/SKILL.md`; all stage contracts, adapters, docs, and quality-gate references follow the single canonical tree — the format and stage-entry invariants are enforced by `quality-gate/tests/test_skills_format.py#AgentSkillsFormatTests`, and link scanning includes the new tree via `quality-gate/verify_links.py#TRACKED_DIRS`.
- The dead ICM repository URL is updated in `README.md`, `methodology/reference/CITATIONS.md`, and `NOTICE`.

## Contract impact

| Invariant | Status | Evidence or re-entry |
|---|---|---|
| Action outcomes and response contracts | preserved | No feature artefact, action, outcome, or runtime contract changes; workflow documentation and skill packaging only. |
| Action ordering and sync deduplication | preserved | No sync or engine change. |
| Flow-token lineage | preserved | No runtime or flow-token change. |
| Storage/retention semantics | preserved | No storage or profile change. |

## Impact matrix

| Surface | Touched? | How |
|---|---|---|
| Engine or profile contract documentation | yes | `AGENTS.md`, `methodology/implementation/STAGES.md`, `README.md`, `methodology/reference/CITATIONS.md`, `NOTICE`, and stage contract templates. |
| Profile configuration or deployment files | no | No configuration or deployment change. |
| Engine/runtime implementation | no | No engine or runtime source change. |
| Profile tests | yes | Add quality-gate regression coverage for Agent Skills format and stage skill references. |
| UC artefact chain | no | No feature artefact is rewritten; existing feature templates keep working with a default `Full file` scope. |

## Test matrix

| Invariant | Test level | Command or test | Status | Evidence |
|---|---|---|---|---|
| Stage input templates carry optional `Section/Scope` with `Full file` default | unit | new quality-gate template test | pass | 2026-12-21: `test_stage_contract_templates.py` (2 passed). |
| All Agent Skills satisfy canonical frontmatter, naming, length, and description constraints | unit | new quality-gate skills-format test | pass | 2026-12-21: `test_skills_format.py` (3 passed). |
| Every stage `Skill:` entry resolves to a skill under `.agents/skills/` | integration | new quality-gate skills-format test | pass | 2026-12-21: `test_skills_format.py` passed. |
| Documentation links and skill references remain valid | integration | `python3 quality-gate/verify_links.py` and `python3 quality-gate/verify_artefacts.py` | pass | 2026-12-21: 406 links across 137 docs resolved; artefact pipeline intact. |
| Existing quality-gate suite remains green | integration | `python3 -m pytest quality-gate/tests -q` | pass | 2026-12-21: 671 passed. |
| ICM citation no longer points at the dead repository URL | documentation | review of `README.md`, `CITATIONS.md`, `NOTICE` | pass | 2026-12-21: all three point at `RinDig/Interpretable-Context-Methodology`; old URL only in historical records. |

## Gates

### Design gate

Approved in-conversation on 2026-12-21 for optional section routing,
`.agents/skills/` canonical layout, skill-format CI coverage, and citation
fix. `./clad approve-maintenance icm-skills-canonical-alignment design`
recorded the approval; record set to `active`.

### Evidence gate

Approved in-conversation on 2026-12-23 after the completed test matrix and
diff passed. `./clad approve-maintenance icm-skills-canonical-alignment evidence`
recorded the approval; record set to `closed` and committed with the change.

## Notes

- Backwards-compatible for feature artefacts and existing stage contracts: `Section/Scope` is optional and defaults to `Full file`.
- One canonical skills tree; no duplicated skill copies or symlink dependency.
- Rollback: revert the documentation, template, skill-layout, and test changes.
