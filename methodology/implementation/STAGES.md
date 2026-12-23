# Stages — how the CLAD loop maps onto the ICM scaffold

## Scope: system-level vs per-UC

Not all stages operate at the same scope. This distinction matters
before you open any `CONTEXT.md`:

| Scope | Stage | Folder | Created when |
|---|---|---|---|
| **System-level** (once per project brief) | 00 | `features/_system/stages/00_actor-goal/` | Exists in the repo; use as-is |
| **System-level** (concept vocabulary, grows by promotion) | — | `features/_system/concepts/` (+ `concepts-catalog.md`, `concept-dependence.md`, `shared-triggers.md`) | Seeded from the first feature; grows as features propose concepts and promote them |
| **Per-UC** (once per in-scope goal) | 01–05 | `features/UC-XX-<slug>/stages/NN_*/` | Created after Stage 00 gate, one folder per confirmed in-scope goal |

**The order is non-negotiable:**

1. Run Stage 00 inside `features/_system/` against your project brief.
   Stage 00 is multi-turn; write nothing until the human approves.
2. Read the confirmed `goals.md`. Count the in-scope goals.
3. Copy `templates/feature-skeleton/` to a new `features/UC-XX-<slug>/`
   folder for **each** in-scope goal (UC numbers from 01).
4. Run Stages 01–05 inside each UC folder, one goal at a time.

`features/_system/` holds system-scope artefacts only: Stage 00 output and the
**concept vocabulary** (`concepts/`, `concepts-catalog.md`,
`concept-dependence.md`, `shared-triggers.md`). Concepts are canonical,
system-scope assets; use cases **compose** them (reuse / extend / propose)
rather than re-deriving them. Every stage from 01 onwards lives inside a per-UC
folder.

---

CLAD's contract loop has six steps:

```
actor/goal -> use case -> concepts -> syncs -> implement -> verify
                                              (04a..04e)
```

Each step is one ICM stage. Stage 04 (implement) decomposes into five
sub-stages: `04c` authors the frozen Acceptance Spec and native flow
tests; `04d`/`04e` implement concepts and syncs with unit tests. There is
no red/green split — tests are derived verification, gated by mutation
score ([`TESTING.md`](TESTING.md)).

## Folder layout

```
features/UC-XX-name/
├── README.md
├── _config/                     Feature-scoped reference (Layer 3)
└── stages/
    ├── 01_usecase/
    │   ├── CONTEXT.md
    │   └── output/              usecase.md
    ├── 01a_responsibility-map/
    │   ├── CONTEXT.md
    │   └── output/              responsibility-map.md
    ├── 01b_chain-table/
    │   ├── CONTEXT.md
    │   └── output/              <scenario>-chain.md (one per use-case scenario)
    ├── 02_concepts/
    │   ├── CONTEXT.md
    │   └── output/              <Name>.concept.md (one per concept)
    ├── 03_syncs/
    │   ├── CONTEXT.md
    │   └── output/              <name>.sync.md (one per rule)
    ├── 03a_dependency-review/
    │   ├── CONTEXT.md
    │   └── output/              <concept>-card.md per concept; pattern-d-summary.md
   ├── 03b_data-model/
   │   ├── CONTEXT.md
   │   └── output/              <Name>.data-model.md per concept
    ├── 04_implement/
    │   ├── CONTEXT.md           Container reference for 04a..04e; no direct artefacts
   │   ├── 04a_storage-mapping/ Optional profile mapping
    │   │   ├── CONTEXT.md
    │   │   └── output/
    │   ├── 04b_contract/            Per-concept concept contract
    │   │   ├── CONTEXT.md
    │   │   └── output/          <Name>.contract.md
    │   ├── 04c_acceptance-tests/ Acceptance Spec + native flow tests (Gate 3)
    │   │   ├── CONTEXT.md
    │   │   └── output/          acceptance-spec.md
   │   ├── 04d_concept-impl/    Concepts + unit tests (single stage)
   │   │   ├── CONTEXT.md
   │   │   └── output/          concept-test-derivation.md, verification-evidence.md
   │   └── 04e_sync-impl/       Syncs + unit tests (single stage)
   │       ├── CONTEXT.md
   │       └── output/          sync-test-derivation.md, verification-evidence.md
    └── 05_verify/          Runtime evidence + trace + smoke (close)
        ├── CONTEXT.md
        └── output/              trace.md, findings.md, smoke.md, tracking.md
```

## Gate model

Per-UC stages are grouped into **3 human gates**, each answering one
design question. Between gates, stages auto-advance: the agent runs
the quality-gate scripts as a self-audit and proceeds without human
intervention. If any quality-gate check fails, the agent stops and
surfaces the defect.

Rejection at any gate sends work back to the earliest stage that owns
the defect. The agent does not advance past the gate until the human
approves.

## Gate-driven advance

The agent does not self-select the next stage. Choosing the next step is
where a model most often skips a stage or its verification, so that
decision is owned by a deterministic script rather than the model.

After a per-UC stage's `output/` is written, the agent ends its turn by
running:

```
python3 quality-gate/advance.py --feature features/UC-XX-<slug>
./clad advance                    # shorthand — auto-discovers feature from RESUME.md
```

`advance.py` is a thin composition over the existing pieces — it does not
re-implement any check:

1. **Sequence / entry guard.** It runs
   [`../../quality-gate/verify_stage_sequence.py`](../../quality-gate/verify_stage_sequence.py),
   which fails if any earlier stage's `output/` is empty (a skipped
   stage) or if a human gate that precedes the current stage is not
   `approved` in `RESUME.md`.
2. **Stage checks.** It runs the `quality-gate/verify_*.py` scripts
   mapped to that stage (the same scripts listed in
   [`QUALITY_GATE.md`](QUALITY_GATE.md)). A check whose inputs do not
   exist yet is reported as `skip`, not a failure.
3. **Receipt.** It writes a `.gate-receipt.json` into the stage's
   `output/` recording which checks ran, their exit codes, a content
   hash of the outputs, and the overall result. `verify_stage_sequence.py
   --require-receipts` can later confirm no stage was edited after its
   checks last passed (stale-receipt detection).
4. **Next instruction.** Based on the outcome it prints exactly one of:
   - **PASS, no gate** → the next stage's `CONTEXT.md` path and a ready
     prompt (and updates the `RESUME.md` pointer). Exit `0`.
   - **PASS, human gate** → the artefact summary (via `present_gate.py`)
     and the approval commands. Exit `10`. The agent presents the
     summary and waits; after the human approves and `approve_gate.py`
     records it, re-running `advance.py` crosses the gate.
   - **FAIL** → the specific defects and a correction prompt scoped to
     the current stage. Exit `1`. The agent must not advance.

The stage model that `advance.py` and `verify_stage_sequence.py` share
lives in [`../../quality-gate/clad_stages.py`](../../quality-gate/clad_stages.py)
— the single source of truth for stage order, gate placement, and the
stage→checks map.

This is a local, per-stage gate: a defect is caught the moment the stage
finishes, before later stages build on top of it — not at commit time.
The pre-commit/CI gate in [`DELIVERY.md`](DELIVERY.md) remains the
downstream backstop for anyone who bypasses the local loop; wiring the
same scripts into a CI profile is encouraged but optional and is not
shipped enabled in this template.

Stage 00 (system scope) is exempt: it is the collaborative intake stage
and runs before the per-UC advance loop exists.

### Workflow control (two independent dimensions, opt-in, human-only)

`advance.py` exposes two independent, human-only knobs. They are orthogonal:
one controls *who approves the gates*, the other controls *how large the
context window is between stages*.

| Key | Values | What it controls |
|---|---|---|
| `workflow.autonomous` | `true` / `false` (default `false`) | Whether the 3 human gates stop for approval or are auto-approved. |
| `workflow.session-per-stage` | `true` / `false` (default `false`) | Whether `advance.py` stops and emits a fresh-session handoff after every stage. |

The four combinations and their resulting behaviour:

| `autonomous` | `session-per-stage` | Resulting CLAD behaviour |
|---|---|---|
| `false` | `false` | One continuous session; stop at each of the 3 gates for human approval (the classic mode). |
| `false` | `true` | One fresh session per stage; at each gate the human still approves first, then `advance.py` emits the handoff (exit `30`) instead of continuing. |
| `true` | `false` | One continuous session; gates are auto-approved and recorded `auto-approved`. Note: the operator is warned that human review at the gates is bypassed. |
| `true` | `true` | One fresh session per stage *and* no gate-stops; `advance.py` emits a handoff after every stage. Gates are still ledgered `auto-approved`. |

Two invariants hold at every combination:

1. **A fully skipped stage always hard-stops.** If an upstream stage's
   `output/` is empty while a later stage is populated, the sequence guard
   fails regardless of either setting. An entire missing stage is a
   structural-integrity floor, not a quality preference.
2. **Auto-approved gates are auditable.** They are written as
   `auto-approved` (never `approved`) in `RESUME.md` and the receipt, so a
   reviewer can always tell which gates a human never actually saw. A
   stricter CI profile can still reject them by requiring a literal
   `approved`.

The agent must **never** raise either setting itself. They are set by the
human in `clad.properties` or by an explicit in-conversation instruction.
When `workflow.autonomous=true`, `advance.py` prints a prominent banner
and the agent states so plainly to the human.

### Session handoff — CLAD cannot clear the context window

`workflow.session-per-stage=true` does not clear the model's context
window. That is the harness's job (new conversation, new shell, etc.).
What CLAD *can* do is stop and hand off: after a stage passes,
`advance.py` exits with a dedicated code (`30`) and prints a deterministic
re-orientation prompt — the [`HANDOVER.md`](HANDOVER.md) copy/paste block
with the feature slug (and successor stage) already substituted. The
operator starts a fresh session and pastes that block; the new model reads
prior stage `output/` and `RESUME.md` back from disk, so no conversation
carry-over is needed.

The handoff text is **generated, not authored**: `advance.py` substitutes
the slug into the fixed `HANDOVER.md` block rather than asking the model
to write a "here is where we are" summary. This keeps the handoff from
becoming another LLM-judgement surface.

### Orchestration: one sub-agent per stage (recommended default)

On harnesses that can spawn sub-agents (a "task" / "delegate" tool, a fresh
context per call), **one sub-agent per stage is the recommended default** for
walking a feature. It gives every stage its own context window — the reset
`workflow.session-per-stage` is trying to achieve — without a human manually
starting a new conversation, and it keeps the transition decision with
`./clad advance` rather than the model.

The parent session is the **orchestrator**; each sub-agent owns exactly one
stage. The loop:

1. **Parent** runs `./clad advance` (or reads the active feature's `RESUME.md`)
   to learn the current/next stage.
2. **Parent** spawns one sub-agent for that stage, handing it the
   [`HANDOVER.md`](HANDOVER.md) block (slug already substituted) plus the
   stage's `CONTEXT.md` path as its mission.
3. **Sub-agent** re-orients from disk, loads only the stage `Inputs`, produces
   the stage `Outputs`, runs the stage's `## Verify` self-audit and
   `./clad verify`, then **ends its turn by running `./clad advance`** and
   reports the output. It opens no other stage.
4. **Auto-advance:** if `advance.py` prints `NEXT STAGE`, the sub-agent returns;
   the parent spawns the next stage's sub-agent.
5. **Human gate:** if `advance.py` stops at a gate (exit `10`), the sub-agent
   returns the gate summary and does **not** approve. The human reviews and the
   parent/human runs `./clad approve <N>`; the next stage's sub-agent then
   crosses the gate with its entry `./clad advance`.

**Producer runs advance; consumer re-runs it.** The stage that produced the
output ends its turn with `advance` so its checks execute while it still has the
context to fix a failure. The next stage's sub-agent *also* runs `advance` on
entry — idempotent re-orientation, not the authoritative transition. The
authoritative decision is always `advance.py`'s.

Boundaries that keep this safe:

- **One stage per sub-agent.** Never hand a sub-agent a whole gate block or the
  full pipeline; its context would grow and the isolation would be lost.
- **No self-selection.** A sub-agent never picks a stage or opens a
  `CONTEXT.md` that `advance.py` did not print.
- **The gate decision stays with the human.** A sub-agent never runs
  `approve_gate.py`; approval and `advance.py` remain the parent/human's actions.
- **`RESUME.md` is machine-owned in part.** A sub-agent must not hand-edit the
  `## Gate snapshot` block — the lines carrying `content hash` are written by
  `approve_gate.py`, and hand-editing or deleting one makes the sequence guard
  see a stale approval and blocks `advance` (observed in the conduit rebuild:
  a custom RESUME rewrite clobbered the hashes). Only the live-memory bullets at
  the top are agent-editable, and only when the stage/parent says so; otherwise
  leave `RESUME.md` to `advance.py`.

**Fallback when sub-agents are unavailable.** Run the same loop in one
session, one stage at a time, ending each turn with `./clad advance`, or set
`workflow.session-per-stage=true` so `advance.py` stops after every stage and
prints the handoff for a fresh human-started session. The stage contract and
gates are identical either way.

## The stage contract

Each stage's `CONTEXT.md` follows the standard shape in
[`../../templates/stage-CONTEXT.md`](../../templates/stage-CONTEXT.md):
**Inputs / Process / Outputs / Verify / Gate**.

The `Inputs` table is **load-bearing**: an agent must load *exactly*
the files and named `Section/Scope` entries it lists, no more. `Full file`
means the whole file; a section scope limits the read to that slice. The
`Outputs` list is closed: an agent must not write files that are not on it.

The `Verify` section is also load-bearing: before requesting the human
gate, the agent must run every `Verify` item as a pass/fail self-audit.
If any item fails, the stage is not complete. The agent must stop,
surface the earliest invalid upstream stage or local defect, and ask to
reopen or repair it instead of normalizing the mismatch downstream.

When a stage depends on configuration or profile-specific commands, use
this precedence order unless the stage contract states otherwise:

1. feature-local `_config/` files named in the stage `Inputs`
2. `clad.properties` at the repo root for executable command values only
3. reference-profile docs for patterns and conventions only

If the needed value is still missing after that order, stop and ask the
human instead of guessing from examples or `.example` files.

## Stage lifecycle (standard)

Every stage contract follows the same lifecycle; a stage's `CONTEXT.md` states
only what is specific to that stage.

- **Enter via `advance.py`.** The prior stage (or the human at a gate) ends by
  running `./clad advance`, which runs the upstream sequence/gate guard and
  prints this stage as `NEXT STAGE`. Do not open a stage `advance` has not
  named.
- **The pre-condition is enforced, not prose.** The stage-order and
  gate-approval checks (`verify_stage_sequence.py`) are run by
  `advance.py`'s guard; you do not run them by hand.
- **Auto-advance** stages move on once their deterministic checks pass.
  **Gate** stages make `advance.py` stop (exit `10`) and present the artefact
  summary; the human approves with `./clad approve <N>`, then `./clad advance`
  crosses the gate.
- **Exit via `advance.py`.** After writing the `Outputs`, run `./clad advance`
  and treat its stdout as the next instruction. Never self-select the next
  stage. See §"Gate-driven advance" and §"Orchestration: one sub-agent per
  stage".

## Stage-by-stage

Each stage's authoritative contract — inputs, process, outputs, verify
checks, and gate rules — lives in that stage's `CONTEXT.md` file. This table
and those contracts are the whole per-stage manifest; the machine-readable
projection is `quality-gate/describe_feature.py`. The files below are the
single source of truth for per-stage instructions:

| Stage | CONTEXT.md path (relative to feature root) | Produces | Gate |
|---|---|---|---|
| 00 | `../../features/_system/stages/00_actor-goal/CONTEXT.md` *(system scope)* | `actors.md`, `goals.md`, *(optional)* `port-spec.md` | 00 — system-level |
| 01 | `stages/01_usecase/CONTEXT.md` | `usecase.md` | Auto → 01b |
| 01a | `stages/01a_responsibility-map/CONTEXT.md` | `responsibility-map.md` | Auto → 01b |
| 01b | `stages/01b_chain-table/CONTEXT.md` | `<scenario>-chain.md` per scenario — the table **and** its `stateDiagram-v2` | **Gate 1 (Requirements)** |
| 02 | `stages/02_concepts/CONTEXT.md` | `<Name>.concept.md` per business concept | Auto → 03b |
| 03 | `stages/03_syncs/CONTEXT.md` | `<name>.sync.md` per coordination rule | Auto → 03b |
| 03a | `stages/03a_dependency-review/CONTEXT.md` | `<concept>-card.md` (one per **participating** concept + `Web-card.md`) + `pattern-d-summary.md` + `concept-matrix.md` | Auto → 03b |
| 03b | `stages/03b_data-model/CONTEXT.md` | `<Name>.data-model.md` per **state-owning** concept (none when no concept changes state — the stage is a no-op) | **Gate 2 (Architecture)** |
| 04a | `stages/04_implement/04a_storage-mapping/CONTEXT.md` | `<Name>.storage.md` or `_NOT_APPLICABLE.md` (Rmap profiles: the generated migration + descriptor; the canonical data-model companion must be refreshed first) | Auto → 04c |
| 04b | `stages/04_implement/04b_contract/CONTEXT.md` | `<Name>.contract.md` per concept | Auto → 04c |
| 04c | `stages/04_implement/04c_acceptance-tests/CONTEXT.md` | `acceptance-spec.md` + native flow tests | **Gate 3 (Acceptance spec)** |
| 04d | `stages/04_implement/04d_concept-impl/CONTEXT.md` | `concept-test-derivation.md`, `verification-evidence.md` | Auto → 04e |
| 04e | `stages/04_implement/04e_sync-impl/CONTEXT.md` | `sync-test-derivation.md`, `verification-evidence.md` | Auto → 05 |
| 05 | `stages/05_verify/CONTEXT.md` | `trace.md`, `findings.md`, `smoke.md`, `tracking.md`, `acceptance-evidence.json` (machine-produced; persistent profiles also `durable-proof.md`) | Auto (close) |

### Stage 04 shape

Stage 04 is spec-driven and test-verified. `04c` authors the frozen
**Acceptance Spec** (the Gate-3 human artifact) and the native per-scenario
flow tests. `04d` and `04e` are **single** implementation stages: the
derivation map, the unit tests, and the implementation are produced
together, gated by mutation score plus contract-outcome coverage. There is
no red/green sub-stage split (DR-0001); legacy `04d_red`/`04e_green` trees
are rejected, not migrated. See
[`TESTING.md`](TESTING.md) and
[`../../docs/decisions/0001-spec-driven-testing.md`](../../docs/decisions/0001-spec-driven-testing.md).

### What each stage group demands of the model

| Stage group | Stages | Required capability | Fence |
|---|---|---|---|
| **Requirements analysis** | 00–01b | Collaborative clarification, structured prose, use-case writing | No implementation code or test files |
| **Structural modelling** | 02–03b | Cross-concept consistency, chain-table derivation, sync authoring, dependency analysis | No implementation code or test files |
| **Implementation** | 04a–05 | Spec-to-code fidelity, derived-test discipline, storage-layer compliance | 04c: acceptance spec + tests. 04d/04e: tests + implementation together |

### Deterministic generation vs model authoring

A stage's output is either **derivable** (a mechanical function of prior
artefacts + rules) or **authored** (requires judgment/prose). CLAD ships
deterministic generators for the derivable stages, so a weak local model is
only asked to write what cannot be scripted:

| Stage | Deterministic generator | What the model still authors |
|---|---|---|
| 03 (syncs) | `quality-gate/generate_syncs.py` | Pattern D concept-state reads, `then` argument values, `where` sources |
| 03a (dependency cards) | `quality-gate/generate_sync_cards.py` | filling the `<args>`/`<source>`/`<field>`/`<id>` placeholders verbatim |
| 04b (contracts) | `quality-gate/generate_contract.py` | input types + flow-token shape transcription |
| 04e (sync code) | `quality-gate/generate_syncs_java.py` | judgement items only: Pattern D sources, non-literal `then`-argument values; the v2 name and trigger/target are mechanically derived (see `maintenance/sync-dsl-legibility.md`) |

For these stages the stage `CONTEXT.md` instructs: *run the generator first,
then resolve only the TODO markers — do not re-author the derived skeleton.* A
generator's output satisfies its sibling `verify_*` check by construction.

Stages that remain model-authored (no generator exists, by design):
- 00 (collaborative intake), 01 (use-case prose), **01a (concept
  decomposition — the irreducibly-judgment task)**, 02 (concept design),
  and the judgment inside 04c (acceptance-spec wording) and 05.

Generators are **manual-first**: the agent invokes them per the stage contract;
`advance.py` does not auto-run them. This keeps the deterministic step a
deliberate, reviewable action rather than a hidden one.

Skill files under [`../../.agents/skills/`](../../.agents/skills/) provide on-demand stage guidance
for agent frameworks that support Agent Skills. Stage `02_concepts/`, for
example, has a companion at [`../../.agents/skills/clad-concept-design/SKILL.md`](../../.agents/skills/clad-concept-design/SKILL.md).

## Maintenance route

Stages 00–05 govern a feature's domain contract. They are not a catch-all
workflow for engine, scheduler, storage, profile configuration, or deployment
maintenance that preserves that contract. Such work follows the maintenance
route in [`../core/ITERATIVE_CHANGES.md`](../core/ITERATIVE_CHANGES.md): an
active `maintenance/<change-name>.md` record, a human design gate before
implementation, test-first execution, then a human evidence gate before
commit. If the maintenance work changes a feature artefact's truth, re-enter
the earliest affected feature stage as well.

### Stage-specific rules

These rules apply to individual stages and do not appear in the
`CONTEXT.md` files or skill instructions:

- **Stage 00** is the only multi-turn collaborative stage. The agent
  proposes, asks clarifying questions, iterates, and writes only after
  the human signals agreement. It precedes the per-UC advance loop.
- **Stage 01b chain tables** are the canonical resolver for
  action/outcome disputes. If a sync spec disagrees with a chain table,
  the table wins.
- **Stage 03 sync names** follow the effect-first grammar (v3):
  `<TargetAction>[For<Route>]When<TriggerAction><TriggerCompletion>`.
  Frozen pre-v0.6 artefacts keep the old condition-first `When…Then…` names
  as historical evidence. See
  [`../architecture/SYNCHRONIZATIONS.md`](../architecture/SYNCHRONIZATIONS.md) §"Naming".
- **Stage 03a** is the per-UC **coordination review** — an audit stage that
  copies tokens exactly, produces no new design, and surfaces sync-coupling
  drift back to the owning stage. Its cards are *evidence* for a
  concept-dependence edge, never its source; the app-level **concept
  dependence graph** (`features/_system/concept-dependence.md`) is a separate,
  reviewed system-scope artefact, and 03a never emits it.
- **Stage 04 is spec-driven and test-verified:** 04c authors the frozen
  Acceptance Spec (the Gate-3 human artifact) and the native flow tests;
  04d and 04e are single stages producing tests and implementation
  together. No red/green split; unit-suite effectiveness is gated by
  mutation score
  ([`TESTING.md`](TESTING.md)).
- **Stage 04e imperative orchestration** is a fail condition. An
  implementation that branches on business conditions or coordinates
  domain calls in a `*Coordinator` class does not satisfy the sync
  contract. This is enforced by `quality-gate/verify_sync_declarative.py`
  which checks for imperative branching, coordinator/orchestrator class
  names, and non-final fields in the sync implementation directory.
- **Stage 04 bootstrap (`Web`) implementations** must remain
  transport-only: normalize input, invoke the flow root, await the
  response, translate output. No business-concept dependencies, no
  domain branching, no concept-state reads/writes in the controller.
- **Stage 05** is the closing of the contract loop. It proves runtime
  behaviour matches the use case (back-trace) and that the deployable
  artefact runs (smoke). The back-trace is *machine-produced*: the flow tests
  emit runtime evidence (`acceptance-evidence.json`) and
  `verify_acceptance_evidence.py` compares it to the frozen Acceptance Spec —
  token chain, status, response fields, and (persistent) a durable read-back —
  so closure rests on what the app produced, not on a predicted chain.



## Cross-stage consistency

Every stage's `Verify` section must include at least one
**cross-stage consistency check** — a check that the stage's output is
coherent with an earlier stage's output. Examples:

- Stage 02 verifies: every actor in `00_actor-goal/output/actors.md`
  whose goal is in-scope appears in at least one concept's
  operational principle.
- Stage 03 verifies: every named scenario in
  `01_usecase/output/usecase.md` is satisfied by at least one sync (or
  is explicitly a `Web`-only failure path).
- Stage 04d verifies: every action listed in `04b_contract/output/` has at
  least one test row in the test-intent derivation map.
- Stage 05 verifies: every flow token observed at runtime back-traces
   to a use-case scenario using captured runtime evidence, not only
   predicted token chains — and `verify_acceptance_evidence.py` checks that
   evidence against the frozen Acceptance Spec (chain, status, body, read-back).

The cross-stage check is what gives ICM § 6.2's reversibility
property teeth: a downstream stage cannot silently drift from
upstream. The quality-gate scripts under `quality-gate/` automate these cross-stage checks deterministically. Each script validates one contract boundary (contract parity, outcome alignment, data-model structure, etc.) and runs between every auto-advance stage.

## Why numbered folders

The numbering is execution order. Renumbering a folder is how you
change the order; there is no orchestration code to edit. The
filesystem **is** the orchestrator.

## LLM handoff table — who provides what at each stage transition

The table below is the operational summary of the human↔agent
contract at each stage boundary. It is the answer to "what is the
human's job here, what is the agent's job, and what is the human
reviewing at the gate?" Read top to bottom for a single feature.

| Gate | Stages | Human provides | Agent produces | Human reviews at gate |
|---|---|---|---|---|
| **1 (Requirements)** | 01 → 01a → 01b | Project brief (Stage 00) | usecase.md, responsibility-map.md, chain-table.md | Actors/goals correct? Scenarios cover all flows? Concept boundaries right? Action chains plausible? |
| **2 (Architecture)** | 02 → 03 → 03a → 03b | Approved requirements | concept.md, sync.md, dep-cards, data-model.md | Concept state machines cover the chains? Sync coordination declarative? Concept-state reads intentional? Data model complete? |
| **3 (Acceptance spec)** | 04a → 04b → 04c | Approved architecture | storage.md, `<Name>.contract.md`, `acceptance-spec.md` + native flow tests | Frozen scenarios cover every flow and input? Expected responses and token chains correct? |
| **Auto (Delivery)** | 04d → 04e → 05 | (nothing — all upstream artefacts approved) | concept code, sync code, test code, trace.md, smoke.md, tracking.md | (none — script-checked: `mvn test` + mutation pass, quality-gate scripts pass) |
