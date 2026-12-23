# Stage 05 — Verify and close

## Pre-condition

`advance.py` enforces stage order and upstream gate approval before this
stage runs — see `STAGES.md` §"Stage lifecycle (standard)". Do not start
until it has printed this stage as `NEXT STAGE`.

## Why this stage exists

The **closing of the contract loop**. Stage 05 is the only place that
proves runtime behaviour matches the use case (Part 1, back-trace) and
that the deployable thing actually runs (Part 2, smoke). Without it,
*merged* is not *done* — and the next session has no resume-point.

> **Completed example.** A worked instance of this stage's output is at
> [`../../../../examples/UC-00-login/stages/05_verify/output/`](../../../../examples/UC-00-login/stages/05_verify/output/) — read it if useful; it is illustrative, not a template.

**Feeds:**

- `trace.md` → the next feature's Stage 00 (the `Resume point:` line is the bridge between features).
- `findings.md` → upstream stage(s) — defects route **back**, never forward.
- `smoke.md` + `tracking.md` → the human (closure evidence).

## Inputs

| Path | Layer | Section/Scope | Why |
|---|---|---|---|
| `../01_usecase/output/usecase.md` | 4 | Full file | Scenarios to verify against |
| `../03_syncs/output/` | 4 | Full file | Authorising sync rules |
| `../04_implement/04c_acceptance-tests/output/acceptance-spec.md` | 4 | Full file | Acceptance Spec + native flow tests for cross-reference |
| (a flow-token log from a representative test run) | 4 | Full file | Runtime evidence |
| Skill: `clad-verification` | 3 | Full file | Verification reference (see .agents/skills/ directory) |
| `../../../../methodology/architecture/FLOW_TOKENS.md` | 3 | §"Required fields" through §"In stage 05_verify/" | Token semantics |
| `../../../../reference-impl/java-legible/README.md` (default profile) | 3 | Full file | Runtime evidence surface for the canonical fire-after-commit profile (`DebugApi`, archived flow records) |
| `../../../../methodology/overlays/TRACKING.md` | 3 | Full file | Optional — only if the TRACKING overlay is in use |

## Process

### Part 1 — Verify (back-trace)

For each named scenario in the use case:

1. Find the root flow token (the `Web.request` matching the
   scenario's trigger).
2. Walk the parent-linked tree of children.
3. Check that the chain matches the syncs in `03_syncs/output/`.
4. Check that no action appears in the chain that is not authorised
   by either a use-case scenario or a sync.
5. Check that the runtime chain actually crossed the bootstrap
   boundary the right way: transport entry -> authorised concept/sync
   chain -> transport exit, rather than being short-circuited inside the
   controller / route handler.

In the Acceptance Spec, additionally cross-reference:
   - Every `## Scenario:` section in
     `../04_implement/04c_acceptance-tests/output/acceptance-spec.md`
     matches a use-case scenario name in `../01_usecase/output/usecase.md`.
   - Every scenario's trace entry references its Acceptance Spec scenario
     name alongside the use-case heading.

When the selected profile exposes a read-oriented runtime debug surface,
use that surface as the default proof source for the walk before you
write `trace.md`. For the Java reference profile, prefer `/api/dev/flows`
to confirm the registered sync plan, `/api/dev/flow/{token}` to inspect
the archived action history for one flow token, `/api/dev/stuck` to rule
out missing `:output`, and `/api/dev/concept/{name}/triples` when you
need to verify concept state alongside the flow trace.

Start the trace from the deterministic skeleton:

```
python3 ../../../../quality-gate/generate_trace.py \
  --feature ../.. --write
```

It emits one section per frozen acceptance-spec scenario. When the debug
surface is reachable, `capture_observations.py` can fill the observed token
chains; otherwise record the commands and responses by hand. Add `--force` only
when intentionally regenerating an existing trace.

Write a per-scenario walk to `output/trace.md`. If anything failed
step 3 or 4, add an entry to `output/findings.md` and mark which
earlier stage owns the defect — **do not proceed to closure** until
findings are resolved.

### Part 2 — Close

Once `trace.md` is clean and `findings.md` is empty (or absent), do
**all three** of the following:

1. **Smoke test the running instance.** Boot the profile (e.g.
   `mvn exec:java` for the Java profile), exercise each scenario's
   trigger by hand or with a small script, and confirm the response
   matches the use case. Capture the commands and observed responses
   in `output/smoke.md`. This is the only step that proves the
   *deployable* artefact, not just the test suite, behaves.
2. **Update tracking** (if the TRACKING overlay is in use). Move the
   roadmap entry from `doing` to `done`; relabel the issue/PR
   `clad:done`; close the issue if appropriate. If the TRACKING
   overlay is not in use, write `output/tracking.md` containing the
   single line `Not applicable — TRACKING overlay not in use.`
3. **Leave a resume-point.** Append a one-line `Resume point:` entry
   to the top of `output/trace.md` describing the next reasonable
   piece of work (typically the next feature, the next iterative
   change, or "no follow-up planned"). The next session's first read
   should land on it.
4. **Close the RESUME.** Set `RESUME.md`'s `Current stage` line to
   `None — feature complete` (and its status accordingly). The
   `./clad` active-feature heuristic treats a RESUME that names any
   stage as in progress, so a feature left at `Stage 04c — …` can
   outrank a genuinely live one — and a command that writes (promotion
   replaces corpus entries) can then target the stale feature and
   overwrite newer content with its older proposal.
   `verify_close_evidence.py` warns when a closed feature still
   advertises a live stage.


## Progress checklist

- [ ] Flow tokens back-traced to use-case scenarios
- [ ] Every scenario marked covered/partial/missing
- [ ] Deployable artefact smoke-tested
- [ ] `trace.md`, `findings.md`, `smoke.md`, `tracking.md` produced
- [ ] (persistent profile) `durable-proof.md` records a passing durable run
- [ ] Self-audit: `./clad verify` passes
## Outputs

- `output/trace.md` — per-scenario verification walk; **also**
  carries the resume-point line at the top
- `output/findings.md` — only if Part 1 found violations
- `output/smoke.md` — recorded smoke run (Part 2.1)
- `output/tracking.md` — closure note (Part 2.2)
- `output/acceptance-evidence.json` — **machine-produced** runtime evidence per
  Acceptance-Spec scenario (token chain, status, body; `readback` for a
  persistent profile), assembled by `capture_observations.py` from what the flow
  tests emitted. Compared to the frozen spec by `verify_acceptance_evidence.py`.
- `output/durable-proof.md` — **only for a persistent profile**
  (`storage.persistent=true`): the durable lane's command and result
  (e.g. `mvn test -Dclad.postgres=true` → `PASS`)

## Verify

Automated close-evidence self-audit (advisory — warnings, never blocks):

```
python3 ../../../../quality-gate/verify_close_evidence.py \
  --feature-root ../.. \
  --test-source-root <APP_TEST_SOURCE_ROOT>
python3 ../../../../quality-gate/verify_adapter_test.py \
  --feature-root ../.. \
  --test-source-root <APP_TEST_SOURCE_ROOT> --require-enabled
python3 ../../../../quality-gate/verify_trace_complete.py \
  --feature-root ../..
python3 ../../../../quality-gate/verify_durable_proof.py \
  --feature ../..
python3 ../../../../quality-gate/verify_acceptance_evidence.py \
  --feature-root ../..
```

- **`verify_trace_complete.py` (blocking):** `trace.md` exists and every
  scenario in the frozen acceptance spec has a matching trace entry.
- **`verify_acceptance_evidence.py` (blocking):** `acceptance-evidence.json`
  carries runtime evidence the flow tests produced, and every scenario's
  observed token chain, status, and response fields match the frozen Acceptance
  Spec (plus a persisted `readback` for a persistent profile). This separates
  "the test predicts this path" from "the running app produced this path". A
  legacy feature (pre-evidence `verification-trace.md`) is grandfathered.
- **`verify_durable_proof.py` (blocking for a persistent profile):** when
  `storage.persistent=true`, `output/durable-proof.md` records the durable
  lane's `Command` (naming `clad.postgres`/`durable`) and a `Result` of `PASS`.
  The durable lane is Docker-gated and outside `test.command`, so without this a
  Postgres-only defect would let the feature close green (finding 19). A
  non-persistent profile skips.
- Confirms `trace.md` (the canonical name) is present and warns on the legacy
  `verification-trace.md`.
- **`verify_adapter_test.py --require-enabled` (blocking):** when an adapter
  surface is declared, a profile-specific end-to-end adapter test must exist
  **and be enabled** (green) under `test.source.root`. Stage 04c already
  requires it to *exist* (it may be `@Disabled` until implementation lands);
  Stage 05 requires it to run. `verify_close_evidence.py` remains an advisory
  cross-check.

- Every scenario has an entry in `trace.md`.
- `findings.md`, if present, names the owning stage for each finding.
- `trace.md` is backed by captured runtime evidence from the profile's
  debug surface or equivalent executed inspection commands, not only by
  predicted test chains.
- The captured runtime evidence shows that transport entry and exit were
  reached through the authorised action/sync chain, not by imperative
  controller branching.
- `smoke.md` exists and contains a real (not predicted) command +
  response per scenario.
- `tracking.md` exists, even if only to record that no overlay is in
  use.
- `trace.md` begins with a `Resume point:` line.
- **Adapter-surface integration test:** features exposing any adapter
  surface (HTTP, CLI, GraphQL, pub/sub) **must** carry a profile-specific
  integration test that exercises that surface end-to-end (response shape
  + state round-tripping). Derived alongside the 04c native flow tests.
  Required, not optional. Distinct from the native acceptance flow tests
  (action token chain).
  A *missing* test now **blocks** at Stage 04c
  (`verify_adapter_test.py`), and an *unenabled* one blocks at Stage 05
  (`--require-enabled`). `verify_close_evidence.py` remains an advisory
  cross-check.
- **Cross-stage check (back):** every flow token observed at runtime
  back-traces to a use-case scenario.

### Acceptance-spec coverage

- Every `## Scenario:` heading in
  `../04_implement/04c_acceptance-tests/output/acceptance-spec.md`
  appears as a heading or cross-reference in `trace.md`.
- The native acceptance tests (run at 04e) pass for the scenarios
  exercised in `smoke.md`.
- The Acceptance Spec scenarios provide no additional coverage beyond
  what the use case already defines — they are a frozen, derived view,
  not a new contract.
- The concept and sync unit suites meet the configured mutation
  threshold (`verify_mutation_score.py`, when `mutation.command` is set).

## Gate

Auto-closes. The agent runs verification scripts, records results
in trace.md, smoke.md, and tracking.md. No human gate required —
the human inspects the results at their convenience.

Any verify-stage finding in trace.md sends the loop back to whichever
stage owns the defect; closure does not run until findings are clear.

## Advancing

> **This is the final stage.** When verification passes, the feature is
> complete. `advance.py` auto-closes the loop; there is no next stage.
>
> To start the next feature, run system-scope Stage 00 at
> [`features/_system/stages/00_actor-goal/CONTEXT.md`](../../../../features/_system/stages/00_actor-goal/CONTEXT.md).
> After that gate passes, copy
> [`templates/feature-skeleton/`](../../../../templates/feature-skeleton/)
> to `features/UC-XX-<slug>/` and begin at
> `stages/01_usecase/CONTEXT.md`.
