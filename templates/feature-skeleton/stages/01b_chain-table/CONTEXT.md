# Stage 01b — Chain table (per scenario)

## Why this stage exists

The **choreography review surface** — one scenario per file, easier to
read than six declarative syncs at once. 01b is also the **canonical
resolver for action-name disputes**: if a sync spec (Stage 03)
disagrees with a chain table, the table wins. That rule keeps Stage 03
from silently inventing names that nothing else will recognise.

> **Completed example.** A worked instance of this stage's output is at
> [`../../../../examples/UC-00-login/stages/01b_chain-table/output/`](../../../../examples/UC-00-login/stages/01b_chain-table/output/) — read it if useful; it is illustrative, not a template.

**Feeds:**

- `<scenario>-chain.md` → 02 (every action used must be declared in the matching concept spec with the same outcome enum), 03 (each row formalises into a sync `when`/`then` link), 03a (the chain is the dependency graph 03a audits), 04c (the flow test asserts the token sequence the chain predicts).

**Agent stance for this stage:** every row is an explicit `When -> Then`
edge with a named outcome. If you cannot name the outcome or the
trigger, the concept set is wrong — go back to 01a, do not invent.

## Inputs

| Path | Layer | Section/Scope | Why |
|---|---|---|---|
| `../01_usecase/output/usecase.md` | 4 | Full file | Scenarios to choreograph |
| `../01a_responsibility-map/output/responsibility-map.md` | 4 | Full file | Available concepts and their actions |
| Skill: `clad-chain-table` | 3 | Full file | Chain table reference (see .agents/skills/ directory) |
| `../../../../methodology/architecture/SYNCHRONIZATIONS.md` | 3 | Full file | What syncs are (so the chain table can be lifted into them later) |
| `../../../../templates/chain-table.md` | 3 | Full file | Output template |

## Process

For each named scenario in `01_usecase/output/usecase.md`, produce one
file `output/<scenario-name>-chain.md`. The chain is the ordered
sequence of explicit `When -> Then` steps that fulfils the scenario,
with the downstream action's `Inputs`, resulting `Outcome`, and one-line
justification. Use the actions and concepts already named in the
responsibility map — do not invent new ones.

This mapping is deterministic: one top-level Stage 01 scenario becomes
one Stage 01b chain file. Keep that scenario's extensions in the same
file as additional branch rows when they share the same trigger and user
goal. Do not split ordinary failure extensions into separate chain files.

Each row is one transition branch. If one action can complete with
multiple outcomes that lead to different `Web.respond[...]` contracts or
different next actions, split those branches into separate rows instead
of collapsing them into one line.

A row may also be a **join**: its `When` cell lists several conjuncts
separated by `∧` (U+2227), each optionally named `name:
Concept/action[Outcome]`. Such a row fires once when every conjunct has
completed in the same flow, and still carries exactly one `Then` and one
`Outcome` token. Single-conjunct rows keep the classic form. See
`../../../../methodology/architecture/SYNCHRONIZATIONS.md`.

If a downstream action needs request-originated data, the approved 01b
row must name those carried fields on the trigger contract itself
(for example `Web.request[Routed(email, password)]`), and **every consuming
downstream `when` repeats the same parenthesised field list**. Assignment is
not implicit: a row that consumes `username` must write
`Web.request[Routed(username, password)]` (or the exact sub-list it needs),
not a bare `Web.request[Routed]`. Stage 03 may bind Pattern A values only
from names that 01b has already declared.

**The transport route is a Stage-01b decision.** The bootstrap row's entry
signal (`Web/request[POST /loans]` or `Web/request[route: "loans" ; method:
"POST"]`) is the route Stage 03 will scope syncs to. No earlier stage names a
route (unless `_system/.../port-spec.md` exists), so author it deliberately
here and flag it for the Gate-1 reviewer — it is otherwise a silent choice
with no automated check.

Include a Mermaid `stateDiagram-v2` as a derived view — it is required, and
the gate covers the table and the diagram together (same-turn rule, below).
Do not use `sequenceDiagram`. The diagram must be mechanically derivable from
the canonical table: rows that share a `When` label and a `Then` action collapse
into one arrow (their distinguishing outcomes reappear as that node's outgoing
arrows), and a join row is drawn from the conjunct that completes last with the
other conjuncts named in the label. See
`templates/chain-table.md` §"Diagram (required)".

This stage exists to give the human a single, scenario-shaped review
surface **before** Stage 03 commits the choreography to declarative
sync rules. Reviewing a full sync pack at once is harder than reviewing
one chain table per scenario.


## Progress checklist

- [ ] One chain file per use-case scenario
- [ ] First row is bootstrap entry action (Web/request[routed])
- [ ] Last row is respond action with status code
- [ ] Outcome values match those in the responsibility map
- [ ] Self-audit: `./clad verify` passes
## Outputs

- `output/<scenario-name>-chain.md` — one per scenario in the use case

## Verify

### Automated checks

Run the following before requesting the human gate:

```
python3 ../../../../quality-gate/verify_chain_grammar.py \
  --chain-dir output
python3 ../../../../quality-gate/verify_distinct_outcomes.py \
  --chain-dir output
python3 ../../../../quality-gate/verify_outcome_casing.py \
  --feature ../..
python3 ../../../../quality-gate/verify_chain_map_names.py \
  --resp-map ../01a_responsibility-map/output/responsibility-map.md \
  --chain-dir output
python3 ../../../../quality-gate/verify_chain_outcomes.py \
  --resp-map ../01a_responsibility-map/output/responsibility-map.md \
  --chain-dir output \
  --concept-dir ../02_concepts/output \
  --concept-dir ../../../_system/concepts
python3 ../../../../quality-gate/verify_concept_novelty.py --feature ../..
python3 ../../../../quality-gate/lint_concept_overlap.py --feature ../..
python3 ../../../../quality-gate/verify_file_manifest.py \
  --dir output --expected "<scenario-name>-chain.md"  # one per scenario
python3 ../../../../quality-gate/verify_concept_matrix.py \
  --usecase ../01_usecase/output/usecase.md \
  --chain-dir output \
  --resp-map ../01a_responsibility-map/output/responsibility-map.md
```

- **verify_chain_grammar.py:** every row carries exactly one backticked
  outcome token (no pipe unions, no multi-token cells).
- **verify_distinct_outcomes.py:** a single completion token must not be the
  trigger of two terminal responses with different statuses. When two
  request-level refusals need distinct responses, split them into distinct pure
  guard actions/outcomes before the first write (R23), not one shared `Refused`.
- **verify_outcome_casing.py:** every authored outcome token is
  SCREAMING_SNAKE_CASE (per `FLOW_TOKENS.md` §"Outcome casing").
- **verify_chain_map_names.py:** every chained action name resolves against
  the 01a responsibility map — the chain table is the canonical name source
  downstream, so it must not invent names the map never declared.
- **verify_chain_outcomes.py:** every `When` conjunct's
  `Concept.action[Completion]` is declared by that concept's spec (the feature's
  Stage-02 proposal shadows the canonical corpus). A `reused` concept cannot
  gain an outcome — if the completion is missing, propose an `extends` and
  reopen Stage 01a rather than inventing a completion the concept never emits.
- **verify_concept_novelty.py:** a `new` concept that overlaps an existing
  catalog concept (name + action tokens, threshold
  `concept.novelty.threshold`) must justify the non-fit per near-match in
  the responsibility map's `## Why not existing` section.
- **lint_concept_overlap.py:** advisory — surfaces every close call,
  including justified ones, for the Gate-1 reviewer. Never fails.
- **verify_file_manifest.py:** `output/` contains exactly one
  `<scenario-name>-chain.md` per use-case scenario.
- **verify_concept_matrix.py:** the Axiomatic Design FR×DP matrix
  (advisory — see Stage 03's Verify for the full description) at Gate 1,
  where God-Object/duplication defects are a one-line map edit; read it
  before approving (or run `./clad matrix`).

### Semantic checks (human)

- Every scenario in `01_usecase/output/usecase.md` has exactly one
  chain file.
- The rows in each chain file cover the top-level scenario's main flow
  plus its extensions, not some narrower happy-path-only subset unless
  the Stage 01 scenario itself truly has no extensions.
- Every concept and action that appears in a chain table is listed in
  `01a_responsibility-map/output/responsibility-map.md`.
- The first row of every chain is `Web/request[...] -> Web.request` (R4);
  the last row of every chain is `... -> Web.respond[...]`.
- **One branch per row; one outcome token per row.** An action invoked
  once may complete with several outcomes. Model each outcome as its own
  row: the same source action appears in the `When` cell with a different
  completion token (`Health.check[Healthy]`, `Health.check[Unhealthy]`),
  and each row resolves to its own `Then`/status. That is a branch, not a
  repeated invocation.
- **No duplicate branches.** The same `<Concept>.<action>` must not
  appear twice as a `Then` with the same outcome and target, and two rows
  must not describe the same branch. If two rows are genuinely the same
  branch, merge them; if they are different outcomes of one invocation,
  keep them as separate rows. Do not collapse distinct `Web.respond[...]`
  contracts into a single outcome cell — `verify_chain_grammar.py` requires
  exactly one backticked outcome token per row.
- **Cross-stage check (back):** the chain's trigger and final response
  match the scenario's *Trigger* and *Expected outcomes* in the use
  case.
- **Trigger contract completeness:** if a non-root row's `Then` action
  needs request-originated values, those values are named explicitly on
  the approved trigger token instead of being left implicit for Stage 03
  to recover later.
- **No collapsed branch rows:** if one state would need multiple arrows
  in the derived diagram, the table already contains multiple rows.
  Do not combine distinct `Web.respond[...]` contracts or distinct next
  actions into one canonical row.
- **Refusal before any write (R23).** A refusal that depends only on the
  request — a malformed field, an out-of-range count — must be decided by a
  **pure guard action** *before* the first action in the flow that writes
  concept state, with the writing action gated on the guard's `ok` outcome. A
  refusal whose trigger is a writing action that runs after an earlier write
  leaves permanent partial state (the engine has no rollback). See
  `methodology/implementation/RULES.md` R23.

## Gate instruction — this stage ends a human gate

Run:

```
./clad advance
```

(Long form: `python3 quality-gate/advance.py --feature features/UC-XX-<slug>`.)

`advance.py` owns the gate: it runs `verify_chain_grammar.py` and
`verify_file_manifest.py`, writes the stage receipt, prints the artefact
summary and the `approve_gate.py --gate 1` command, and stops (exit 10).
Present its summary to the human and **wait**. Do NOT run `present_gate.py`
yourself and do NOT edit the gate snapshot (the `Gate N` status lines and
content-hash lines) in `RESUME.md`. You MAY refresh the live working-memory
fields (`Current stage`, `Files touched`, `Next steps`) per AGENTS.md §2.9.

Only after the human explicitly says "approved", run the approval command
`advance.py` printed, then re-run `./clad advance` to cross the gate. Gate 1
is the **Requirements** gate; Stages 02 and 03 auto-advance, and the next
human gate is **Gate 2 (Architecture)** at Stage 03b.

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
