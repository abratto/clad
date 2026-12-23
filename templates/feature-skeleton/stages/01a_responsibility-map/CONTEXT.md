# Stage 01a — Responsibility map

## Why this stage exists

A clean human-review surface for *"are these the right concepts and do
they own the right things?"* — **before** any choreography or anatomy
is committed to paper. Without 01a the human reviews concept fan-out
(01b) and concept anatomy (02) at the same time, which doubles the
rework cost when a concept turns out to be wrong.

> **Completed example.** A worked instance of this stage's output is at
> [`../../../../examples/UC-00-login/stages/01a_responsibility-map/output/`](../../../../examples/UC-00-login/stages/01a_responsibility-map/output/) — read it if useful; it is illustrative, not a template.

**Feeds:**

- `responsibility-map.md` → 01b (only listed concepts and actions may appear in chains), 02 (each row's `Origin` decides whether the feature binds to a canonical concept or proposes an addition), 03a (one dependency-review card per concept).

**Agent stance for this stage:** resist the urge to draft full
signatures or coordination here. Names and one-line state only.

## Inputs

| Path | Layer | Section/Scope | Why |
|---|---|---|---|
| `../01_usecase/output/usecase.md` | 4 | Full file | Scenarios to cover |
| `../../../../features/_system/concepts-catalog.md` | 4 | Full file | Canonical vocabulary index — does the concept/action already exist? |
| `../../../../features/_system/concept-dependence.md` | 4 | Full file | App-level extrinsic graph — existing dependence claims |
| `../../../_system/stages/00_actor-goal/output/actors.md` | 4 | Full file | For cross-stage check |
| Skill: `clad-responsibility-mapping` | 3 | Full file | Responsibility map reference (see .agents/skills/ directory) |
| `../../../../methodology/architecture/CONCEPTS.md` | 3 | §"Is it a concept? — heuristics for agents" | What counts as a concept |
| `../../../../methodology/implementation/RULES.md` | 3 | §"R1. No concept imports or references another concept" | Hard rule R1 |
| `../../../../templates/responsibility-map.md` | 3 | Full file | Output template |

## Process

Identify the concepts the feature requires (one user-facing capability
each). Produce a single flat table with one row per concept: name,
owned state (one line), owned actions (names only). Do **not** draft
full concept specs here — that is Stage 02. Do **not** describe how
concepts coordinate — that is Stage 01b.

**Consult the vocabulary first.** Read
`../../../../features/_system/concepts-catalog.md` (the generated index — it carries
action names, so you can answer *"does the action I need already exist?"*
without opening the full spec) and `../../../../features/_system/concept-dependence.md`.
Classify each candidate concept's `Origin` in the Concepts table:

- `reused:UC-XX` — the concept and all needed actions already exist canonically.
- `extends:UC-XX` — the concept exists but the needed action/state does not.
- `new` — otherwise.

For every `new` / `extends` row, record a proposal in the table's *Proposals*
section, including any dependence claim (`requires`). A `reused` row must not
re-author the concept — Stage 02 binds to the canonical corpus spec. When the
catalog does not yet exist (a project's first feature), every row is `new`.

Before writing the final Concepts table, fill the **Derivation rubric**
in `templates/responsibility-map.md`: one row per distinct use-case
responsibility cluster or extension branch that might justify a concept.
Only keep a candidate as a real concept if it passes all of these
tests: one capability in one verb phrase, specifiable without another
concept's internals, not merely bootstrap transport work, and not a
duplicate of an already-listed concept. Also apply the five heuristics
in `methodology/architecture/CONCEPTS.md` §"Is it a concept?" —
one user-facing purpose, self-contained state, polymorphic, small
enough for one context window, and not a sync.

The reason for splitting this out is to give the human a clean review
surface: *"these are the right concepts and they own the right
things"* — before any choreography or coordination is committed to
paper.


## Progress checklist

- [ ] One row per concept identified in the use case
- [ ] State columns filled for each concept
- [ ] Action columns filled with names only (no signatures, no outcomes)
- [ ] Web bootstrap concept listed
- [ ] Self-audit: `./clad verify` passes
## Outputs

- `output/responsibility-map.md` — the table

## Verify

### Automated checks

Run the following before requesting the human gate:

```
python3 ../../../../quality-gate/verify_file_manifest.py \
  --dir output --expected "responsibility-map.md"
python3 ../../../../quality-gate/verify_responsibility_map_shape.py \
  --resp-map output/responsibility-map.md
```

- **verify_file_manifest.py:** `output/` contains exactly
  `responsibility-map.md`.
- **verify_responsibility_map_shape.py:** the Concepts table's
  `Owned actions` column carries action NAMES only — no signatures
  (`(`, `->`) and no outcome enums (`[ ok ]`). Signatures and outcomes
  are Stage 01b/02 work.

### Semantic checks (human)

- Every concept's `Owned state` is one line; if it needs more, the
  concept is doing too much (split it).
- Every concept's `Owned actions` is a comma-separated list of names
  only — no signatures, no outcomes (those are Stage 02).
- Every final concept row is justified by at least one Derivation rubric
  row, and every Derivation rubric row is either represented by a final
  concept or explicitly rejected in *Out of scope*.
- **Origin discipline:** every concept row carries an `Origin` of `new`,
  `reused:UC-XX`, or `extends:UC-XX`. Every `reused` row's concept appears in
  `../../../../features/_system/concepts-catalog.md` with every action listed in *Owned
  actions*. Every `new` / `extends` row appears in the *Proposals* section.

  The project-level registry check (`quality-gate/verify_concept_registry.py`,
  part of `./clad verify`) confirms no concept is introduced twice and no
  reused concept is redefined. Once Stage 02 exists, run it if you changed the
  concept set.
- **Cross-stage check (back):** every actor in
  `../../../_system/stages/00_actor-goal/output/actors.md` whose goal is in-scope is
  represented by at least one concept (typically as the actor of that
  concept's first action).
- **Coverage:** every scenario in `../01_usecase/output/usecase.md`
  has at least one concept listed under it in the *Coverage check*
  section; every concept appears in at least one scenario. Every
  **extension scenario** must appear as its own row — do not collapse
  extensions into the main success scenario row.
- **Bootstrap concept check:** every transport boundary this feature
  crosses must have a bootstrap concept in the Concepts table. For
  HTTP features this is `Web` (`request`, `respond`). For other
  transports use the appropriate bootstrap concept (e.g. `Grpc`,
  `Stream`, `Cli` — see
  `../../../../methodology/architecture/WEB_CONCEPT.md` for the
  pattern). A responsibility map with no bootstrap concept is
  incomplete: the chain has no entry point and no exit point. The
  bootstrap concept's Notes column should read *"Bootstrap concept —
  see methodology/architecture/WEB_CONCEPT.md"*.

## Gate

Auto-advances (next human gate: Stage 01b). Same self-audit rule. The
`verify_file_manifest.py` script must pass before advancing.

## Advancing

> Do not open the next stage's `CONTEXT.md` yourself. After this stage's
> `output/` is written, end your turn by running the gate-driven advance
> command, which runs this stage's checks, enforces stage ordering, and
> tells you the next step:
>
> ```
> ./clad advance
> ```
>
> (Long form: `python3 quality-gate/advance.py --feature features/UC-XX-<slug>`.)
> The CLI wrapper auto-discovers the feature from `RESUME.md`.
>
> Treat its output as your next instruction. It advances you, stops you
> at a human gate, or returns you to this stage with the defects to fix.
> See AGENTS.md §2 principle 12 and
> `methodology/implementation/STAGES.md` §"Gate-driven advance".
