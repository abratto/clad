# Stage 03 — Synchronizations

## Why this stage exists

Coordination is **declarative** so that **no concept imports another**
(hard rule R1) and so each cross-concept link is reviewable as a small
`when … where … then` rule rather than being buried in imperative
code. Each sync also commits to one of the four legal data-flow
patterns (A/B/C/D), which makes Stage 03a's audit and Stage 04e's sync
tests mechanical.

> **Completed example.** A worked instance of this stage's output is at
> [`../../../../examples/UC-00-login/stages/03_syncs/output/`](../../../../examples/UC-00-login/stages/03_syncs/output/) — read it if useful; it is illustrative, not a template.

**Feeds:**

- `<name>.sync.md` → 03a (every `then` call and every `where` clause is tabulated; Pattern D reads are flagged), 04c (the sync chain is what the native acceptance test asserts), 04e (the sync unit test and implementation produced together).

**Agent stance for this stage:** if you reach for an `if`, you are in
the wrong file. Branching belongs inside a concept action's outcomes;
the sync just says *"when outcome X fires → then call Y."*

## Inputs

| Path | Layer | Section/Scope | Why |
|---|---|---|---|
| `../01_usecase/output/usecase.md` | 4 | Full file | Scenarios to satisfy |
| `../02_concepts/output/concept-bindings.md` | 4 | Full file | Which canonical concepts this feature uses, and the actions it binds |
| `../../../../features/_system/concepts/` | 4 | Full file | The canonical concept specs (`state`, actions) — source of truth for signatures |
| `../02_concepts/output/<Name>.concept.md` | 4 | Full file | NEW/EXTEND proposals (not yet promoted) — same anatomy |
| `../01b_chain-table/output/` | 4 | Full file | The action chain each sync formalises |
| Skill: `clad-sync-design` | 3 | Full file | Sync design reference (see .agents/skills/ directory) |
| `../../../../methodology/architecture/SYNCHRONIZATIONS.md` | 3 | Full file | Sync semantics |
| `../../../../methodology/architecture/SYNC_PATTERNS.md` | 3 | §"Internal flow data" through §"Why the distinction matters" | The four legal `where` patterns (A/B/C/D) |
| `../../../../methodology/implementation/RULES.md` | 3 | §"R3. Syncs are declarative, not imperative" | Hard rule R3 |
| `../../../../templates/sync.md` | 3 | Full file | Output template |

## Process

**Deterministic generation first.** This stage is a mechanical lowering of
01b chain tables + 02 concepts. Do NOT author syncs from scratch. First run:

Generated via:
```
python3 ../../../../quality-gate/generate_syncs.py --feature ../../ --write
```

`generate_syncs.py` emits one `*.sync.md` per chain-table transition with the
Sync Contract Matrix, the compressed-rule name, and the `when`/`then` skeleton,
auto-labelling A/B/C bindings. It leaves `<!-- TODO ... -->` markers for the
things that are genuinely not derivable: `then` argument values, `where`
sources, and any Pattern D concept-state read. Resolve ONLY those markers
(never re-author the name, matrix, or trigger/target — they are derived and
must match the generator's output exactly). If a Pattern D read appears
warranted, author it deliberately and add its `D:` label + source; do not
invent a cross-concept read the chain table did not authorise.

Count the transitions in every approved chain table in
`01b_chain-table/output/` for this feature. Each transition (row N →
row N+1) becomes exactly one sync file. Do not collapse multiple
transitions into one sync.

Before writing any sync prose, build a per-sync **Sync Contract Matrix**
from the approved chain table and concept files. For each transition,
capture exactly these tokens: source row id, target row id, `when`
signature, `then` signature, and allowed literals. Copy them verbatim.
This is a preflight check, not a place to reinterpret names.

If any action signature, outcome name, argument name, or literal differs
between 01b and 02, stop and reopen Stage 02 before writing any sync
file. Stage 03 derives coordination from approved contracts; it does not
repair contract drift.

**Shared triggers across features.** When a per-project cross-UC
shared-trigger view exists (generated over every feature's `03_syncs/output/`),
consult it before introducing a new trigger: another feature may already fire a
sync on the same `Concept.action` completion. Reuse or reconcile it
deliberately — a duplicated trigger with divergent routing is exactly the
cross-feature drift this view surfaces. Stage 03a's coordination review consumes
the same view.

For each transition, write one rule-shaped
`<TargetAction>[For<Route>]When<TriggerAction><TriggerCompletion>.sync.md`:
- `when:` the outcome that fires (e.g. `Account.validate(...) -> Valid`)
- `where:` data-routing only — field-path references and sync constants.
  No function calls, no arithmetic, no I/O. If you need a computation,
  it belongs inside the concept action, not here. Label every line with
  its pattern: `A:` / `B:` / `C:` / `D:` per `SYNC_PATTERNS.md`.
- Pattern A binds only from names already declared by the approved
  `when` token. It may not read `body.*`, `request.*`, or other raw
  transport structure. If a needed Pattern A name is missing, reopen
  Stage 01b and fix the trigger contract before continuing.
- `where:` is binding-only. No JSON assembly, no ad hoc projection
  extraction, and no payload reshaping. If a downstream action needs a
  different shape, the upstream concept action must emit it explicitly.
- `where:` is also under a **literal lock**. Status codes remain numeric,
  not quoted strings. Status values keep their exact casing and
  hyphenation. Action argument names must match the Stage 02 signatures
  exactly.
- `where:` may not invent convenience fields. A response sync may use
  only constants from the target chain row, or fields explicitly emitted
  by the triggering/prior action outcomes and declared in `where:`.
- `then:` the next concept action to invoke.

**Joins (`when` with several conjuncts).** When a Stage 01b row is a join
(composite `∧`-separated `When`), lower it to one sync with named
conjuncts `name: Concept/action: [ … ] => [ Outcome ; … ]`; it fires once
when every conjunct completed in the same flow. Bind conjunct values as
`name.field` / `name.param`. Its stem is
`<TargetAction>[For<Route>]WhenJoin<C1><A1><Out1>And<C2>…` in declared
order; a single unnamed conjunct keeps the classic form and naming.

**Aggregation (`collect`).** The declarative `where` forms
`collect ( <source> as ?var )`, `collect distinct ( … )`, and
`collect by ?groupKey ( <source> as ?var )` gather values into one `List`
binding. They are read-only and code-free — not `frames.query/filter/collectAs`.

**Absence (`absent`).** The negative state pattern — keep a frame only if the
subject has no such value (a D- read; it binds nothing):

```
where {
    fanOut ( ?loanId ; "Lending" ; "borrower" ; ?memberId )
    absent ( "Lending" ; ?loanId ; "returnedAt" )
    collect ( ?loanId as ?openLoans )
}
```

It is not a filter (no computation, no JSON — R3), it fails closed on an unbound
subject, and an aggregate over a possibly-empty set must use `collectBy`, since a
`where` that ends with no frames does not fire.

**The `where` block is parsed and machine-checked.** `verify_sync_matrix.py`
fails a `where { }` block it cannot parse (a malformed clause is a Stage-03
defect, not a silent "nothing to check"). `verify_sync_implementation_parity.py
--strict-trigger` compares every parsed clause — each `bind` and its **source**
(`triggerInput`/`triggerField`/`siblingInput`/`stateRead`/…), each `absent`/
`fanOut`/`collectBy`/`collect`, and `OPTIONAL` — against the Java
`.where(...)`. So binding provenance is now part of the contract: a rule whose
implementation reads a different source than the spec declares is a parity
failure, not an unverifiable pass. The grammar is the one documented in
`templates/sync.md`.


The sync file stem and `sync <Name>` header must match the naming rule
from `SYNCHRONIZATIONS.md` (grammar v3, action-first and concept-free): the
effect first — `<TargetAction>` — then `For<Route>` when the rule carries a
route matcher (a route-scoped bootstrap, or a pinned rule), then `When` and the
trigger's action + completion. Joined rules use the `WhenJoin…And…` form (see
above).

Syncs are declarative — no imperative branching, no state, no I/O.
Every sync's `Cites` section names the use-case scenario it satisfies.
Optionally also emit `output/<scenario-name>.sync-summary.md` as a
derived, non-canonical review table that summarizes one scenario's syncs
as `Step | Sync | When | Then | Where summary | Key`. If present, it
must be mechanically derivable from the canonical per-sync files and may
not introduce new logic.


## Progress checklist

- [ ] One `.sync.md` per chain-table **transition** (When → Then), i.e. rows−1 for a linear chain
- [ ] `when` clause names trigger concept + action + outcome
- [ ] `then` clause names target concept + action + inputs
- [ ] Sync Contract Matrix complete for each sync
- [ ] Shared-trigger syncs have route filters (R11/R15)
- [ ] Self-audit: `./clad verify` passes
## Outputs

- `output/<name>.sync.md` — one per coordination rule
- `features/_system/shared-triggers.md` — the generated shared-trigger view.
  `verify_artefacts.py` (`shared_triggers_current`) requires it to match the sync
  pack, so run `generate_shared_triggers.py --write` and include it in this
  stage's commit (it is a system-scope generated file this stage owns).

## Verify

### Automated checks

Run the following before requesting the human gate:

```
python3 ../../../../quality-gate/verify_sync_matrix.py \
  --sync-dir output --chain-dir ../01b_chain-table/output
python3 ../../../../quality-gate/verify_scenario_coverage.py \
  --goals ../../../_system/stages/00_actor-goal/output/goals.md \
  --usecase ../01_usecase/output/usecase.md \
  --chain-dir ../01b_chain-table/output \
  --sync-dir output
python3 ../../../../quality-gate/verify_sync_cycle_graph.py \
  --sync-dir output
python3 ../../../../quality-gate/verify_sync_overlap.py \
  --sync-dir output --advisory
python3 ../../../../quality-gate/verify_sync_transition_coverage.py \
  --feature ../..
python3 ../../../../quality-gate/verify_concept_matrix.py \
  --usecase ../01_usecase/output/usecase.md \
  --chain-dir ../01b_chain-table/output \
  --resp-map ../01a_responsibility-map/output/responsibility-map.md
python3 ../../../../quality-gate/sync_information.py \
  --sync-dir output
```

- **verify_sync_matrix.py:** every sync has a complete Sync Contract Matrix
  with valid row IDs, `when`/`then` signatures, and allowed literals.
- **verify_scenario_coverage.py:** every use-case scenario is cited by at
  least one sync.
- **verify_sync_cycle_graph.py:** no cross-concept sync cycle (A→B→A).
  `Web` (bootstrap) and self-references are excluded.
- **verify_sync_overlap.py:** no two syncs share 2+ concepts with
  conflicting lock order (deadlock risk). Same-order overlaps warn. The gate
  runs it `--advisory` because the canonical fire-after-commit engine dispatches
  single-threaded, so concurrent lock-order deadlock is not reachable at
  runtime; a blocking run on a linear multi-concept chain may still report
  lock-order pairs, and that is expected, not a defect.
- **verify_sync_transition_coverage.py:** every chain-table transition is
  lowered to a sync file (destroys the "missing carrier" blind spot; a
  shortfall blocks the stage). This is the file-manifest check for this
  stage — one sync per transition — so there is no separate
  `verify_file_manifest.py` invocation.
- **sync_information.py:** each sync's A/B/C/D binding profile and the
  feature aggregate (the Information Axiom read as a binding ladder —
  A adds zero, B adds chain topology, C adds a copy point, D crosses a
  concept boundary). Always advisory: D reads prompt "outcome instead of
  read?" and joins of arity 3+ get a check-the-chain-table prompt; the
  labels are author-declared, so the profile is a self-report.
- **verify_concept_matrix.py:** the Axiomatic Design FR×DP matrix —
  use-case scenarios as functional requirements, concepts as design
  parameters (Suh's Independence Axiom: the matrix should be sparse and
  near-diagonal). Always advisory; the script never blocks. For the
  reviewer's copy run `./clad matrix` (the check's `[pass]` line carries
  no detail).

### Semantic checks (human)

- **FR×DP matrix review (Axiomatic Design).** Before the gate, run
  `./clad matrix` (or
  `python3 ../../../../quality-gate/verify_concept_matrix.py …
  --output fr-dp-matrix.md`) and read the matrix: a solid column is a
  concept touching most scenarios (God Object — a potential split);
  identical rows on two concepts are duplicates worth merging; several
  shared rows without identity are boundary confusion to re-examine at the
  responsibility map or the chain table. Small cohesive features
  (3–5 scenarios) naturally have fat rows — that is expected, not a defect.
- No sync contains imperative branching or persists state.
- **Pattern-C literals are constants.** A `Web/respond` (or any `then`)
  literal must not embed a `<field>` placeholder for interpolation — the
  declarative engine does not interpolate. If the response must name a
  request value (e.g. an error message quoting the offending ISBN), bind that
  value as a field (Pattern A/B) and let the contract carry it; otherwise the
  response ships the placeholder text verbatim.
- **Sync count:** the number of sync files in `output/` equals the
  number of transitions in the chain table(s) for this feature (each
  chain-table row-to-row arrow = one sync).
- **Sync naming:** every filename stem and `sync <Name>` header follows
  `<TargetAction>[For<Route>]When<TriggerAction><TriggerCompletion>` (grammar v3).
- **Where-clause discipline:** no `where` line contains a function call,
  arithmetic expression, or I/O operation. Every line is a field-path
  reference (`when.field`, `result_of(<#N>).field`) or a sync constant
  (exact approved literal). Pattern labels (`A:` / `B:` / `C:` / `D:`) are
  present on every `where` line.
- **Pattern A discipline:** every Pattern A binding reads only from a
  name declared by the approved `when` token. No `body.*`, `request.*`,
  or other raw transport paths are permitted in Stage 03.
- **Sync Contract Matrix:** each sync can be traced back to one source
  row and one target row from 01b, with `when`/`then` signatures copied
  exactly from the approved contracts.
- **Literal lock:** exact literal identity is preserved across stages.
  Numeric transport status codes stay numeric, string literals keep their
  exact casing and hyphenation, and action argument names match the 02
  concept signatures exactly.
- **No invented payload fields:** every field referenced in `then`,
  including `Web.respond(...)` bodies, is either a Stage 03 constant from
  the chain row or a field explicitly emitted by an earlier approved
  action outcome and declared in `where:`.
- **Declare before use:** every variable referenced in a `then` line
  is either carried directly from the `when` outcome's flow token or
  explicitly declared in a `where` clause with a pattern label. No
  undeclared variable references permitted.
- **Cross-stage signature lock:** if any 03 `when`/`then` signature does
  not exactly match the corresponding 01b row or the 02 concept action
  signature, stop and reopen Stage 02 instead of guessing.
- **Cross-stage check (back):** every named scenario in
  `01_usecase/output/usecase.md` is satisfied by at least one sync, or
  is a `Web`-only failure path (call this out explicitly in the sync
  pack's notes).
- **Cross-stage check (back to 01b) — repeated action backstop:** a *repeated
  invocation* is the same `<Concept>.<action>` reachable **twice within one
  execution path** — an action a `then` invokes that can be invoked again later
  on the same path (the design-time cycle `verify_sync_cycle_graph.py` detects).
  It is **not** the same action used as the `then` target of two *mutually
  exclusive* branches: 01b models each outcome of one invocation as its own row
  with its own `Then` (`01b_chain-table/CONTEXT.md` §"One branch per row"), and
  R9 requires distinct outcomes to take distinct branches. In particular there is
  exactly one bootstrap adapter (R4), so `Web.respond` is the `then` target of
  every response branch — a request's success and refusal responses are two
  branches, not a repeat. Stop only when the same action can fire twice on one
  path; name the action and the chain-table rows that produced it, and correct
  and re-approve the chain table before the syncs can be re-derived.

## Gate

Auto-advances (next human gate: Stage 03b). The `verify_sync_matrix.py` and
`verify_scenario_coverage.py` scripts must pass before advancing.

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
