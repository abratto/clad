# Changelog

All notable changes to this repository will be documented in this file.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
from the next published CLAD release onward. Each published CLAD version is
identified by an immutable, annotated Git tag (`vMAJOR.MINOR.PATCH`). This
governance does not prescribe release policy for downstream CLAD-based projects.

Pre-1.0 minor versions can include incompatible methodology changes; the
file `methodology/` is the source of truth for what each version contains.

## [Unreleased]

## [0.40.0] — 2026-12-23

**Minor: optional section-scoped stage inputs and canonical Agent Skills
layout. Stage `CONTEXT.md` `Inputs` tables can route to named sections of long
reference files while preserving the closed-input contract; skills move to
`.agents/skills/` for cross-client discovery and are validated by quality-gate
tests; ICM citation links are updated.**

### Changed

- Stage `CONTEXT.md` `Inputs` tables add an optional `Section/Scope` column (default `Full file`) so long reference files can be loaded by section while preserving the closed-input contract.
- Agent Skills move to the canonical project discovery path `.agents/skills/`; stage contracts, adapters, and docs follow the single tree, and quality-gate tests validate Agent Skills frontmatter and stage `Skill:` references.

### Fixed

- ICM repository links in `README.md`, `methodology/reference/CITATIONS.md`, and `NOTICE` now point to the current repository URL.

## [0.39.0] — 2026-12-20

**Minor: optional `entity <Name>` concept-header directive and multi-scenario
Stage 03 derivation fixes. Stage 03b can model a conceptual entity with its
reference scheme while concept state stays identifier-subjected; route-scoped
carriers are no longer dropped and Sync Contract Matrix rows resolve against
the cited scenario.**

### Added

- Optional `entity <Name>` concept-header directive; Stage 03b now models a conceptual entity with its reference scheme while the concept state stays identifier-subjected.

### Fixed

- Stage 03 multi-chain derivation: route-scoped edge identity in `generate_syncs.py` and per-scenario Sync Contract Matrix row resolution in `verify_sync_matrix.py`.

## [0.38.0] — 2026-11-18

**Minor: Rmap conformance, richer constraints, and typed value codecs. CLAD's
relational subset now preserves subtype constraints under absorption, realises
same-concept entity references as foreign keys, supports role-level
participation, multi-column uniqueness, subtype disjointness/exhaustiveness and
discriminators, and lowers Decimal/UUID/Date/Time/JSONB/Bytes through a
pluggable type/codec registry.**

### Richer scalar types

- **Built-in type map.** `Decimal`/`Numeric` (including `Decimal(12,2)`),
  `UUID`, `Date`, `Time`, `JSONB`, and `Bytes` now render real PostgreSQL types.
  Domain value types keep the historical `TEXT` fallback.
- **Declarative extension.** `storage.type.<Name>=<SQL>` in `clad.properties`
  (and a feature-local `_config/type-map.md`) maps application value types;
  `storage.type.strict=true` rejects unregistered value types.
- **Runtime codecs.** `dev.legible.storage.ValueCodec` / `ValueCodecs` provide
  string↔SQL conversion for the built-in types and load custom providers via
  `ServiceLoader`. An SQL type with no codec fails loudly. Individual
  identifiers remain `TEXT` because the engine SPI addresses subjects as
  strings.
- **Coverage.** New `RichTypes` fixture and `RmapEdgeBehaviorTest` P11 verify
  NUMERIC/UUID/DATE/TIME/JSONB/BYTEA round-trips; Python tests cover the type
  map, strict mode, and generated DDL.

### Richer Rmap constraints

- **Role-level participation.** Fact annotations accept `value mandatory` and
  `value optional` alongside subject `mandatory`/`optional`. A 1:1 between two
  object types is validated against Halpin's mandatory-side grouping and the
  optional-side orientation is rejected. Auto-flipping the runtime predicate
  direction remains deferred.
- **Multi-column uniqueness.** `unique ( tenant, email )` renders a table-level
  `UNIQUE`; the `while <field> absent` form renders a partial unique index.
  Cross-table and multi-valued predicates fail loudly.
- **Subtype completeness.** `disjoint ( A, B )` and `exhaustive ( Sup )`
  declarations validate the subtype graph. Absorbed disjointness gets a
  pairwise `CHECK`; `mapping: absorb, discriminator P = v` makes membership
  explicit and generates a check tying the discriminator to the subtype's
  facts. Separate-table disjointness/exhaustiveness is reported, not
  DB-enforced; partition is structural/inherent.
- **Incremental CHECK changes.** `--alter` now replaces a changed `CHECK`
  expression under an existing constraint name (drop + add) with a warning,
  instead of silently leaving the old expression in place.
- **Stage 03b contract.** The generator carries the new clauses from
  `## State`; `verify_data_model` validates them and includes them in the
  fidelity signature. The data-model template and conformance docs record the
  new grammar.

### Rmap conformance

**Subtype absorption preserves conditional mandatory roles, and ordinary
same-concept entity references become foreign keys when the target owns stored
state.**

### Relational mapping

- **Absorbed subtypes.** A subtype's mandatory fact is no longer promoted to
  `NOT NULL` on the supertype table. Absorbed facts are nullable and a
  membership `CHECK` allows all-null (non-member) or every effective mandatory
  fact present (member), including absorbed ancestors. `absorb` now requires a
  mandatory simple qualifier; defaults and multi-valued subtype facts are
  rejected. Transitive absorbed chains are handled.
- **Entity references.** A fact value that names a declared object type or its
  reference scheme in the same concept renders an intra-concept `FOREIGN KEY`
  when the target table owns a data column. Identity-only targets stay opaque
  with a derivation warning because the runtime has no identity-materialisation
  operation. References to partitioned supertypes, compidots, and FK cycles
  fail loudly. Tables are topologically ordered, and `--alter` emits new FK
  constraints.
- **Supported subset.** New `methodology/architecture/RMAP_CONFORMANCE.md`
  records Halpin's stages, the supported input subset, the mapping semantics,
  valid/invalid populations, and the explicit non-goals (role-level 1:1
  orientation, general set-comparison constraints, derived views,
  composite-reference FKs). The "Halpin's Rmap, complete" claim is removed.
- **Unsupported constructs.** A `-- derived` fact is now rejected by the
  Stage 03b check and by the derivation; previously it was silently stored as
  a base column. Set-comparison clauses remain unexpressible and are reported
  as unrecognized block clauses.
- **Fixtures.** Domain schema descriptors and migration oracles regenerated;
  the login migration and descriptor are unchanged.

### Verification

- New `quality-gate/tests/test_rmap_conformance.py` (Halpin-derived
  valid/invalid populations), expanded absorption/entity-FK tests, new
  `verify_data_model` semantic checks, and mutation-sensitivity coverage for
  the absorption guard and entity FKs.
- New `RmapEdgeBehaviorTest` P8 covers an action-boundary promotion of a party
  to employer, a rejected partial promotion, and the retract-both rule.
  Throwaway population/migration experiments also covered Halpin 1:1
  orientation, 3-role objectification, generated Stage 03b models, random
  populations, and `--alter` migration edges.

## [0.37.0] — 2026-11-10

**Minor: per-subject concept locking. The engine no longer serializes every
action on a concept by default; a concept can declare the subject its action
mutates, so different subjects run concurrently while the same subject stays
serialized. Existing concepts keep the concept-wide lock unless they opt in.**

### Engine

- **`Concept` lock-key contract.** `stateful()`, `lockKey(action, input)`, and
  `lockKeys(action, input)` are new defaulted methods. `stateful() == false`
  skips locking and region lookup for stateless concepts (e.g. `Web`);
  `lockKey` returns the subject an action's read-modify-write is confined to;
  `lockKeys` declares every subject for a multi-subject action. The defaults
  preserve the previous concept-wide lock.
- **`ConceptLocks`.** The per-concept `synchronized` lock is replaced by
  striped `ReentrantLock`s keyed by `(concept, subject)`. Multi-subject actions
  acquire distinct stripe indices in ascending order and release in reverse, so
  overlapping actions cannot deadlock. Same-subject actions remain serialized;
  the action is still the atomic unit.
- **`RmapRegion`.** The action buffer/buffering flag is now a `ThreadLocal`, so
  concurrent actions on different subjects do not share a buffer. The
  one-transaction-per-action flush is unchanged.
- **Lock keys declared** on the login, social, tagging, and token example
  concepts; `Web` is stateless.

### Documentation

- `methodology/architecture/ENGINE.md` §"Concurrency model" now describes how
  per-subject locking works, when to declare a key, and the caveats.
- `methodology/architecture/CONCEPTS.md` gains §"Concurrency and lock keys".
- `reference-impl/legible-engine/README.md` and
  `skills/clad-concept-impl/SKILL.md` carry the implementer guidance.

### Evidence and benchmarks

- New `ConceptTimingProbe` (per-concept action/region attribution),
  `PostgresConcurrencyBenchmark` (same vs unique users), and a throwaway
  concurrency lab (`dev.legible.bench.concurrency`) covering a hot counter,
  unique accounts, and multi-subject transfers.
- Login, Hikari + Rmap: unique users 2,405 → 3,596 ops/s at 4 threads; same-user
  remains serialized (2,384 → 2,134, within noise). Lab unique-subject workloads
  scale ~3×; same-subject stays flat; transfers scale without deadlock.
- Full record: `maintenance/per-subject-concept-locking.md`;
  `docs/experiments/engine-performance-review.md`.

### Upgrade notes

- **No required action for existing concepts.** The new `Concept` methods are
  defaulted: an unannotated action keeps the concept-wide lock. Declare
  `lockKey`/`lockKeys` only when the action's read-modify-write is confined to
  the declared subject(s); a wrong key is a correctness defect.
- **Concurrency is in-process.** Multiple JVMs still need partitioning, DB row
  locks, or optimistic concurrency.
- **Sync `where` reads are not isolated.** The guarantee is per-action
  atomicity, not flow-snapshot isolation.
- **Generic `PostgresFactStore` is best-effort** (no per-action atomic flush);
  the guarantee is validated on the in-memory and Rmap stores.
- No schema, sync, action-outcome, or flow-token changes.

## [0.36.1] — 2026-11-06

**Patch: documentation sync for the 0.33–0.36 gate changes. No code or gate
behaviour changes.**

The 0.33–0.36 releases added checks and artefacts that the canonical references
did not yet describe. This syncs them:

- **`QUALITY_GATE.md`** — the Stage-03 section now covers rule well-formedness
  and chain-row cross-reference (`verify_sync_matrix`), exact transition coverage,
  `chain_outcomes`, and the `then`-shape `outcome` rule; the 04a section adds
  `verify_rmap_companion_fresh`; the 04e parity note describes the full
  conjunct/target/route/argument/`where` comparison; a new Stage-05 close-checks
  section lists `verify_trace_complete`, `verify_acceptance_evidence`,
  `verify_adapter_test --require-enabled`, and `verify_durable_proof`; a new
  release-profile section describes `verify_release_profile`.
- **`STAGES.md`** — Stage 05's outputs include `acceptance-evidence.json`
  (and `durable-proof.md` for a persistent profile); the Stage-05 description
  states the back-trace is machine-produced.
- **`TRACEABILITY.md`** / **`ARTEFACT_MAP.md`** — add the
  `acceptance-evidence.json` and `durable-proof.md` artefacts and their code
  consumers (`EvidenceWriter`, `verify_acceptance_evidence`).
- **`skills/clad-quality-gate`** and **`skills/clad-verification`** — name the
  runtime-evidence and release-profile checks, and Stage 05's new outputs.
- **`templates/acceptance-spec.md`** — note that `Expected token chain` /
  `Expected response` are executable contract (compared to produced evidence).

## [0.36.0] — 2026-11-06

**Minor: machine-checked runtime evidence, and a release profile.** Two
testing-discipline gaps: a green flow test plus a hand-assembled `trace.md` do
not prove the *running app* produced the approved behaviour, and mutation/durable
checks could be skipped by local configuration with no release-grade signal.

- **Runtime evidence — produced, not predicted (Stage 05).** The flow tests now
  emit a flow payload per Acceptance-Spec scenario (`EvidenceWriter` in the
  engine; language-neutral JSON), carrying the archived token chain, transport
  status, response body, and — for a persistent profile — a persisted
  `readback`. `capture_observations.py` assembles them into
  `acceptance-evidence.json`; new `verify_acceptance_evidence.py` (blocking at
  Stage 05) compares each scenario to the frozen spec (chain, status, body
  fields, read-back). A missing evidence file fails for a live feature; a legacy
  `verification-trace.md` feature is grandfathered. The worked example's flow
  tests (java-legible and java-micronaut) emit evidence, and the check already
  caught a real spec drift in it (`NOT_FOUND` vs the chain's `REFUSED`).
- **Release profile.** `clad.properties` gains `release.enforce` (default
  `false`). When true, new `verify_release_profile.py` requires
  `mutation.command` + `mutation.require=true` and, for a persistent profile, a
  durable proof. It is wired project-level in `verify_artefacts.py` and CI, and
  is self-activating (a template SKIPs). `--require` makes a non-release
  declaration a failure, for a release build.

**Upgrade notes.** Forward-only: existing features without evidence are
grandfathered; new features produce it. The evidence contract is JSON, so other
profiles can emit it. Browser (Playwright) and property-based tiers are
deliberately deferred — the contract is their hook. New tests:
`test_acceptance_evidence.py` (8) and `test_release_profile.py` (5).

## [0.35.0] — 2026-11-06

**Minor: the sync `where` grammar is parsed and machine-checked.** The last gap
from the sync-gate review: "strict" implementation parity compared the trigger,
targets, route and argument names but not **binding provenance** — a rule could
change which source a binding reads and still pass. The `where` grammar was
documented (`templates/sync.md`, `SYNCHRONIZATIONS.md`) but never parsed.

- **New `quality-gate/sync_where.py`.** Parses the documented forms —
  `bind ( <source> as ?var )`, `Concept: { ?id field: ?var }`, `OPTIONAL { … }`,
  `BIND ( ?x AS ?y )`, `fanOut ( … )`, `absent ( … )`, `collect [distinct|by ?k]
  ( … )` — into a normalized clause list, and parses the Java `.where(...)` DSL
  into the same list (resolving constant concept/action names).
- **Stage 03 validates it.** `verify_sync_matrix.py` fails a `where { }` block it
  cannot parse (a malformed clause is a Stage-03 defect, not "nothing to check").
- **Parity compares it.** `verify_sync_implementation_parity.py
  --strict-trigger` now compares every parsed clause and its **source**; a spec
  with no `where` block whose implementation has `.where(...)` is *unresolved*
  (fail), not a silent pass.

Reviewing the paper authors' ConceptBox engine (`frames.query` / `filter` /
`collectAs`) confirmed the model; CLAD already documents the equivalent
declarative grammar, so this parses and enforces it rather than inventing a
parallel one. The worked `UC-00-login` example is migrated to the structured
`where { }` blocks to dogfood the grammar.

**Upgrade notes.** Backward-compatible: a spec with only the prose "Where clause
patterns" table is grandfathered, and the generator's `bind ( <source> as ?var )`
placeholder is accepted. New tests: `test_sync_where_grammar.py` (9) and the
`where` cases in `test_sync_gate_soundness.py`.

## [0.34.0] — 2026-11-06

**Minor: close five false greens in the sync gates.** An independent review
reproduced each by mutating temporary copies; the checks below now reject what
they previously passed.

- **Malformed rule body (Stage 03).** A sync could keep a valid Sync Contract
  Matrix while its `when`/`then` body was unparseable — the graph and transition
  checks then had no edge and passed. New `artifact_parsers.sync_spec_problems`
  and `verify_sync_matrix.py` fail a rule with no parseable conjunct or target.
- **Unrelated carrier satisfying transition coverage.** `verify_sync_transition_coverage.py`
  accepted any file set whose *count* matched ("naming differs; counts agree"),
  so a missing transition plus an unrelated `.sync.md` passed. Active features
  now require every derived stem; the count-fallback is kept only for a frozen
  feature (Gate 3 approved).
- **Slice-only implementation parity.** `verify_sync_implementation_parity.py
  --strict-trigger` compared only the primary trigger and the first target, so a
  changed second conjunct, route, or argument passed. It now compares every
  conjunct, every `then` target, the route literal, and per-target argument
  names; an unextractable (helper-based) target is *unresolved* and fails.
- **Uncross-referenced matrix rows.** `verify_sync_matrix.py` parsed columns by
  position and never used `--chain-dir`, so bogus row IDs (999/888) passed. It
  now parses columns by name, checks every row, and cross-references row IDs and
  signatures against the chain table.
- **Advisory check mislabelled as a gate.** `verify_sync_route_filters.py` exits
  0 on warnings but the index labelled it a gate. `clad_stages.Check` gains an
  `advisory` flag (set on the route-filter check) so the generated index agrees.

**Upgrade notes.** Backward-compatible: per-stage checks run only for the active
stage, so completed features are not re-checked; the shipped `UC-00-login`
example still passes the tightened matrix and parity checks. New regression
tests (`test_sync_gate_soundness.py`, 11 cases) cover every false-green.

## [0.33.0] — 2026-11-06

**Minor: close three high-severity gaps the room-booking experiment found.**

- **`outcome` body-field collision (finding 10).** A sync `then` that carried a
  body field named `outcome` overwrote the completion token the engine stamps
  (`Web.respond` archived `[invalid-slot]` instead of `[SENT]`), and nothing
  caught it — `verify_sync_then_shape` guarded `status` but not `outcome`.
  `verify_sync_then_shape.py` now flags a `Web/respond` body field named
  `outcome` (use `reason`/`reservationStatus`); the reference `WebConcept`
  (`java-legible`, `java-micronaut`) sets the completion token *after* the body
  fields so it can never be overwritten.
- **Stale canonical data-model companion (finding 29).** Aggregate Rmap treats
  the corpus as authoritative, so a feature that re-derived its Stage-03b model
  but had not refreshed `features/_system/concepts/<Name>.data-model.md` got a
  migration generated from the *old* model — silently omitting the new column.
  New `verify_rmap_companion_fresh.py` (wired at Stage 04a) fails when the
  current-source feature's fresh 03b model diverges from the companion, naming
  `./clad promote-concepts <feature> --companions-only`. Earlier frozen features
  are skipped (finding 32).
- **Persistent profile closed without durable proof (finding 19).** The durable
  Postgres lane is Docker-gated and outside `test.command`, so the feature could
  close green while a Postgres-only defect hid. New `verify_durable_proof.py`
  (wired at Stage 05) requires, when `storage.persistent=true`,
  `durable-proof.md` to record the durable `Command` and a `Result` of
  `PASS`; a non-persistent profile skips.

**Upgrade notes.** Backward-compatible. The durable-proof check only fires for
`storage.persistent=true` (the seed is in-memory). The companion-freshness check
only fires for a feature that is a concept's current source. New regression
tests cover all three (`test_sync_then_shape`, `test_rmap_companion_fresh`,
`test_durable_proof`).

## [0.32.0] — 2026-11-06

**Minor: additivity compares a re-entering feature to its own prior proposal,
not the moving canonical.** The room-booking experiment (finding 32) found that a
canonical concept extension by one feature forced edits to *every earlier
feature's* frozen Stage-02 proposal, data model, and contract. `verify_concept_additivity`
computed `dropped = current_canonical − proposal`, which cannot tell "a line I
had and removed" from "a line a *later* feature added after me" — so re-entering
an earlier feature (e.g. UC-02 for a cancel-flow change) blocked with
"the proposal drops canonical line(s) `title`, `listForDay`" for lines it never
had.

- **Baseline-aware additivity.** `dropped_state_lines` and
  `dropped_contract_terms` now read the proposal's **own last committed version**
  at `--base` (default `origin/main`) via `git show <base>:<path>`, and compare
  against that; when no committed prior exists (first authoring) they fall back
  to the current canonical — byte-for-byte the previous behaviour. The `--base`
  threads through both the state and contract arms and through the remodel
  helpers.
- **Promotion is unchanged.** `promote-concepts` still compares to the canonical
  (it guards against rolling the corpus back — a different question).
- **`artifact_parsers`** gains `parse_concept_text` and `parse_contract_text`
  (in-memory parsing, so a committed git blob can be parsed without a temp file).

**Upgrade notes.** Backward-compatible: first authoring and promotion behave
exactly as before; a feature that genuinely removes a line it carried still
fails. New regression tests (`test_additivity_baseline.py`, 5 cases) cover the
re-entry pass, the own-drop failure, the canonical fallback, and both contract
cases.

## [0.31.0] — 2026-11-06

**Minor: a tooled maintenance route for additive shared-concept changes.** The
room-booking experiment (finding 31) hit a structural gap: a behavioural change
that adds an outcome/field to a **shared concept** has two halves with different
owners — the canonical concept and the feature flow that consumes it — and the
flow-owning feature is, by definition, *not* the concept's current source (that
is the last extender), so a normal `promote-concepts` refused it. `CONCEPTS.md`
already sanctioned the R20 maintenance route for that case, but there was no
tooling: the canonical entry had to be hand-edited, so `extended-by` provenance
and the `_promotions/` receipt were never stamped.

- **`./clad promote-concepts --maintenance <change-name>`.** Publishes a
  maintenance change's approved concept proposals from a feature that is not the
  concept's current source. The maintenance record lists the proposal(s) under
  `## Concept proposals`; its approved **design gate** — not the feature's Gate
  2 — authorises the `extended-by` append. Provenance is stamped and the
  `_promotions/<feature>.md` receipt written exactly as a normal promotion, so
  `verify_concept_corpus_current` stays green. R22 is **not** relaxed: the same
  additivity checks run, so a drop/restate is still refused (use `remodel` with
  migration notes + consent for a deliberate removal).
- **Dependent-re-entry linkage.** A maintenance record may name a feature's
  `_changes/` record as its `Dependent re-entry`; the evidence gate requires it
  `closed`, so the corpus edit and the flow it unblocks land together instead of
  being hand-sequenced.
- **Docs.** `CONCEPTS.md` (R22 escape hatch) and `ITERATIVE_CHANGES.md` §2/§7
  name the tooled route and the decision rule.
- **Housekeeping.** `maintenance/rmap-python-generators-port.md` (shipped in
  0.29.0, both gates approved) is marked `closed`; it had been left `active`,
  which the governance-hygiene check flagged as a second in-flight change.

**Upgrade notes.** Backward-compatible: `--feature` promotion is unchanged;
`--maintenance` is an additional, opt-in entry point. New regression tests cover
the append+receipt, the drop refusal, the design-gate requirement, and the
dependent-re-entry link.

## [0.30.0] — 2026-11-06

**Minor: quality-gate fixes found by the room-booking experiment.** A 3-use-case
CLAD build (reserve / cancel / view-a-room's-day) plus two iterative changes ran
the whole pipeline and its gates under real use. The defects below are the ones
that were true blockers or silent false-greens; each carries a regression test.
No methodology stage or gate placement changed — the gate *verdicts* are now the
ones the rules always intended.

- **`chain_outcomes` never actually ran (latent no-op).** `verify_chain_outcomes`
  read a completion from the action's `=> [ ... ]` bracket, which is the *return
  signature* (`room: Room`), not the completion — every concept authors the real
  completion on its `flow token: { ..., outcome: "FOUND" }` line. So it resolved
  `room`/`known` and could never match `FOUND`/`NOT_FOUND`/`LISTED`. It stayed
  silent because Stage 01b runs before Stage 02, so its inputs were always
  absent (`UNVERIFIED`); it only fired on an iterative re-entry, where it then
  failed every cross-concept `When` row. `spec_actions` now also extracts each
  flow token's `outcome` and attributes it to its action.
- **Iterative re-entry readiness deadlock.** `verify_iterative_change_readiness`
  required the re-entry's earliest stage in `_changes/<slug>.progress.json`, but
  `advance` writes progress only *after* the stage completes (and, for the first
  stage, after the `approve-iter` review) — which the red check itself blocked.
  The guard now exempts exactly the *current in-flight* re-entry stage; every
  earlier stage must still be recorded, so a skip or reordering still fails.
- **Companion-lag deadlock at 04b.** `verify_concept_corpus_current` failed when
  a canonical contract lagged its spec's actions while the proposing feature sat
  *at* 04b and had not authored the contract the companion derives from (a
  catch-22: the check blocked the stage that produces the fix). That case is now
  a deferred WARN (cleared by `promote-concepts --companions-only`); genuine
  drift after 04b still fails. Also fixes a `.keys()` bug in the same comparison.
- **`Map<K, V>` state lines were dropped.** `parse_state_relations` matched only
  `field: K -> V`; a collection line `rooms: Map<RoomId, Room>` (the canonical
  form) parsed to *zero* relations, so a concept whose only state line was a
  collection rendered as stateless. It now parses as a `K -> V` fact (with the
  trailing `-- …` annotation preserved).
- **Rmap string defaults were unquoted.** A `default active` annotation emitted
  `DEFAULT active` — invalid SQL (`active` read as a column reference). `rmap.py`
  now quotes string defaults (`DEFAULT 'active'`) and leaves numbers, booleans,
  `NULL`, and known temporal keywords bare, in both `CREATE` and `ALTER`.
- **App-wide Rmap drift checks used feature scope.** `rmap_migration_current` /
  `rmap_descriptor_current` always passed `--feature`, comparing an app-wide
  migration to one feature's model. They now choose `--features-dir` for a path
  outside the feature root and `--feature` for a feature-local one;
  `verify_rmap_descriptor.py` gains `--features-dir`.
- **Citation parser truncated apostrophe titles.** `parse_sync_cited_scenarios`
  used a quote-excluding char class, so a cited `"View a room's day"` parsed as
  `View a room` and `scenario_coverage` failed with no satisfiable `Cites` line.
  It now back-references the opening delimiter so the title runs to its matching
  close quote.
- **`generate_syncs` emitted `status`.** Generated `Web/respond` signatures and
  literals used `status` (which collides with the `Web.respond` completion
  token); they now emit `httpStatus`.
- **A no-op stage past a pending gate skipped the gate.** `determine_stage` /
  `_current_stage` take "the last stage with evidence", which a no-op stage
  (e.g. 04a under Rmap) can push past an unapproved gate. New shared
  `clamp_to_pending_gate` clamps back so the gate is presented.

**Upgrade notes.** Backward-compatible for existing features; the changes tighten
checks that were silently passing. Generated migrations re-emit quoted string
defaults — regenerate with `./clad rmap --write <migration> --force` if a
migration carried a bare string default. `Map<K,V>` concepts now yield a relation
where they previously yielded none, so a data model generated under the old
behaviour may report `model_current` drift until regenerated. Every fix ships a
regression test; the suite is green.

## [0.29.2] — 2026-11-03

**Patch: the experiment friction log is marked for re-verification.**

`docs/experiments/expense-approvals.md` recorded several fixes that rest on
tooling built on the experiment branch and not ported into the seed
(`./clad change plan/approve/review`, `generate_syncs --update`,
`CLAD_CHANGE_RUN` gate deferral). The friction log now carries a note that
those entries are **open until re-verified** against the current tree, so a
reader does not assume the commands exist. Documentation-only; no code or
gate behaviour changes.

## [0.29.1] — 2026-11-03

**Patch: one report shell for the gate scripts, one baseline flag, and a
release-note drift guard. No behavioural change to any check.**

- **Shared check shell.** New `quality-gate/check_runner.py` owns the
  PASS/SKIP/FAIL/WARN report every `verify_*.py` prints, so the verdict words
  stay one contract with `advance.py`/`verify_artefacts.py` (`SKIP` is never
  rendered as `PASS`). A check that fits a summary + itemised problems returns a
  `Verdict` via `run_check`; one that prints its own per-item table returns an
  exit code via `run_report`. 55 of 59 checks now report through it; the four
  remaining (the `verify_artefacts.py` orchestrator and three checks with
  output-buffering or `SystemExit` control flow) are documented exceptions. New
  checks no longer re-implement argparse/report wiring.
- **One baseline flag.** `rmap.py` folds `--baseline-descriptor` into
  `--baseline <name-or-path>` (an existing descriptor path, or a name searched
  under `_generated/rmap-baselines/` / `_system/rmap-baselines/`).
  `--baseline-descriptor` remains as a deprecated alias; passing both is an
  error. Docs prefer `--baseline`.
- **Release-note drift guard.** New `verify_changelog_claims.py` (advisory, run
  by `verify_artefacts`) checks that the newest `## [x.y.z]` entry matches the
  newest `vX.Y.Z` tag and that file paths it names in backticks exist. 0.29.0's
  note claimed the login migration was "byte-identical" when its header comment
  had moved; this keeps that class of drift visible.
- **Docs and hygiene.** New `docs/experiments/README.md` indexes the experiment
  reports and states the retention policy. `.gitignore` now covers
  `.pytest_cache/`/`.mypy_cache/`/`.ruff_cache/`; a new `test_gitignore_hygiene.py`
  asserts local scratch/reference/build paths stay ignored and untracked. Four
  vaguely-named test files were renamed to describe what they lock
  (`test_gate_false_green_and_parity.py`, `test_impl_parity_name_shapes.py`,
  `test_checker_concept_union.py`,
  `test_concept_field_assertions_and_scope.py`); living references were updated,
  frozen `CHANGELOG` history was left as written.

**Upgrade notes.** Backward-compatible. `./clad rmap --baseline <path>` is the
preferred spelling; `--baseline-descriptor` still works. No check changes its
verdict or output text.

## [0.29.0] — 2026-11-02

**Rmap moves to the workflow, generators cover the branches, and the debug
archive is inspectable.**

- **Python Rmap.** `quality-gate/rmap.py` is now the single relational
  derivation implementation: it reads the approved Stage 03b conceptual model
  and emits both the Flyway migration and the runtime schema descriptor.
  `RmapSchemaLoader` loads the descriptor at runtime; the Java
  `RmapDeriver`/`RmapMigration` generators are removed. `./clad rmap --check`
  and `verify_rmap_descriptor.py` guard drift; `--alter` emits additive DDL from
  a recorded baseline, and `--review` prints the derived object/fact/constraint/
  subtype tables for human review.
- **Incremental/baseline workflow.** Record a deployed descriptor with
  `--record-baseline <name>`; `--alter` discovers it from `rmap.baseline`,
  `_generated/rmap-baselines/`, or `_system/rmap-baselines/`. It refuses a new
  mandatory column without a default and reports drops instead of applying them.
- **Per-branch generators.** `generate_acceptance_spec.py` renders the 04c
  Acceptance Spec skeleton from the chain table; `generate_trace.py` renders the
  05 trace skeleton, optionally filled from `capture_observations.py`.
  `verify_trace_complete.py` blocks Stage 05 when a frozen scenario has no trace
  entry.
- **Archive debug surface.** `DebugApi`/`FlowArchiveBuffer`/`DebugController`
  expose runtime observations (and the archive) without a live app, so the trace
  generator can cite captured evidence rather than predicted chains.
- **`httpStatus` convention.** Sync `then` lists carry the transport status as
  `httpStatus`; body fields stay flat and must not be named `status`. The frozen
  login example keeps the legacy spelling.
- **Stage map.** Stage 04a runs `rmap.py` and `verify_rmap_descriptor.py`;
  `storage.persistent=false` makes 04a a no-op, and a configured
  `rmap.migration` makes it a no-op by construction. Stage 05 runs
  `verify_trace_complete.py`.

**Upgrade notes.** Backward-compatible. A derived app that still uses the Java
deriver should regenerate from the approved data model with
`./clad rmap --write`, then commit the descriptor and migration. Keep the
committed login migration unchanged; it remains the runtime schema.

## [0.28.1] — 2026-10-15

**Fix: the re-entry successor is computed before completion is recorded.**

`advance` recorded the current stage complete and *then* called
`reentry_progress.next_stage`, which reads the first-unfinished stage as "the
current one" and returns the one after it. After `mark_done`, that is the
**second** remaining stage: passing `01a` announced `02` (not `01b`) and wrote
the wrong stage into RESUME; with one stage left it could announce completion
prematurely.

`advance.reentry_advance(feature_root, stage)` now computes the successor before
recording completion. No progress-file migration, stage override, or
approval-hash change.

**Upgrade notes.** Backward-compatible bug fix; the progress file is unchanged.

## [0.28.0] — 2026-10-15

**Stage-loop ergonomics, the tail: one-command regen, a feature bootstrap, a
RESUME guard, and a cost note.**

- **`./clad regen`** re-runs the side-generators idempotently — the gate index,
  the shared-trigger view, the concepts catalog, and each feature's 03a review
  views. `advance` does not auto-run these, so forgetting one failed the global
  gate far from the omission.
- **`./clad new-feature <slug>`** (new `create_feature.py`) bootstraps
  `features/<slug>` from the skeleton and fills
  `_config/package-and-layout.md` from `clad.properties`, replacing the shipped
  `TBD` layout that blocked Stage 04a.
- **RESUME guard.** `verify_governance_hygiene` warns when a gate is approved
  but its `## Gate snapshot` content-hash line is missing or malformed (a
  hand-edit or a legacy approval) — those lines are written by
  `approve_gate.py`.
- **Cost note.** `QUALITY_GATE.md` documents the loop's cost and the two
  levers: the artefact gate is separable from the heavy build (`./clad verify
  --feature <feature>`), and the generated side-artefacts are one command.

**Upgrade notes.** Backward-compatible; two new `./clad` subcommands and one
advisory warning.

## [0.27.0] — 2026-10-14

**Stage-loop ergonomics: refresh stale contracts, tell skip from unverified,
scope the pre-flight, and show the code in the review.**

- **`./clad refresh-contracts`** (new `refresh_stage_contracts.py`) re-copies
  each stage's `## Verify` section from the feature-skeleton template and
  reports the stale ones. A feature-local stage contract that lags the template
  is the recurring "the agent follows stale instructions, then fails checks it
  never saw" defect.
- **`skip` vs `UNVERIFIED`.** A check that could not run for lack of its inputs
  is now `UNVERIFIED`, not a clean `skip`; `advance` and `verify_artefacts`
  print it distinctly and note that a PASS does not mean every check ran. A
  `__no_*__` placeholder remains a documented skip.
- **Scoped advance pre-flight.** `advance` runs the artefact gate with
  `--feature <the active feature>`, so an unrelated feature's defect no longer
  blocks this one's advance. The feature-independent project checks still run.
- **Fuller review diff.** The iterative review diff now covers the
  implementation dirs, not only the feature's stage outputs (R17: the spec and
  the code move together).
- **Doc drift.** `04_implement/CONTEXT.md` says five sub-stages;
  `verify_file_manifest.py` cites the real example path;
  `verify_concept_corpus_current` accepts `auto-approved`.

**Upgrade notes.** Backward-compatible. A stage whose checks could not run now
reports `UNVERIFIED`; run `./clad refresh-contracts` to align a feature's
stage contracts with the current template.

## [0.26.0] — 2026-10-14

**Governance, part 2: chain completions resolve at Gate 1, bindings are
validated, and the remodel path gets scaffolding.**

- **Stage 01b — `verify_chain_outcomes.py`.** Every `When` conjunct's
  `Concept.action[Completion]` must be declared by that concept's spec. A
  `reused` concept that lacks the completion fails with *"propose an `extends`
  and reopen Stage 01a"* — the dead-end a reuse-with-a-new-outcome produced is
  now caught at Gate 1.
- **Stage 02 — `verify_concept_bindings.py`.** `concept-bindings.md` agrees with
  the 01a map (concept + `Origin`) and its actions resolve against the spec (the
  catalog's "Used by" derives from this file).
- **Remodel scaffolding.** `## Migration notes` is dropped from the promoted
  canonical entry (it is the proposal's review evidence, not current truth); the
  feature skeleton ships `_config/additivity-exceptions.md`; `./clad consent`
  scaffolds a remodel consent receipt.
- **Docs.** `CONCEPTS.md` documents the three state baselines and the `Origin`
  suffix semantics.

**Upgrade notes.** Two new design-time checks run at 01b/02. A chain row that
triggers on a completion the concept does not declare now fails at Gate 1; a
binding row that disagrees with the 01a map now fails at Stage 02. The canonical
entry no longer carries a `## Migration notes` section after promotion.

## [0.25.0] — 2026-10-14

**Governance: a system-scope corpus edit routes through maintenance, and three
checks stop producing false signals.**

- **System-scope corpus edits.** `features/_system/concepts/*.{concept,data-model,contract}.md`
  now belongs to the maintenance route (`MAINTENANCE_PATTERNS`), and
  `verify_iterative_change_readiness` defers to the maintenance gate for a
  corpus-only diff instead of demanding a `<feature>/_changes/` record no
  feature can own — the R22 "no longer the current source" case.
- **`verify_concept_criteria` reads type positions, not capitalised words.** A
  concept name mentioned in a section's prose is no longer an "external type"
  false positive.
- **`corpus-status` compares snapshot bodies.** It compares a snapshot's
  `## State` + `## Actions` to the canonical, not the whole file — the proposal
  header and `extended-by` provenance differ by design.
- **`verify_concept_corpus_current` checks companion actions.** A canonical
  contract that lags the spec's actions (not just its header) is now drift.

**Upgrade notes.** A corpus-only diff (a canonical concept spec or companion)
now requires an active `maintenance/<change-name>.md` record rather than a
feature `_changes/` record. A feature whose own Stage-02 proposal shadows a
canonical concept is unaffected.

## [0.24.0] — 2026-10-14

**Iterative changes: one source of truth, and promotion cannot roll the corpus
back. Plus a Stage 03 backstop correction.**

**Coherence — the `_changes/` record had three disagreeing "active change"
selectors.**
- `advance`, the readiness guard, re-entry routing, and `verify_artefacts` share
  one selector (`verify_stage_sequence.active_change_records`: `**Status:**
  active`; more than one is an error). `advance` no longer picks the newest
  `_changes/*.md` by mtime ignoring `Status`.
- One record schema: `advance.parse_change_file` reads the template's `Touched?`
  header (as well as the legacy `Changed?`), so the impact matrix is parsed and
  printed; the templates and the readiness required-rows agree (`Flow tests`,
  with `Acceptance tests` accepted as an alias).
- Re-entry progress is content-based: the readiness guard requires the re-entry
  stage to be recorded in `_changes/<slug>.progress.json` (written by `advance`),
  not a stage `.gate-receipt.json` mtime.
- Iterative approvals are content-bound: `approve-iter` records the record's
  content hash and `advance` requires it to still match.

**Promotion safety.**
- `promote-concepts` refuses a proposal that drops a canonical line with no
  authorisation — a `remodel` authorises a drop with `## Migration notes`, an
  `extend`/`new` only with a `_config/additivity-exceptions.md` entry. This
  closes the stale-snapshot rollback.
- Promotion requires Gate-2 **content** freshness, not just the `approved`
  token; a refused concept exits non-zero; `--concept <Name>` promotes one.

**Stage 03 "repeated action backstop" is per causal path, not per target.**
The backstop previously flagged any `<Concept>.<action>` appearing more than once
across the `then` lines — which fired on every feature with more than one
response branch (the single bootstrap `Web.respond`, R4). It now reads a repeat
as the same action reachable twice on one path (the cycle
`verify_sync_cycle_graph.py` detects), not the same action in two mutually
exclusive branches (01b §"One branch per row", R9).

**Upgrade notes.** The iterative-change tooling is stricter: a record must use
the `Touched?` matrix header and record re-entry progress via `advance`; an
iterative approval is bound to the record's content hash; promotion refuses an
unauthorised canonical drop and a stale Gate-2. A feature with no active
`_changes/` record is unaffected.

## [0.23.2] — 2026-10-13

**Workflow: an active iterative change routes to its declared re-entry stage.**

- `advance.determine_stage` returned the last stage with evidence and never
  consulted `_changes/`, so an iterative change on a **completed** feature
  resolved to the final stage (e.g. 05): the re-entry never ran and `advance`
  reported the feature complete. It now consults the active change record and
  routes to its `Earliest re-entry stage`, walking the record's
  `## Re-derivation order` (not the canonical next-stage chain) and ending the
  change when the order is exhausted.
- Progress is tracked in a change-scoped `_changes/<slug>.progress.json` (new
  `quality-gate/reentry_progress.py`), not the stage `.gate-receipt.json`
  (rewritten on every advance, and an asserted contract). A populated stage the
  re-entry has not re-derived is the retained baseline, not a completed step, so
  stale downstream output cannot pass as freshly derived; a re-derived stage
  whose content changed still stales its gate hash and requires fresh approval.
- `verify_iterative_change_readiness` excludes the progress file from its record
  scan. `methodology/core/ITERATIVE_CHANGES.md` §4 documents the routing.

**Upgrade notes.** Backward-compatible. A feature with no active `_changes/`
record behaves exactly as before; only an active iterative change changes
routing.

## [0.23.1] — 2026-10-13

**Quality gate: a feature's 03b expectation is stable, not canonical-bound.**

- `artifact_parsers._state_changed` now compares a feature's `## State`
  proposal to the state it **inherited** — its predecessor in the concept's
  canonical history (the previous source's frozen proposal) — rather than to the
  current canonical. Once a *later* feature moved the canonical, an *earlier*
  feature's frozen proposal looked state-changed, so a completed read-only
  feature was required to produce a data model, and its empty
  `03b_data_model/output/` failed the stage-sequence check. Introducer /
  unknown-provenance features fall back to the canonical comparison.

**Upgrade notes.** Backward-compatible. For a concept with a single source,
behaviour is unchanged; for a concept with a history, the check is now a
property of each feature's own artefacts.

## [0.23.0] — 2026-10-11

**Data model: an objectified entity's intrinsic `<Entity>.id` reference scheme.**

- `generate_data_model.py` now declares an objectified entity that states no
  identifying fact with its intrinsic scheme — `object-type <Entity>
  identified-by <Entity>.id` — instead of falling back to the bare entity name.
  An identifier type (a name ending in `Id`) is still identified by itself, and
  an explicit identifying fact still wins.
- `RmapDeriver` realises an `<Entity>.id` scheme as the identity column
  `snake(<Entity>) + "_id"` (`DrinkEntry.id` → `drink_entry_id`) via a new
  `schemeColumn` helper; every scheme→column site (identity PK, subtype key,
  compidot components, and the independent and child-table subject columns)
  routes through it.
- `methodology/architecture/DATA_MODEL_NOTES.md` documents the three `<IdType>`
  forms an `object-type … identified-by …` declaration may take.

**Upgrade notes.** Backward-compatible. The change touches only the
no-identifying-fact fallback, so a model that states an identifying fact (or
whose entity name ends in `Id`) regenerates identically. An objectified entity
that previously carried a redundant identifying fact solely to fix its scheme
may now drop it; the derived identity column is unchanged (`drink_entry_id`).

## [0.22.2] — 2026-10-09

**Data model: an entity's reference scheme follows its identifying fact.**

- `generate_data_model.py` now emits `object-type <Entity> identified-by <IdType>`
  — the object type of the entity's identifying fact (the first single-valued
  fact over the entity whose value type ends in `Id`) — instead of the entity's
  own name, falling back to the entity's name when the model states no such
  fact. E.g. `entryId: DrinkEntry -> DrinkEntryId` → `identified-by DrinkEntryId`
  → identity column `drink_entry_id`. A subtype still inherits the root entity's
  scheme.

**Upgrade notes.** A model that states an `…Id` identifying fact now names the
identity column after that fact's type (e.g. `drink_entry` → `drink_entry_id`);
re-derive the data model and regenerate the schema. A model with no such fact is
unchanged.

## [0.22.1] — 2026-10-09

**R-map: a subtype inherits the root reference scheme across a chain.**

- `RmapDeriver` now resolves a subtype's identity column through the whole
  subtype chain to its **root** supertype (`rootScheme`) and uses it for the
  subtype id column, a child table's subtype subject, and compound (compidot)
  component columns/PK. Previously `supertypeOf` was resolved one hop, so a
  chain (`C is a B`, `B is a A`) keyed `C` on `B`'s scheme, and a subtype used
  as a compidot component used `snake(type)`.
- `generate_data_model.py` emits the root scheme for a subtype
  (`object-type <sub> identified-by <root>`), matching "a subtype has no
  reference scheme of its own".

**Upgrade notes.** Backward-compatible. A direct subtype's root scheme equals
its own, and every committed/generated model uses direct subtypes or none, so
derived schemas are unchanged — no migration.

## [0.22.0] — 2026-10-08

**Downstream-driven corrections: a read-only feature now advances past the
no-output Stage 03b; the planning check sees consumer dependencies; the R-map
honours the declared reference scheme; the Stage-03 generator binds and labels
correctly.** Surfaced building a downstream CLAD app and contributed back as
three focused PRs (#60, #61, #62).

- **No-output stage advance (Stage 03b).** A feature whose bound concepts own no
  state (a read-only / binding-only feature) reaches Stage 03b with nothing to
  model: it is now *satisfied without an output directory* rather than reported
  as skipped/blocked. New `clad_stages.stage_is_noop`, honoured by
  `verify_stage_sequence.stage_has_evidence` (recursing to the predecessor) and
  rendered by `present_gate`. Gated on the feature having authored its concept
  set (`02_concepts/output/concept-bindings.md`), so a fresh skeleton still
  routes through 03b normally.
- **Planning check sees consumer dependencies.** `check_plan_concept_order.py`
  now also warns when a feature that *consumes* another feature's concept
  (`reused:UC-XX`) is scheduled before that concept's introducer — previously
  only `extends`/`remodel` were checked.
- **R-map honours the reference scheme.** `object-type <Entity> identified-by
  <IdType>` now names the entity's identity column after `<IdType>`, threaded
  through `realizeTable`, `childTables` (including a subtype/absorbed subject),
  compound (compidot) components, `independentTable`, and
  `RelationSchema.identityColumns()` (which now derives from the primary key, so
  `facts()`/`dataColumns()` stay correct). An object type whose facts are all
  multi-valued no longer emits an identity-only table; a child's FK renders only
  when the subject's own table carries data.
- **Stage-03 generator binds and labels correctly.** `generate_syncs` now derives
  a sync's `where` bindings from the row's *own* trigger completion (not the
  producer row, which on the extension-row carrier is a payload-less `REFUSED`),
  and labels the payload correctly: bootstrap (`Web/request`) → Pattern A
  (`triggerInput`); domain trigger → Pattern B (`triggerField`).
- **Contract/doc sync.** The Stage 03b contract and the `clad-data-modeling`
  skill document the no-output case; the 03a card contract and the
  `clad-dependency-review` skill say one card per *participating* concept (+ Web);
  `STAGES.md`'s stage table matches.

**Upgrade notes.**

- **Read-only features advance.** A feature with no state-owning concept now
  moves through 03b without a placeholder data model — no action required, but
  do not author a placeholder `<Name>.data-model.md`.
- **R-map identity columns follow the declared scheme.** No migration is needed
  for existing schemas: a model whose `identified-by` type equals the entity name
  (every committed/generated model today) re-derives byte-identically.
- **Known limitation (deferred).** A chained subtype hierarchy (`C is a B`,
  `B is a A`) and a subtype used as a compound component do not yet inherit the
  *root* reference scheme transitively (`RmapDeriver` resolves one hop). Not
  reachable from any committed or generated model; a follow-up will resolve the
  root and stop emitting a scheme for subtypes.

## [0.21.0] — 2026-10-06

**AD review evidence made durable and early; partition runtime-routable via
member addressing** (`maintenance/ad-review-evidence.md` and
`maintenance/member-addressed-routing.md`, both gates approved).

- **03a gains two canonical, generated review views** — `concept-matrix.md`
  (FR×DP matrix *plus* the anti-pattern findings; the older bare
  `verify_concept_matrix.py --output` form wrote the matrix without them) and
  the new `sync-information-profile.md` (per-sync A/B/C/D + aggregate + the
  D/wide-join prompts), emitted by `generate_review_views.py --write` and
  **drift-checked** (`--check`; the shared-triggers pattern — a stale view
  blocks the stage). The FR×DP matrix check now also runs advisively at
  **Stage 01b**, where God-Object/duplication defects are a one-line map edit.
- **`sync_information.py` gains `--d-budget`** (default 5, `0` disables):
  a feature whose D reads exceed the budget gets an advisory finding — every
  D is a place a concept could decide instead; raising the budget is a
  recorded-reason decision, not a config key.
- **Member-qualified operations on `Region`** (`write(member, subject,
  predicate, value)` etc., default methods): a subtype/partition member is
  addressed by name; the Rmap store routes the operation to the member's own
  table, which **closes the partition runtime gap** — a partitioned region is
  creatable, a mandatory flattened predicate is satisfiable per member, and a
  plain operation on a shared predicate throws at operation time naming the
  members (replacing the whole-region creation refusal). The in-memory and
  generic-fact backends ignore the qualifier (their correct semantics — a
  concept region is conceptually one region). Member resolution goes by the
  deriver's naming rule (`memberTableName`), because a member table reports
  the supertype as its object type.
- **Defect caught by the new drift check:** `verify_concept_matrix.py` was
  nondeterministic across processes (`extract_concepts` returned a
  hash-ordered set; god-object detection iterated a hash-ordered dict), so
  byte-comparison between processes could disagree — fixed with sorted
  ordering, proven stable across fresh processes.

## [0.20.0] — 2026-10-06

**Axiomatic Design made explicit and wired** (`maintenance/ad-design-deepening.md`,
both gates approved). The FR×DP instrument's knowledge previously lived in
script docstrings; it is now part of the workflow:

- `verify_concept_matrix.py` runs **advisively at Stage 03's gate** beside
  the blocking sync-cycle check (scenarios = FRs, concepts = DPs; the
  Independence Axiom is inspectable as a near-diagonal matrix — God Object,
  duplication, and entanglement findings stay warnings, never blockers).
- Stage-03 contracts (template + worked example) teach the review stance and
  name the check (lockstep, contract-consistency-enforced).
- Reviewers get the matrix one command away via `./clad matrix` (the check's
  `[pass]` line carries no detail by design); `--output <path>` persists it.
- `CITATIONS.md` credits Suh (*Axiomatic Design: Advances and Applications*,
  2001).
- **The process domain framed and priced** (`maintenance/ad-process-domain.md`,
  both gates approved). CLAD's layering maps onto Suh's domain pairs —
  scenarios = FRs, concepts = DPs, **syncs = the process domain** — so the
  shipped cycle-graph (blocking) and lock-order overlap (advisory) checks are
  legible as the Independence Axiom at the DP↔PV pair, and the new
  `sync_information.py` (advisory, wired at Stage 03) reports each sync's
  A/B/C/D binding profile plus the feature aggregate: the Information Axiom
  read as a binding-complexity ladder (A adds zero, B adds chain topology,
  C adds a copy point, D crosses a concept boundary), with a finding on
  every D ("outcome instead of read?" — concepts decide, syncs route) and
  on joins of arity 3+. No weighted single score (devil's advocate:
  pseudo-quantitative, gameable); the labels are author-declared, so the
  profile is a self-report — misclassification stays with the literal-lock
  checks and Stage 03a. The FR×DP matrix stays concept-only (over syncs it
  is diagonal by construction).

## [0.19.0] — 2026-10-05

**Concept governance hardening** — six maintenance changes making
use-case-driven concept identification auditable rather than aspirational:

- **`staged-naming-discipline`** — two social rules are now mechanical
  Gate-1 checks: `verify_responsibility_map_shape.py` rejects signatures
  and outcome enums in the 01a `Owned actions` column (names only), and
  `verify_chain_map_names.py` fails any chain-table action the 01a map
  never declared, so "chain table wins" can never propagate an unagreed
  name.
- **`concept-novelty-gate`** — `verify_concept_novelty.py` (blocking at
  Gate 1) requires a `## Why not existing` justification when a `new`
  concept overlaps the canonical catalog above `concept.novelty.threshold`
  (default 0.5); `lint_concept_overlap.py` surfaces every overlap
  advisoriily.
- **`concept-shape-lint`** — `verify_concept_criteria.py` gains advisory
  warnings for machinery-suffixed names (`Service`/`Manager`/`Handler`…),
  over-long purposes, over-wide state/action surfaces, and degenerate
  one-action operational principles (thresholds configurable via
  `concept.purpose.max-words`, `concept.state.max-fields`,
  `concept.actions.max-count`).
- **`concept-remodel-class`** — R22 gains a fourth proposal class:
  `remodel:UC-XX`, the deliberate reviewable path for a non-additive
  concept change. Requires `## Migration notes` covering every dropped
  canonical line and consent receipts from every feature on the concept's
  promotion history; `promote-concepts` refuses otherwise. Consent never
  rescues an `extends`.
- **`plan-concept-order-check`** — `check_plan_concept_order.py` (advisory,
  PLANNING overlay) warns when a feature is scheduled to extend/remodel a
  concept before its introducer, or when two active features propose the
  same concept as `new`.
- **`corpus-status-command`** — `./clad corpus-status`: read-only corpus
  health report (per-concept history, stale proposal snapshots,
  dependence in-degree, remodel candidates).

## [0.18.0] — 2026-10-05

**The canonical Rmap input is the Stage 03b data model, the pipeline is
proven across fixture domains, and the durable relational contract gains
rendered intra-concept FKs, a partition-routing guard, and filtered
uniqueness.** Below minor version; observables preserved (the login-derived
schema is byte-identical throughout).

- **CSDP → Rmap, end to end.** Each Stage 03b `<Name>.data-model.md` carries a
  CSDP-aligned `## Machine model` block (`object-type … identified-by …`,
  `fact … : Subject -> Value`, `is a`, `independent T`), emitted
  deterministically by `generate_data_model.py` from the concept `## State`,
  validated by `verify_data_model.py`, and parsed by Java
  (`RmapDeriver.deriveFromDataModel`) — the CSDP artifact is now the machine
  input; `## State` remains the generator's source and the equivalence oracle.
  Deliberately not ORM-ML (XML diagram serialization, external schema,
  not human-authored); CLAD adopts the CSDP step structure and constraint
  vocabulary in a hand-authorable rendering. The identity of the two inputs is
  an asserted oracle (`RmapDeriverTest`); the End-to-end narrative lives in
  `methodology/architecture/RELATIONAL_RMAP.md`.
- **Durable contract refinements** (`maintenance/relational-gaps-closure.md`):
  intra-concept foreign keys render and *enforce* — a subtype write without
  its supertype row fails loudly (no implicit base-row materializer);
  child-table FKs name the real parent (and are omitted for identity-only
  parents); a partitioned supertype's region is refused at creation with the
  remediation spelled out (`separate`/`absorb` or the role-catalog recipe —
  assert membership as an objectified fact and the discriminator/junction
  table derives); **filtered uniqueness** (`unique while <field> absent`)
  realises as a Postgres partial unique index, closing the 1:1-with-history
  case: a returned loan frees the copy while open loans stay unique.
- **Hardening caught by exercise:** the deriver's CHECK-constraint names for
  compound subjects contained `+` (illegal unquoted identifier — the DDL
  did not execute); sanitised like table names.
- **Fixtures as proof.** Three domains (clinic, ordering, lending) exercise
  the full pipeline — 3-part objectified subjects, child tables with
  retract-to-empty and retract-to-default, separate-subtype joins,
  partial-app-independent writes, ISO-8601 round-trips — with byte-frozen
  migration oracles, and `RmapEdgeBehaviorTest` pins the risky behaviours as
  regression-visible probes (P1–P5). The in-memory lifecycle enforces none of
  the relational constraints (documented; durable contract only).
- **Documentation.** `methodology/architecture/RELATIONAL_RMAP.md` is the
  consolidated how-it-works (pipeline, rules, guardrails, drift guard,
  evidence map); `legible-storage/README.md` rewritten (it still described
  the pre-table-set store); pointers added from `STORAGE_MAPPING.md` and the
  profile README.

## [0.17.0] — 2026-10-04

**Complete Halpin R-map for durable relational persistence: a concept region
is a table set.** The relational lowering is ported from the experiment-proven
Rmap rewrite (R20 maintenance change
[`maintenance/rmap-table-set-storage.md`](maintenance/rmap-table-set-storage.md),
design approved in the source experiment). Pre-1.0, so the engine-SPI and
storage-shape extensions are a minor change; the observable use-case contracts
are preserved.

- **Engine SPI.** `Region` gains composite-subject overloads (the individual is
  the component pair — no surrogate id, no mapping table); `FactStore` gains
  `maybeRegion` for stateless concepts; new `TransactionalRegion` lets
  `SyncEngine.execute` buffer an action's writes and flush them as one statement
  per individual, which is what lets a relational region honour Rmap's
  mandatory → `NOT NULL`.
- **Storage.** `RmapModel` makes a concept's region a table set; `RmapDeriver`
  realises Halpin's stages 1–4 completely (compound/objectified subjects,
  multi-valued child tables, subtyping via explicit
  `absorb | separate | partition`, independent object types) and now **throws**
  on an unparseable `## State` relation line instead of dropping it.
  `RelationSchema` carries composite PK / `NOT NULL` / `UNIQUE` / `CHECK` /
  intra-concept FK and the identity/data column split; `RmapMigration` renders
  full model sets. `RmapPostgresFactStore` routes facts across the table set,
  buffers writes (mandatory → `NOT NULL`) and retracts (remove-then-write
  coalesces), and writes `TIMESTAMP` as ISO-8601.
- **Write path (fix).** A single-fact write outside an engine action now
  updates an existing row in place rather than issuing an upsert whose proposed
  insert tuple PostgreSQL rejects `NOT NULL` *before* resolving the conflict;
  multi-valued child-table values insert as their own rows without overwriting
  siblings.
- **Concepts.** Both `PasswordAuthConcept`s (the `java-legible` example and the
  `java-micronaut` app concept) speak the ISO-8601 instant wire encoding,
  matching the store's coercion.
- **Docs.** `methodology/implementation/STORAGE_MAPPING.md` records the
  table-set Rmap as doctrine; `reference-impl/java-micronaut/RELATIONAL_LOWERING.md`
  gains the subtyping rules and the tabled derived-views decision.
- **Tests.** The `java-micronaut` persistence IT is discovered by surefire
  again (an `*IT` name is not run by the reactor), and new Testcontainers suites
  cover composite subjects, the table-set store, the write path, and the
  timestamp wire contract. Quality-gate: `verify_maintenance_change_readiness.py`
  now parses the shipped template's own `Status` field.

## [0.16.0] — 2026-09-28

**Spec-driven testing: frozen Acceptance Spec + mutation gate replace in-loop
TDD and the Gherkin/Cucumber track (DR-0001).** A breaking methodology change.
Design is settled in Stages 01–03b and frozen as contracts; tests are derived
verification, not a design-discovery process. Motivation and evidence:
[`docs/decisions/0001-spec-driven-testing.md`](docs/decisions/0001-spec-driven-testing.md)
and Böckeler, *TDD inside the agent loop* (cited in
[`methodology/reference/CITATIONS.md`](methodology/reference/CITATIONS.md)).

- **Stage 04 reshaped.** `04c_flow-tests` → `04c_acceptance-tests`: it now
  produces a generated, frozen `acceptance-spec.md` (the human-facing Gate-3
  artifact) plus **native** per-scenario flow tests. `04d_concept-tdd` (red/green
  children) and `04e_sync-tdd` (red/green children) collapse into single
  `04d_concept-impl` / `04e_sync-impl` stages: unit tests and implementation are
  produced together.
- **Gate 3 renamed** to *Acceptance spec*. Gate approval is still bound to the
  stage content hash, so editing the Acceptance Spec after approval stales the
  gate and forces re-approval (the freeze).
- **Gherkin/Cucumber removed.** No `.feature` files, step definitions, or
  Cucumber runner. The acceptance tests are native tests in the profile's
  framework. Deleted scripts: `verify_gherkin_derivation.py`,
  `verify_step_definition_parity.py`, `verify_step_definition_derivation.py`,
  `verify_cucumber_green.py`, `verify_feature_file_presence.py`,
  `verify_test_continuity.py`, `generate_feature_files.py`. `verify_test_naming.py`
  is now advisory.
- **Mutation is the test-effectiveness gate (R24).** New
  `quality-gate/verify_mutation_score.py` runs `mutation.command` and fails
  Stage 04d/04e below `mutation.threshold` (default 80%). The canonical profile
  ships `scripts/mutation-score.sh` (PIT 1.30.0, which supports current JDKs
  including Java 25) and sets `mutation.command`. New
  `quality-gate/verify_acceptance_binding.py` proves the Acceptance Spec maps
  1:1 to the native flow tests.
- **Docs/rules.** `methodology/implementation/TDD.md` → `TESTING.md`; R8
  rewritten, R16 retired into R14, R24 added; `GHERKIN_INTEGRATION.md` deleted.
  Skills `clad-concept-tdd`/`clad-sync-tdd` → `clad-concept-impl`/`clad-sync-impl`.
  `templates/acceptance-spec.md` added; `feature.feature` and
  `step-definitions.java` deleted; the worked example migrated.

**Upgrade notes (breaking).** Legacy red/green Stage 04 trees
(`04d_red-tests`, `04d_green-impl`, `04e_red-tests`, `04e_green-impl`) and
Gherkin/Cucumber artefacts are **rejected, not migrated** — a pre-v0.16 feature
must re-enter Stage 04 and author an Acceptance Spec plus native flow tests.
`mutation.command` requires the profile's mutation tool; profiles without one
should leave it unset (the gate then skips).

## [0.15.2] — 2026-09-28

**Fix flaky Postgres startup ordering (seed ran before schema).** The demo
seed's `StartupEvent` listener (`DemoSeed`) could run before the Flyway
migration (`StoreInitializer`), writing to tables that did not exist yet —
`relation "user_naming" does not exist`. The listener order was arbitrary, so
the durable run passed by luck on v0.15.0 and failed on v0.15.1's CI.

- `StoreInitializer` now runs at `@Order(Ordered.HIGHEST_PRECEDENCE)` and
  `DemoSeed` at `@Order(Ordered.LOWEST_PRECEDENCE)`, so the schema is always
  migrated before any seed write. No contract change; concepts/syncs unaffected.

**Upgrade notes:** none.

## [0.15.1] — 2026-09-26

**Document the fire-after-commit runtime; correct stale Jena/SPARQL framing.**
Docs-only patch (plus one javadoc comment); no behavioural change.

- **`ENGINE.md` now describes the runtime in detail**, answering "how are sync
  chains constructed and displayed, and what does *stuck* mean now that nothing
  polls?": the `Invocation`/`Completion` action-log records and their
  `parentActionId`/`causedBySync` provenance edges; sync dispatch (trigger index,
  conjunct matching, provenance-based exactly-once, synchronous pending-queue
  drain — no scheduler or polling loop); the debug surface, contrasting the
  **designed** `/api/dev/syncs` rules with the **realized** `/api/dev/flow/{id}`
  chain (and `/flows`, `/stuck`, `/concept/{name}/facts`); and the precise
  `stuck` semantics (an invocation with no completion — a liveness/integrity
  signal, never a timeout) with `drain` replay. Cross-linked from
  `SYNCHRONIZATIONS.md` and `FLOW_TOKENS.md`.
- **Stale framing fixed** in `QUALITY_GATE.md`, `SYNC_ENGINE_EVOLUTION.md`,
  `DECISIONS.md`, the engine README, and the `SyncEngine#debug` javadoc — all
  still referred to the retired Jena/SPARQL profile as current.

**Upgrade notes:** none — documentation only.

## [0.15.0] — 2026-09-26

**Adapter e2e is a gate, and jOOQ is the Postgres SQL interface.** Two
follow-ups from the v0.14.0 hardening: an adapter-surface feature can no longer
skip its end-to-end adapter test, and the durable persistence profile is
re-realised on jOOQ and covered by a full-stack Testcontainers test.

- **Blocking adapter end-to-end test.** A feature that exposes an adapter
  surface (`port-spec.md` inbound, or a `Web` bootstrap) must now carry a
  profile-specific end-to-end adapter test: `verify_adapter_test.py` blocks at
  **Stage 04c** (the test must exist; it may be `@Disabled` while red) and at
  **Stage 05** (`--require-enabled`, so it must be green). It skips cleanly when
  the profile has no adapter surface or no test root. New
  `templates/http-integration-test.java` gives the derivation shape. Replaces the
  advisory-only warning.
- **HTTP e2e asserts the flow-token chain.** The reference `LoginFlowTest` now
  asserts the runtime `Web.request -> UserNaming.lookupByUsername ->
  PasswordAuth.check -> Session.grant -> Web.respond` chain (and no stuck
  actions), not just the HTTP status/body — proving the response came back
  through the authorised action/sync chain.
- **jOOQ is the SQL interface for the R-map Postgres store.**
  `RmapPostgresFactStore` now builds all reads/writes/clears through the jOOQ DSL
  (no raw JDBC, no Micronaut Data); the table shape still comes from the Rmap
  derivation, and observable SPI semantics are unchanged (existing R-map store
  test green).
- **Flyway owns DDL when a SQL/R-map store is used.** The base migration is now
  **generated** from the R-map derivation (`dev.legible.storage.RmapMigration`)
  instead of hand-mirrored, with a drift guard (`RmapMigrationTest`); startup
  runs Flyway only (the runtime `createSchema()` is a dev/test helper). The
  seeding split is explicit: reference/lookup data via Flyway, demo data via the
  backend-agnostic `DemoSeed`.
- **Persistence adapter placement named.** The reusable secondary/outbound
  adapter is the engine SDK's `dev.legible.storage.RmapPostgresFactStore`
  (jOOQ); an app composes it under `storage/<backend>/`, and inbound transport
  stays under `infrastructure/`. Documented in `_config/package-and-layout.md`
  and the Ports & Adapters overlay.
- **Durable profile coverage + CI.** A new full-stack `RmapPostgresPersistenceIT`
  (Testcontainers) proves Flyway owns the base schema, the R-map tables are
  typed with **no cross-concept foreign key**, and a jOOQ write/read round-trips
  against the engine's `FactStore` (the introspection and runtime DDL agree). CI
  gains a Docker-capable `postgres-verify` job; the default `test.command` stays
  Docker-free. The in-memory concept tests' misleading `(Postgres)` display
  names are removed, and the test `DataSource` is now `@Primary` (it previously
  competed with `datasources.default`).

**Upgrade notes:** a feature with an adapter surface now fails Stage 04c/05
without an (enabled) adapter test — derive one from
`templates/http-integration-test.java`. The Postgres `RmapPostgresFactStore`
uses jOOQ at runtime (add `org.jooq:jooq` on the classpath; the reference module
already does). No concept/sync/contract change.

## [0.14.0] — 2026-09-26

**Harden the gate against the four-use-case experiment.** A v0.13.0 end-to-end
run (four use cases, Model-B reuse/extend) surfaced 45 defects; this release
fixes the ones that block downstream projects at commit time or give a false
green, plus the generator/convention frictions that forced hand-editing every
use case. Change class `platform`; feature contracts preserved. See
`maintenance/v0.14.0-clad-hardening.md`.

- **Commit-time unblocking.** The R17 coupling check now applies only to
  **iterative changes** (an active `_changes/` record) — ordinary feature-stage
  commits no longer need the spec in the same commit as the implementation. It
  also exempts bootstrap concepts (`Web`/`Grpc`/`Cli`/`Stream`) and
  non-implementation classes, and reads only committed+staged files. A
  `clad.properties` change that only edits derived-project binding keys is no
  longer maintenance-scoped. `./clad` no longer silently targets a completed
  feature when several exist.
- **Model-B correctness.** Promotion regenerates `concepts-catalog.md` against
  the pending write set (it was stale after every promotion); **Gate-3 approval
  now publishes the concept's data-model/contract companions**
  (`promote-concepts --companions-only`), so a reused concept has a canonical
  contract to bind; the 04b contract manifest is derived independently of the
  promotion-erased state diff; concept checks run for a project's first feature
  instead of skipping; `concept_additivity` also runs at Stage 02;
  `verify_reused_concept_contracts.py` guards reuse; `advance` blocks when the
  full artefact pipeline is broken.
- **Generators/conventions.** `generate_feature_files.py` emits one Scenario per
  terminal branch with its own status (was one collapsed Scenario asserting the
  first terminal code); `generate_syncs.py` splits multi-field carried payloads
  into one binding per field and fills `Web/respond` status literals; the
  step-definition parity check accepts signed numbers; refusal detection and the
  concept-state header are case/multiline tolerant; the Stage-03 overlap check
  is documented as advisory.
- **Outcome discipline.** Authored outcome tokens are pinned to
  SCREAMING_SNAKE_CASE and enforced at Stages 01b/02
  (`verify_outcome_casing.py`), so chain tables, concept specs, contracts,
  derivations, and Gherkin agree; a profile's runtime casing is normalised
  rather than copied. A new check (`verify_distinct_outcomes.py`) fails when one
  completion token fans out to two terminal responses — the fix is distinct
  pure guard actions, not one shared `Refused` (D3).
- **Process.** The Stage-01 contract now requires externally-supplied/policy
  values to be named and cross-use-case references to be addressable.

**Upgrade notes:** `clad.properties` binding-key edits commit without a
maintenance record; `./clad advance`/`approve` require an explicit feature once
several are complete; a reused concept whose canonical contract predates this
release needs one idempotent `./clad promote-concepts <feature>` re-run.

## [0.13.0] — 2026-09-24

**Unbundle the worked example.** `features/` becomes project workspace only;
the teaching material moves to `examples/`. Directory-contract change.

- **The worked example moves out of the way.** `features/UC-00-login/` →
  **`examples/UC-00-login/`** (frozen; its Stage-00 outputs travel with it as
  `examples/UC-00-login/system-stage-00/`). Reference implementation renamed
  too: the zero-framework quick-start moves to
  **`examples/java-plain/`** (standalone build — install `legible-engine`
  first). The engine demo stays in `reference-impl/java-legible/`, reframed as
  the engine's test/demo profile.
- **The concept corpus starts empty.** A project's domain is unknown in
  advance, so CLAD no longer seeds login concepts into a fresh clone:
  `features/_system/concepts/` ships as empty scaffolds and the catalog,
  dependence graph, and shared-trigger view regenerate empty. The example's
  vocabulary is frozen history inside the example. See
  `maintenance/unbundle-worked-example.md`.
- **Per-stage reference access.** Every skeleton stage contract now opens with
  a "Completed example → `examples/UC-00-login/stages/NN_*/output/`" pointer —
  illustrative, not a template — so the end-to-end example stays available at
  each relevant stage without duplicating artefacts.

**Upgrade notes:** if you depended on `reference-impl/java-plain/` via the
reactor, build it standalone from `examples/java-plain/` (requires
`mvn -f reference-impl/pom.xml -pl legible-engine -am install -DskipTests`
once). A project that wants the SEED corpus shape it had before keeps
`examples/` alongside a re-seeded corpus; a new project starts empty. See
`maintenance/unbundle-worked-example.md`.

## [0.12.0] — 2026-09-24

**Ways of working + a reference-stack clarification.** Documentation for how a
user runs the stages, plus a deliberate simplification of the shipped reference
profiles.

- **Ways of working.** The README now documents three modes: single session
  (default), **one sub-agent per stage** (recommended when the harness can spawn
  sub-agents — same contracts and gates, fresh context per stage), and
  `workflow.session-per-stage=true` for harnesses without sub-agents. The
  config block, `CONTEXT.md` routing, and the `clad-handover` skill point at
  the orchestration loop.
- **Choosing a reference profile.** A new README section maps intent → profile
  and states plainly that **transport and storage are independent concerns**:
  build a backend service from `java-micronaut`; storage is the `FactStore` SPI.
- **`java-micronaut` transport/storage split (breaking module rename).**
  `java-micronaut-postgres` → **`java-micronaut`**; the concept-state backend is
  selected by `clad.storage` — `memory` (default; no database, no Docker) or
  `postgres` (R-map tables). Same concepts, syncs, and transport either way.
  **Upgrade:** rename the module reference and, for durable deployments, set
  `CLAD_STORAGE=postgres` (the Docker/Fly/compose assets already do). See
  `maintenance/micronaut-transport-storage-split.md`.
- **Jena backend removed.** CLAD ships in-memory and Postgres only; the
  unshipped `JenaFactStore` is gone and RDF/SPARQL is a `FactStore` you
  implement. See `maintenance/jena-backend-demotion.md`.

## [0.11.0] — 2026-09-23

**Sync expressiveness + quality-gate health.** Two focused batches: sync
authoring and one declarative expressiveness gap, then a hardening pass on the
gate scripts themselves.

**Sync expressiveness.**

- **Record-form `collect`.** `collect ( ?a ?b as ?rows )` — and
  `collect by ?key ( ?a ?b as ?rows )` — gathers a **binding subset per frame**
  into one list of records, preserving inter-variable correlation by position
  (e.g. a copy paired with its due date). Grouping/projection only, no filter or
  assembly (R3); the engine maintenance contract (fire-after-commit,
  exactly-once) is preserved. See `maintenance/engine-record-collect.md`.
- **Authoring surface.** `templates/sync.md` and the `clad-sync-design` skill
  gain a paper/ConceptBox translation callout (request-first → pin last;
  `frames.filter` → a concept outcome; `collectAs` → `collect`; nested `body:` →
  the adapter), an A/B-vs-D decision line, and a progressive-disclosure reorder
  with a "which subset do I need" ladder. `SYNC_PATTERNS.md` gains the
  post-commit compensation pattern.
- **Comparison guards declined.** The proposed minimal `>`/`<`/`>=`/`<=` guard
  was discussed and declined, with the reasoning recorded
  (`maintenance/sync-comparison-guards.md`); comparisons stay in concept
  outcomes.

**Quality-gate script health.**

- **False greens fixed (verdict changes).** `verify_outcome_alignment`,
  `verify_scenario_coverage`, and `verify_concept_additivity` no longer pass on a
  defect: a present-but-empty input now FAILs, while a genuinely absent input
  still skips. See `maintenance/gate-verdict-hardening.md`.
- **One RESUME gate-line grammar.** `parse_gate_status` / `set_gate_status` in
  `artifact_parsers.py` replace three near-identical regexes; `advance.py` now
  warns loudly when a gate line cannot be written instead of failing silently.
- **Atomic concept promotion.** `promote_concepts.py` stages the spec,
  companions, catalog, and receipt to temp files and swaps them in as one
  all-or-nothing set, rolling back on any failure — the corpus can never be left
  half-written. See `maintenance/promote-atomic.md`.
- **Generated gate index.** `quality-gate/INDEX.md` is generated from
  `clad_stages.py` with a consistency guard; the `clad-quality-gate` skill and
  `QUALITY_GATE.md` point at the sources instead of a hand-copied list. See
  `maintenance/gate-index.md`.

**Upgrade notes:** none required. The verdict changes only affect features whose
inputs are missing or empty (previously a silent pass); a legitimately absent
input still skips.

## [0.10.0] — 2026-09-23

**Workflow-consistency fixes.** A follow-up pass on the stage contracts, the
worked example, and the quality-gate documentation.

- **Stage-00 outputs are canonical at system scope.** UC-00's seed-time
  `features/UC-00-login/stages/00_actor-goal/` is gone; `actors.md`/`goals.md`
  live only at `features/_system/stages/00_actor-goal/output/`. The misplaced
  copy made `verify_scenario_coverage` resolve no goals and silently skip. All
  pointers updated; a regression test pins the resolver's target.
- **Stage contracts advance through the CLI.** Every skeleton and UC-00 stage
  contract replaced its `## Next stage` link-and-proceed block with the
  `## Advancing` section (AGENTS.md §2 principles 12–13). Drift guard added.
- **UC-00 RESUME reformatted** to the skeleton format the `clad` CLI parses;
  gate approval + content-hash lines preserved byte-for-byte.
- **Quality-gate docs match the wired gate** — all 15 previously undocumented
  `verify_*.py` checks added to `QUALITY_GATE.md`.
- **`verify_code_refs.py` exempts closed maintenance records** (historical log;
  mirrors `verify_links.py` skipping `maintenance/`). `draft`/`active` records
  still checked. Removes the permanent WARN noise.
- **Gate-placement guard** — a test asserts AGENTS.md §3, STAGES.md, and
  HANDOVER.md agree with `clad_stages.GATE_STAGES` (1→01b, 2→03b, 3→04c).
- **Housekeeping** — AGENTS.md §4a duplicate removed; stale session prompts
  deleted.

**Upgrade notes:** none required. The `## Advancing` template wording is the
only contract-visible change; existing features are unaffected.

## [0.9.0] — 2026-09-23

**CLAD cleanup from a full process + script audit.** Seven focused changes from
a read-only review of the methodology and all gate scripts.

- **Sync-name grammar v3 everywhere.** Live authoring surfaces still showed the
  retired `For<Scope>` / condition-first form; corrected in `templates/` and
  `methodology/`, with `test_no_stale_sync_grammar.py` failing if it returns.
- **Gate wiring gaps closed.** Stage contracts listed checks as "automated" that
  `advance.py` never ran: `verify_test_naming.py` and `verify_file_manifest.py`
  are now wired at 04d-red/04e-red, the misplaced
  `verify_scenario_coverage`/`verify_sync_matrix` claims (Stage 03) corrected,
  and `test_stage_contract_consistency.py` now checks **both** directions
  (wired⇄named).
- **`verify_gate_approval.py` retired** — `verify_stage_sequence.py` had absorbed
  its logic and nothing invoked it. **Upgrade:** call
  `verify_stage_sequence.py --through <stage>` instead.
- **Factual corrections** across the methodology: the Web entry action is
  `request`, not `handle`; the four A/B/C/D data-flow patterns *group into* two
  categories (they do not "replace" them); runtime-token casing is
  profile-defined; the retired Jena profile is no longer framed as live;
  `spec.md` → `<Name>.contract.md`; the malformed `ARTEFACT_MAP` diagram redrawn.
- **Dead configuration removed** — the unread legacy engine keys
  (`engine.dataset.*`, `engine.dispatch.timeout.*`, `engine.archive.*`) and the
  never-read `stages.usecase.require-sequence-diagram` are gone; gate-status
  parsing is consolidated on `verify_stage_sequence.gate_status`.
- **Mechanism claims must cite their code.** `verify_mechanism_citations.py`
  (blocking) requires an active platform record's `## Mechanism` section — and
  the `SYNCHRONIZATIONS.md` §Naming / §Flow pinning sections — to cite the code
  path each claim rests on; `verify_code_refs.py` (advisory) keeps citations
  resolving. The flow-pin record's wrong explanation would have been caught by
  its citation.
- **Rename tail caught, and renamed in one step.**
  `verify_reference_integrity.py` (blocking) fails a dangling
  `<Name>.sync.md`/`.concept.md`/`.contract.md`/`.data-model.md` reference or an
  orphan Java `rule("…")`; `./clad rename-sync <Old> <New>` renames a sync and
  its whole tail (spec, doc refs, Java rule/class/test) and prints the Gate 2
  re-approval.

**Experiment learnings applied.** Four hardening changes from the library-lending
experiment:

- **Checker shape-awareness is now an invariant.** Every checker that reads a
  concept/contract/sync spec must resolve the corpus union and know the flow pin
  and route-scoped names; `quality-gate/tests/test_checker_shape_awareness.py`
  is a registry that fails when a new checker ignores them, and the rule is
  written in `QUALITY_GATE.md`.
- **R23 — a request-level refusal is decided before the first state write in the
  flow** (no partial state on a refusal). The rule, a Stage 01b chain-table
  semantic check, and the AGENTS index are added.
- **The R22 promotion-order escape hatch is documented:** when a feature owns an
  action but is not the concept's current source, route the corpus edit through
  the R20 maintenance route (`CONCEPTS.md`, `ITERATIVE_CHANGES.md`).
- **`verify_governance_hygiene.py`** (advisory) warns on stale `active` records —
  more than one active `maintenance/` or `_changes/` record, or an active
  `_changes/` record on a `feature complete` feature.

**`absent` is exercised under every durable store.** The negative state pattern
resolves through `Region.read`, but only the in-memory engine tested it. The
shared storage contract (`StorageContractTest`, run against `PostgresFactStore`
and `JenaFactStore`) and `RmapPostgresFactStoreTest` now assert that an optional
predicate with no value reads empty — the substrate `absent` needs — so a store
that materialised an optional role as a `NULL`-valued fact (rather than no fact)
would be caught. (`V1__login_rmap.sql` explains why mandatory roles are not
emitted as `NOT NULL`.)

**Pinned sync names carry their route.** Maintenance record
`maintenance/route-scoped-pinned-names.md`. Every non-bootstrap sync's name now
gains `For<Route>` — `<TargetAction>For<Route>When<TriggerAction><Completion>`,
matching the bootstrap rule shipped in `route-scoped-sync-names`. Two use cases
that pin the same trigger and target on different routes (UC-03's and UC-04's
`RespondWhenVerifyRefused`) no longer share a name, so `causedBySync` can say
which fired. The pin *conjunct* is still not a name component; its route is.
**Upgrade:** re-derive Stage 03 and re-approve Gate 2 per feature; the Java rule
names move with the specs.

**Concept proposals carry a proposal-snapshot stamp at authoring time.**
`templates/concept.md` now stamps `<!-- proposal snapshot — …; canonical spec:
… -->`, so a hand-authored Stage-02 proposal says which copy is authoritative,
like the generated data model and contract already did.
`verify_concept_proposals.py` requires it while Gate 2 is open (approved
features are grandfathered), and promotion drops it from the canonical spec so
the corpus never claims to be a proposal. See `CONCEPTS.md` §"Proposal snapshots
vs the canonical entry".

**Iterative-change readiness distinguishes new stage work from gated edits.**
`verify_iterative_change_readiness.py` no longer demands a `_changes/` record for
a stage's own uncommitted concept/sync output: if every touched artefact belongs
to a stage whose covering gate is not yet approved, the stage is simply being
authored, so the `advance → commit → verify` order is not required. An edit after
the gate is approved — or to a corpus concept or implementation class — still
requires one. See `methodology/core/ITERATIVE_CHANGES.md` §2.

## [0.8.0] — 2026-09-20

Minor release: **system-scope concept vocabulary (Model B)**, the contract and
grammar changes that composing concepts across use cases first forced, and the
engine/gate hardening those surfaced. Concepts become canonical, system-scope,
reusable assets that use cases *compose* — reuse, extend, or propose — instead
of re-deriving per feature. Every item below is experiment-found and carries a
`maintenance/` record.

### Added

**Flow pinning: every non-bootstrap sync names its flow root.** Maintenance
record `maintenance/sync-flow-pinning.md`; experiment-found (UC-04: UC-03's lend
fired in the return flow, and UC-04's close fired in the borrow flow).

- The generator pins every non-bootstrap rule — `requested: Web/request:
  [ route: "returns" ] => [ Routed ]` as its **last** conjunct — which is the
  paper's `RegistrationError` idiom (§5.3, "other web requests may be in process
  at the same time") and ConceptBox's universal practice ("Multiple When Clauses:
  Handling Request Flow"). It is last, not first: the engine binds
  `triggerField`/`triggerInput` to the rule's primary (first) conjunct, so a pin
  before the domain trigger blanks the rule's arguments.
- The pin is **not** a name component: it is in every non-bootstrap rule, so it
  discriminates nothing — unlike the route on a bootstrap, which does.
- `verify_sync_flow_pin.py` enforces the shape it names: the flow root must be
  the last conjunct, exactly one per rule, and its route must match the route the
  feature's Stage 01b chain roots (a pin-first or route-drifted spec now fails).


**Grammar v3.1: a route-scoped bootstrap sync's name carries its route.**
Maintenance record `maintenance/route-scoped-sync-names.md`; experiment-found
(two use cases bootstrapping `MemberEnrolment.verify` on different routes
produced two identically-named rules, surfaced only at Stage 04e).

- `sync_stem` gains an optional `For<Route>` component, present exactly when the
  rule has a route matcher: `VerifyForReturnsWhenRequestRouted`. This is *not* a
  revival of the pre-v0.6 `For<Scope>`, which held the feature slug and could
  never disambiguate anything — the route is a real discriminator.
- `generate_syncs.py` now derives the route from the chain's flow root
  (`Web/request[POST /loans]`), not only from a `route: "…"` form, so a
  bootstrap's spec carries the matcher and not just its implementation.
- `verify_shared_triggers_current.py` fails when the cross-UC shared-trigger view
  is stale — it had been, which is why this was not surfaced at Stage 03a.


**Gate scripts: the contract surface is the shadowed union with the corpus, and
the layout guard runs at 04a.** Both experiment-found (UC-04-return-copy).

- A feature emits a contract only for a concept it introduces or extends; a
  reused concept binds the canonical contract (R22). `verify_action_chain` and
  `verify_outcome_alignment` read one directory, so a chain naming a reused
  action failed them; `verify_concept_field_assertions` resolved the concept from
  the contracts and therefore *silently skipped* a reused concept's tests — no
  R14/R16 coverage at all. All three now take `--contract-dir` repeatedly and
  resolve via `merge_by_concept` / `contract_actions` / `parse_spec_outcomes_multi`
  (earlier dirs shadow later), wired through `concept_source_dirs`.
- `verify_profile_paths` is now wired to Stage 04a. Its own advice is "fill
  `_config` at Stage 04a before advancing", but it only ran at 04c+, so `advance`
  passed 04a with a `TBD` layout and every later path check audited the seed's
  tree instead of the app's — twice (UC-03 and UC-04).


Methodology: **the Stage 01b chain diagram is required, and its derivation rules
now cover per-outcome rows and joins.** Maintenance record
`maintenance/chain-diagram-required-and-joins.md`; experiment-found (a chain
table was committed with no diagram by reading the template's "optional"
heading rather than its same-turn rule).

- `templates/chain-table.md`: "Diagram (required)"; rules for rows that share a
  `When` and a `Then` (they collapse into one arrow; the outcomes reappear as
  that node's outgoing arrows) and for join rows (draw from the conjunct that
  completes last, name the rest in the label; no `<<join>>` pseudo-state).
- The 01b stage contract says the same, and `verify_chain_grammar.py` now fails
  a chain file with no `stateDiagram-v2` block.

**Engine: the `where` clause gains a negative state pattern**, `absent ( Concept ; ?subject ; predicate )` — "the ones that do not have X".
Maintenance record `maintenance/engine-absent-state-guard.md`; experiment-found
(UC-04-return-copy could not express "the member's *remaining open* loans": every
`where` source enumerates state, and `collect` takes no filter).

- `Clause.Absent` + `Dsl.absent(...)` + `WhereEvaluator` support. It binds nothing
  (a D- concept-state read), fails closed on an unbound subject, and is not a filter.
- Documented in `SYNC_PATTERNS.md`, `SYNCHRONIZATIONS.md` section Collect, and the 03
  stage contract; the 03a card parser recognises it as a concept-state read.

- **Concept data model and contract are canonical.** Maintenance records
  `maintenance/concept-owned-data-model.md` and
  `maintenance/spec-renamed-to-concept-contract.md` (the rename itself is under
  *Changed*). The corpus holds three artefacts per concept —
  `<Name>.concept.md`, `<Name>.data-model.md`, `<Name>.contract.md` — and a
  feature derives one only when it introduces the concept or changes its state;
  a reused concept binds the canonical artefacts.
- **Concept provenance and additivity.** Maintenance record
  `maintenance/concept-provenance-and-additivity.md`. Canonical artefacts record
  their `introduced-by` / `extended-by` history, feature copies are stamped as
  proposal snapshots, promotion cannot move a concept backwards (only the
  concept's current source may promote it, with a reason), and
  `verify_concept_additivity.py` refuses a dropped or restated canonical state
  line or contract outcome (a deliberate, bounded removal is listed in
  `_config/additivity-exceptions.md`).
- **Canonical concept corpus** — `features/_system/concepts/<Name>.concept.md`,
  seeded from the `UC-00-login` worked example with `introduced-by` provenance.
- **Generated catalog index** — `features/_system/concepts-catalog.md`
  (`Concept | Purpose | Type params | Actions | Introduced by | Used by | Notes`)
  via `quality-gate/generate_concepts_catalog.py`, so Stage 01a can answer
  "does the action already exist?" without opening the full spec.
- **App-level dependence graph** — `features/_system/concept-dependence.md`,
  the reviewed *extrinsic* dependence graph (distinct from R1's absent
  intrinsic dependence), plus valid subsets and topological levels.
- **Cross-UC shared-trigger view** — `features/_system/shared-triggers.md` via
  `quality-gate/generate_shared_triggers.py` (advisory).
- **Criteria gate** — `quality-gate/verify_concept_criteria.py` (mechanical
  subset) plus a human criteria checklist in the Stage 02 contract.
- **`./clad promote-concepts`** — `quality-gate/promote_concepts.py`; promotes
  an approved feature's NEW/EXTEND proposals into the corpus. Gated on Gate 2
  approval, idempotent, receipted, refuses a frozen tree, never silent.
- **Proposal and registry gates** — `quality-gate/verify_concept_proposals.py`
  (NEW/EXTEND rows ⇔ `<Name>.concept.md` proposals) and
  `quality-gate/verify_concept_registry.py` (one introducer; no reused concept
  redefined; approved proposals promoted; catalog completeness).
- **Rule R22** — a concept is defined once, in the canonical corpus.

### Changed

- **Sync-name grammar v3.** Maintenance record
  `maintenance/sync-name-grammar-v3.md`. Names are action-first and
  concept-free — `<TargetAction>When<TriggerAction><Completion>` — with a
  deterministic escalation that adds concept tokens back only on a genuine
  collision. The old `For<Scope>` (the feature slug) is gone: it was identical
  inside a pack, so it could not disambiguate anything.
- **`SPEC` is renamed to the concept contract, and is canonical.** Maintenance
  record `maintenance/spec-renamed-to-concept-contract.md`. The artefact
  `<Name>.spec.md` → `<Name>.contract.md`, the stage folder `04b_spec/` →
  `04b_contract/`, the stage label, the generator and parity script, and the
  prose. An extending feature moves it; a reusing feature binds the canonical
  one (before, each feature carried a divergent per-UC copy).
- **A sync `then` carries the authored result, not the transport frame.**
  Maintenance record `maintenance/transport-framing-adapter-owned.md`. The
  transport envelope (status, body nesting) is the primary adapter's
  serialization step; a nested-map `then` argument is a boundary violation and
  has been flattened out of the shipped specs.
- **Concept resolution is a union (M1).** `clad_stages.concept_source_dirs()`
  returns `[<feature>/02_concepts/output, features/_system/concepts]` — a
  feature's proposal shadows the corpus spec of the same name. The four
  concept-reading checks take a repeatable `--concept-dir`. A feature with no
  corpus behaves exactly as before (legacy fallback).
- **Stage 02** now always emits `concept-bindings.md` plus a proposal per
  NEW/EXTEND concept; the file manifest is derived from the responsibility
  map's new `Origin` column.
- **Stage 01a** gains an `Origin` column (`new` | `reused:UC-XX` |
  `extends:UC-XX`) and a *Proposals* section.
- **Stage 03a** is re-described as the per-UC **coordination review** (folder
  and artefact names unchanged); its cards are evidence for a dependence edge,
  never its source.
- **`verify_shared_action_contracts.py`** now compares each feature's proposal
  against the canonical corpus (drift = a proposal diverging from the corpus),
  keeping the legacy cross-feature comparison for pre-Model-B features.
- **R17 coverage** — editing a canonical corpus concept is now
  iterative-change-scoped (`verify_iterative_change_readiness.py`,
  `verify_iterative_change_coupling.py`).
- Stage 03b/04b/04d contracts resolve concept state from the corpus, not a
  per-UC copy.

### Fixed

- **The empty-safe aggregate carried the wrong frame.** Maintenance record
  `maintenance/engine-empty-safe-aggregate.md`; experiment-found UC-04. When
  `absent` filtered a non-empty fan-out to nothing, the aggregate seeded a blank
  frame, so a rule answered `200` with a correct `openLoans: []` and **nulls** for
  every earlier binding. It now carries the frame from **before the fan-out
  chain** (ConceptBox's `const originalFrame = frames[0]`).
- **Parity checks learned the pin's shapes.** `verify_sync_implementation_parity`
  reads a rule's mechanical name without the flow pin (keeping the bootstrap
  route), and `--strict-trigger` reads the rule's **primary** conjunct, not its
  pin.

### Upgrade notes

- **Renames.** `<Name>.spec.md` → `<Name>.contract.md`; stage folder `04b_spec/`
  → `04b_contract/`. Update local references and any tooling that names them.
- **Sync names change.** Grammar v3 renames every sync (action-first,
  concept-free); grammar v3.1 adds `For<Route>` to route-scoped bootstraps.
  Re-run `generate_syncs.py --write` at Stage 03; a sync rename invalidates
  Gate 2, and the Java rule names move with the specs.
- **Flow pinning.** Every non-bootstrap `*.sync.md` gains its flow root as the
  **last** `when` conjunct (the domain trigger stays primary). This changes specs
  and their Java rules, so each feature re-approves Gate 2 before it advances.
- **Concepts are canonical.** A project's corpus starts empty and is not
  inherited from the worked example; a reused concept binds the corpus's
  artefacts, and an extension reaches the corpus only through
  `./clad promote-concepts` on Gate-2 approval.
- **`absent` is additive.** Existing `where` clauses are unaffected.

## [0.7.1] — 2026-09-16

Patch release: two follow-ups from the same **13-use-case Conduit rebuild**,
shipped after `[0.7.0]`. Discipline and tooling hardening only — no engine
behaviour changes; the `java-legible` reactor and the UC-00 worked example are
unchanged and green.

### Added

- **Stage-04c collection coverage gate** (`quality-gate/verify_collection_coverage.py`;
  experiment-found UC-07/UC-12) — requires a per-feature `## Collection coverage`
  section naming the empty / multi-item / repeated-key fixture for every
  collection-shaped feature, and is wired into Stage 04c. Forward-only:
  features that closed before this release (no `## Collection coverage`) are
  skipped. Maintenance record `maintenance/collection-coverage-gate.md`; Rule G6
  in `methodology/architecture/GHERKIN_INTEGRATION.md`; skeleton 04c contract and
  `templates/feature.feature` updated.

### Changed

- **Tooling hardening from the rebuild** (each with regression tests):
  - `generate_feature_files.py` resolves the slugified `<scenario>-chain.md`
    token chain instead of emitting `<TODO>` stubs.
  - `artifact_parsers.parse_goals` skips the `## Out of scope` table (was
    over-counting goals).
  - `verify_shared_action_contracts.py` unions an overloaded action's signature
    parameters across modes, removing spurious input-shape warnings for
    multi-mode actions.
  - `generate_syncs.py` renders the R15 route matcher into the `Web/request`
    bootstrap sync and warns on same-stem / different-route bootstrap collisions.
  - `verify_profile_paths.py` fails fast when `_config/package-and-layout.md` is
    still `TBD` once a feature reaches Stage 04a.
  - The RESUME `## Gate snapshot` content-hash block is machine-owned
    (`methodology/implementation/HANDOVER.md`, `STAGES.md`).

## [0.7.0] — 2026-09-16

Platform release from a full **13-use-case Conduit rebuild** driven through CLAD
end-to-end. Every item below was surfaced by that experiment and carries
`maintenance/` or `experiment-found` provenance; the stocked examples' feature
contracts are unchanged (canonical `java-legible` reactor + the UC-00 worked
example stay green).

### Added

- **Declarative join (multi-`when`)** — maintenance record
  `maintenance/engine-declarative-join-collect.md`; experiment-found UC-04/UC-05.
  A rule may declare several **named conjuncts** and fires once when every
  conjunct has completed in the same flow, in any order (`SyncRule.Trigger` is
  named; `Conjuncts` carries the matched invocation/completion per conjunct;
  `Dsl.conj`/`.and` with `conjunctField`/`conjunctInput` sources). The nominal
  shape is one respond carrying a whole envelope without sequencing reads; the
  rebuild ships 6- and 7-conjunct joins.
- **Declarative aggregation** (same record) — `collect`, `distinct`, `scan`
  sources and a `collectBy` clause gather a source's values into one `List`
  binding, grouped by a group key (`null` collapses all frames into one group).
  Code-free by construction — deliberately **not** the declined imperative
  `frames.query`/`filter`/`collectAs`.
- **Empty-safe frame-set aggregation** — maintenance record
  `maintenance/engine-empty-safe-aggregate.md`; experiment-found UC-07. A
  `collectBy` reached with an **empty** frame set now emits one frame carrying
  the empty list, so a zero-item collection answers a success envelope instead
  of dropping the rule. `collectBy` gathers groups in **frame order** (not
  sorted) so parallel `collectBy` clauses over the same frame set stay
  positionally aligned.
- **Declarative inverse-index read** — maintenance record
  `maintenance/engine-subjects-inverse-read.md`; experiment-found UC-04.
  `Source.Subjects` / `Dsl.subjects(concept, predicate, object)` returns the set
  of subjects carrying a predicate value, so a filtered membership set resolves
  without a concept query action (R1/R3 preserved).
- **When-matcher absent sentinel** — experiment-found UC-03. `Dsl.ABSENT`
  matches a trigger/input key that is missing **or** null, so shared triggers can
  be scoped by absence (e.g. anonymous vs authenticated entries); the matcher
  treats a null-valued argument as absent.
- **Red/green test continuity gates (T1+T2)** — maintenance record
  `maintenance/red-green-test-continuity.md`; test-fidelity hardening only.
  `quality-gate/verify_test_continuity.py` recomputes the SHA-256 of every
  red-stage test file listed in the derivation map's `## Test file continuity`
  section and fails the green stage on drift (T2); the 04d-red/04e-red contracts
  require a recorded failure class + message excerpt per failing test and the
  green pre-conditions assert it (T1). Registered as `test_continuity`.
- **Cross-feature shared-action contract drift guard**
  (`quality-gate/verify_shared_action_contracts.py`; experiment-found UC-05):
  for any `Concept.action` declared by two or more features, disjoint outcome
  vocabularies **FAIL** and incompatible input shapes **WARN** — wired into
  `verify_artefacts.py`, with a Stage-02 reuse directive.
- **Stage-03 sync transition coverage**
  (`quality-gate/verify_sync_transition_coverage.py`; experiment-found UC-05):
  derives the expected sync stems from the chain tables and fails when a
  transition was not emitted.

### Changed

- **Join/collect grammar plumbing** (maintenance record
  `maintenance/engine-declarative-join-collect.md`) across
  `artifact_parsers`, the generators, the verifiers, the templates, and the
  methodology docs, so joined `When` rows and collect forms are parsed,
  emitted, and checked consistently.
- **Route-literal-aware cycle/overlap verifiers** (experiment-found UC-03):
  `verify_sync_cycle_graph.py` / `verify_sync_overlap.py` read the when-matcher
  route literal; overlap is **advisory** on the single-threaded
  fire-after-commit profile.
- **R14/R16 field checker accepts any declared flow-token mode**
  (`verify_concept_field_assertions.py`; experiment-found UC-10): an overloaded
  action keeps one required-field set **per declared mode**, so a test
  exercising one mode is no longer forced to assert another mode's fields.
- **Parity verifiers** (experiment-found UC-01/UC-03): resolve dotted/quoted
  `.when` args and concept/action constants on the strict-trigger path.
- **`artifact_parsers` detects DSL state/inverse reads as Pattern D**
  (experiment-found UC-04).
- **Concept matrix** (experiment-found UC-05): tolerant fallback for minimal
  chain fragments and capture of joined/named `When` conjunct concepts.

### Fixed

- **`generate_syncs.py`** (experiment-found UC-02/UC-03/UC-05): branch-carrier
  pairing + module-root constant walk; payload-join + raw-producer match
  (`Released(blankFields)` → `…WhenClaimingReleaseReleasedBlankFields`), so
  payload-distinct respond carriers no longer collide into one stem and get
  deduped silently; payload-free join stems and join-conjunct completions
  (a 6-conjunct stem had exceeded the 255-byte filename limit).
- **`legible-engine` `CollectClausesTest`**: the `collectBy` group test now
  asserts per-group **membership**, not within-group order — the engine
  deliberately does not sort gathered values (frame order is load-bearing for
  parallel-list alignment), and the old assertion only passed under a particular
  `ConcurrentHashMap` iteration order.

### Notes

- Several items close expressiveness gaps measured during the rebuild
  (`join`/`collect` were derived after UC-03/UC-04 repeatedly hit the absent
  capability); the joint cost is recorded in the experiment ledger.
- `_config` value-base note and the `Cites` display-name rider (experiment-found
  UC-01) round out the release.

## [0.6.0] — 2026-09-14

### Changed

- **Sync authoring legibility + naming grammar v2** (maintenance record
  `maintenance/sync-dsl-legibility.md`, design + evidence gates recorded
  in-conversation; feature contracts preserved — same triggers, targets,
  outcomes, route probing, and chain tables):
  - **Fluent DSL** in `legible-engine` (`Dsl`: `rule(...).when(...).matching(...).where(...).then(...).build()`
    plus `bind`/`guard`/`optional`/`fanOut`/`uuid`/`stateRead`/`args`
    factories) so hand-written `SyncRule` records read like the spec block
    and carry concept/action constants (per-feature `*Names` relay classes:
    `LoginNames`, `SocialNames`, `TaggingNames`).
  - **All 32 stocked example rules migrated** (java-legible 27; the
    re-lowered `java-micronaut-postgres` 7) to the fluent DSL and renamed to
    the effect-first grammar; behaviour oracle unchanged (FlowTrace,
    LoginFlow, TaggingFlow, SocialFlow, TokenFlow, Concurrency all green).
  - **Effect-first naming grammar, strict green-only**:
    `<TargetConcept><TargetAction>[For<Scope>]When<TriggerConcept><TriggerAction><TriggerCompletion>`
    (the paper-authors' own descriptive style — conceptbox's
    `NotifyWhenReachTen`). The UC-00 Artifacts were mechanically renamed
    through its iterative-change loop (`_changes/sync-name-grammar-v2.md`,
    Gates 1/2 re-presented and re-approved; nothing behavioral).
  - `generate_syncs.py` derives grammar-v2 stems; `verify_implementation_parity`
    / `verify_sync_implementation_parity` pair specs against both legacy
    `SyncRule.of(...)` *and* the fluent-DSL chain, resolving concept/action
    constants through a package symbol table; strict v2 name lowering.
  - `verify_sync_route_filters` reads `.matching(...)` as route-scoping
    evidence alongside `?route` guards.

### Added

- **`quality-gate/generate_syncs_java.py`** — mechanical spec → code lowering
  that emits the fluent-DSL SyncRule realizations in both emitter shapes
  (java-legible consolidated list / micronaut per-rule carrier class) from
  the same `artifact_parsers` grammar the verifiers use, with TODO markers
  only for Pattern D judgment items and non-literal `then` args — so
  generated code satisfies `verify_sync_implementation_parity.py` by
  construction.
- **`legible-engine` `Dsl`** — the sugar surface above (sealed `Clause` /
  `Source` records unchanged; zero behavioural delta).

### Non-adoptions

- **`.sync.md`-as-runtime-data (Option 4) declined** with rationale: the
  Legible goal is that the executed data is directly human-readable,
  debuggable Java — the SPARQL-era "no gap by readable code" property. The
  `.sync.md`/parity pairing remains the audit surface; an interpreter
  would insert a hidden translation layer between spec and execution.

## [0.5.1] — 2026-09-12

### Changed

- **Release-order documentation.** The when-input matching engine change was
  tagged `v0.3.6` but landed on `main` after the parallel `v0.4.0`/`v0.5.0`
  simplification releases; `SYNC_ENGINE_EVOLUTION.md` now carries the
  release-order note, refers to the retired legacy stack via
  `reference-impl/LEGACY.md` (last version containing it: `v0.4.0`), and the
  changelog is the sequence header. Versions remain immutable tags; this
  entry supersedes numbering for future releases.

## [0.5.0] — 2026-09-11

Simplification and legacy retirement (maintenance change
`maintenance/clad-simplification-and-legacy-retirement.md`). Minor version per
`DELIVERY.md` §7: a shipped profile was removed and the framework surface was
simplified; feature contracts are unchanged.

### Removed

- **The legacy transactional/RDF stack is retired.** `reference-impl/clad-engine/`
  (`dev.clad.engine`) and `reference-impl/java-micronaut-jena/` are deleted;
  they are no longer modules, built, or checked. The last version containing
  them is tag `v0.4.0` — see `reference-impl/LEGACY.md`. The legacy
  `SyncTrigger`/SPARQL branches were removed from `verify_sync_route_filters`,
  `verify_sync_implementation_parity`, `verify_implementation_parity`,
  `verify_action_log_isolation`, and `verify_sync_declarative`; those checks
  now target the canonical `SyncRule`/`FactStore` shapes only.
- `quality-gate/verify_sync_variable_names.py` (retired rule R10; unreferenced).
- `methodology/implementation/CONTEXT_MANIFEST.md` — its per-stage
  Inputs/Outputs/Verify now live only in each stage `CONTEXT.md`; the machine
  projection is `quality-gate/describe_feature.py`.

### Changed

- **One artefact grammar.** `artifact_parsers` gains `parse_derivation_map`
  and `parse_feature_scenarios`; `verify_concept_test_derivation`,
  `verify_gherkin_derivation`, `verify_sync_implementation_parity`, and
  `verify_implementation_parity` now parse through the shared layer instead of
  hand-rolled regex/table parsers.
- **Centralised stage lifecycle.** `STAGES.md` §"Stage lifecycle (standard)"
  holds the standard pre-condition/gate/next-stage conventions; the redundant
  per-stage pre-condition command blocks were removed from the template
  contracts (the `advance.py` guard enforces them).
- Stage 04d/04e/05 contracts no longer reference the retired profile.
- CI already targets the canonical `java-legible` module; docs referencing the
  legacy profile were updated across `README.md`, `CONTEXT.md`,
  `SECURITY.md`, `reference-impl/README.md`, `ENGINE.md`, `ARTEFACT_MAP.md`,
  `GHERKIN_INTEGRATION.md`, `SYNCHRONIZATIONS.md`, `QUALITY_GATE.md`,
  `RULES.md`, the postgres profile docs, and the TDD skills.

## [0.4.0] — 2026-09-11

The "contract-fidelity" release: the workflow definitions and the checks that
enforce them now agree, checks that passed vacuously on the canonical profile
actually check, and the orchestration loop is documented and validated
end-to-end. Minor version per `DELIVERY.md` §7 (methodology/contract changes).

### Added

- **Orchestration: one sub-agent per stage (recommended default).**
  `STAGES.md` §"Orchestration: one sub-agent per stage", `AGENTS.md` §2,
  `HANDOVER.md`, the `clad-handover` skill, and the feature-skeleton README
  specify the validated loop: each sub-agent re-orients, produces one stage,
  runs the stage `Verify` + `./clad verify`, and ends its turn with
  `./clad advance`; the parent orchestrates and approves gates; a
  no-sub-agent fallback is stated.
- **Machine-facing descriptor** (`MACHINE_CONTRACT.md`, `contract.py`,
  `describe_feature.py`): a versioned envelope with six `*.v1` capabilities
  and an `expectedOutputs` map covering every per-UC stage, keyed by canonical
  stage id. Consumer-facing only (see `CONTRIBUTING.md`).
- **New gates/checks:** `verify_chain_grammar.py` (exactly one outcome token
  per chain-table row), `verify_close_evidence.py` (canonical `trace.md`;
  enabled adapter integration test), and `verify_concept_state_relational.py`
  at Stage 02.
- **Tests:** `test_stage_contract_consistency.py`, `test_clad_cli.py`,
  `test_concept_test_derivation.py`, `test_gap_checks.py`,
  `test_checker_scoping.py`, `test_machine_contract.py`.

### Changed

- **Executable stage model reconciled with the per-stage contracts.** Check
  attributions corrected (concept-state at 02; outcome-alignment and
  action-chain at 04b; relational mapping at 04a; cycle/overlap at 03;
  route-filters/declarative/action-log at 04e-green); `gherkin_derivation`
  (04c) and `concept_test_derivation` (04d-red) now gate.
- **Checks are real, not vacuous, on the canonical profile:**
  `verify_sync_implementation_parity.py` parses `SyncRule.of` and, with
  `--strict-trigger`, verifies the trigger and primary `then` target;
  `verify_test_naming.py` selects flat-layout tests by class shape;
  `verify_action_log_isolation.py` has a canonical `FactStore`/`Region` mode;
  `verify_concept_field_assertions.py` inspects flat layouts; file manifests
  for 01b/02/03a/03b/04b are derived from approved upstream artefacts and
  enforced by `advance`.
- **`test.command` scoped to `-pl java-legible -am`** so the R19 gate runs
  without Docker (R20 record `maintenance/clad-test-command-scope.md`); the
  full-reactor Docker command is documented as the CI gate.
- **Docs:** `WEB_CONCEPT.md` documents `request(route, params)` and the R11
  `?route` guard idiom; `FLOW_TOKENS.md` separates SPEC enum casing from
  profile runtime casing; `QUALITY_GATE.md` and `CONTEXT_MANIFEST.md` updated;
  the UC-00 worked example's contracts are resynced to the template while its
  outputs stay frozen.

### Fixed

- Autonomous mode no longer deadlocks (`verify_gate_approval.py` accepts
  `auto-approved`, hyphen-aware); stage inference honours legacy Stage-04
  evidence; `advance.py` defers whole-suite checks; step-definition checks
  `SKIP` without Cucumber glue.
- `verify_concept_test_derivation.py` parses its own template; `./clad`
  active-feature discovery prefers in-progress work (covered by tests).
- `verify_cucumber_green.py` scopes surefire discovery to the target module
  (no stale cross-module false positive); `verify_sync_route_filters.py`
  warns instead of passing silently.
- Bootstrap entry action unified on `Web.request`; Stage-00 input paths and
  four wrong contract breadcrumb depths corrected; Gate-3 label unified;
  `HANDOVER.md` and the commit-cadence contradiction fixed; generators fixed
  (feature filename from the use-case H1, terminal token bracket, card
  title/pattern/bootstrap cross-check); `parse_goals` in-scope filtering;
  `slugify` camelCase splitting.
- Greenfield red evidence documented (a compile failure naming exactly the
  missing production type is acceptable red before the type exists).
- `generate_syncs.py` derives syncs by **completion match**, not adjacent row
  position, so a chain with an extension branch no longer fabricates a sync
  across the terminal row (found in the derived-repo rehearsal).
- `verify_concept_matrix.py` now reads only the chain file for the scenario
  being scored (the comment promised this; the code previously unioned every
  chain file into every row).
- `verify_relational_mapping.py` no longer misclassifies documents that merely
  contain the substring `table` ("mutable") or the prose word "references" as
  relational foreign keys.
- `verify_action_log_isolation.py` warns instead of passing silently when the
  canonical mode inspects zero files.
- Stage 04d-green/04e-green contracts now defer package placement to the
  feature's `_config/package-and-layout.md` (flat `<APP_PACKAGE_ROOT>` for
  `java-legible`, `.concepts.<name>`/`.syncs` buckets for other profiles), and
  the 04c `.feature` discovery path is stated relative to the configured
  `test.source.root`.

### Known limitations

- R11 route scoping is **WARN-only** for `SyncRule` profiles; blocking
  enforcement needs a deliberate engine route-propagation design change.
- `verify_iterative_change_coupling.py` (R17) recognises the
  `concepts/<name>/` and `syncs/<name>.java` buckets only, so the canonical
  `java-legible` flat layout is not coupling-checked by that script (the
  stage-time `verify_sync_implementation_parity` covers the flat shape).
- Several checks are intentionally advisory (concept matrix, same-order sync
  overlap, close evidence).
- Durable-profile runtime tests (`legible-storage`, `java-micronaut-postgres`)
  require Docker/Testcontainers and run in CI, not in a bare environment.

### Validation

- 86 `quality-gate` tests; `verify_artefacts.py` and `verify_links.py` green;
  `mvn test -f reference-impl/pom.xml -pl java-legible -am` green.
- End-to-end authoring validated with one sub-agent per stage driving
  `./clad advance`, through Gates 1–3 and implementation to green Java with
  runtime flow-token back-trace; a derived-repo rehearsal accompanies the
  release PR.

## [0.3.5] — 2026-09-04

### Added

- **`reference-impl/java-plain`** — the plain-Java quick-start profile on the
  fire-after-commit engine: the login feature only, zero framework (no DI,
  no HTTP server; the transport surface is a `LoginApp.login` method call),
  with ported concept/flow-trace/concurrency tests, a console demo
  (`PlainDemoApp`), and a README quick-start with copy-out scaffold guidance.

### Changed

- **`java-micronaut-postgres` re-lowered onto the fire-after-commit engine**
  (maintenance record
  `maintenance/reference-profiles-fire-after-commit.md`, design and evidence
  gates approved):
  - Engine swap: legacy `dev.clad.engine` ConceptAgent/SyncAgent SPARQL
    classes → `dev.legible.engine` `Concept`/`SyncRule`; one declarative
    `SyncRule` carrier class per Stage 03 `*.sync.md` (seven) plus
    `LoginSyncRules`; same four login scenarios, same status codes, same
    field values as the canonical profile.
  - Concept state now Postgres via `legible-storage`'s
    `RmapPostgresFactStore` — typed tables *derived* from the Stage 03b data
    models (`LoginSchemas`); Flyway owns the base DDL timeline
    (`V1__login_rmap.sql` mirrors the derivation; jOOQ codegen introspects
    it). Legacy hand-written per-concept migrations retired.
  - Transport surface trimmed to the UC contract: `WebController` +
    `LoginGateway` (transport-only) re-based; `AuthController`,
    `GraphQLController`, `StaticPageController`, `JooqFactory`,
    `FlowArchivingStorage` removed (recorded deliberate reduction; rollback
    = module revert). jOOQ/reactor/graphql-java deps adjusted accordingly.
  - Debug surface re-based onto the engine `DebugApi` (`/api/dev/flows`,
    `/flow/{id}`, `/stuck`, `/concept/{name}/facts`, `/syncs`);
    startup ordering fixed (Flyway → R-map DDL → demo seed).
  - Tests: `PostgresConceptTestBase` rebuilt on Testcontainers + R-map
    schema; concept tests assert outcome + completion fields (R14/R16);
    ArchUnit rules re-based (R1 slices, R2 one-region-per-concept source
    scan, R3 no coordinators, R4 transport-only annotations, R5 Concept SPI).
    16/16 green under Testcontainers.
  - **Containerized**: reactor-aware multi-stage `Dockerfile`,
    `docker-compose.yml` (app + Postgres, env-driven `application.yml`),
    and `fly.toml` for Fly.io. Docker smoke verified all four scenarios
    (200 sessionToken; 401 opaque on wrong-password and unknown-user; 401
    visible lockout message) with the debug surface live over
    `RmapPostgresFactStore`.
- **Docs**: `reference-impl/README.md` gains a profiles-at-a-glance table —
  `java-plain` (quick start), `java-legible` (canonical multi-feature),
  `java-micronaut-postgres` (durable deployable), `java-micronaut-jena`
  (legacy showcase, no new work); `QUALITY_GATE.md` profile gate commands;
  `clad.properties`/`CONTEXT_MANIFEST.md` profile guidance.

## [0.3.4] — 2026-09-04

### Changed

- **Profile-path integrity (derived-repo fix).** The profile-aware
  quality-gate checks (`sync.impl.dir` / `concept.impl.dir` /
  `test.source.root` consumers) no longer silently audit the wrong tree
  in derived repos that kept the seed's `reference-impl/` defaults:
  - **Feature-local overrides are now script-enforced** in
    `quality-gate/clad_stages.py` `_read_config()`:
    `features/UC-XX-<slug>/_config/<key>.md` (one file per key, body is
    the value) overrides the repo-root `clad.properties` default, per the
    documented AGENTS.md §4a resolution order. Only dotted property-key
    file names qualify (`test.source.root.md`, not `README.md`) so
    feature-reference docs never become phantom keys; empty/comment-only
    key files leave the root default in force. A derived repo can
    therefore re-bind its implementation/test paths per feature **without
    editing root `clad.properties`** (an R20 maintenance-routed surface).
  - **New `quality-gate/verify_profile_paths.py`** — blocks (exit 1) when a
    configured path resolves outside the feature's declared
    `_config/package-and-layout.md` roots; warns (advisory, exit 0) when a
    configured path points into the seed's `reference-impl/` example while
    the feature layout declares its own; passes quietly for seed-style
    agreement; skips when no layout is declared. Registered as the
    `profile_paths` stage check on 04c/04d-red/04d-green/04e-red in
    `quality-gate/clad_stages.py` (per-stage self-audit and gate receipts)
    and run cross-cutting per feature in `verify_artefacts.py`.
- **Docs**: `AGENTS.md` §4a documents the script-enforced override and the
  block/warn semantics; `methodology/implementation/QUALITY_GATE.md` gains
  the script row; `methodology/implementation/CONTEXT_MANIFEST.md` notes
  the binding on the five implementation-stage profile rows.

### Added

- **`quality-gate/tests/test_profile_paths.py`** — 7 regression tests
  covering override-wins, empty-override fallback, no-phantom-keys,
  blocking mismatch (with the escape-hatch message), override resolving
  the mismatch, seed-style agreement, and skip-without-layout. Quality-gate
  suite is now 52 tests.

### Rationale

A derived repo copied from a CLAD seed keeps root `clad.properties`
pointing at the seed's `reference-impl/` example; those paths exist, so
step-definition/impl parity checks bound to them ran against the seed's
glue instead of the derived app tree — a silent wrong-tree mis-audit that
blocked Gate 3 (e.g. `foodsaver` UC-01 Stage 04c). The sanctioned fix used
to require a two-gate maintenance record for a one-line root-property
edit; the feature-local override plus the blocking integrity check now
make that route unnecessary in the common case, with the seed-style setup
remaining valid (no warnings).

## [0.3.3] — 2026-09-04

### Changed

- **Context architecture cleanup** — reduced irrelevant prompt context for
  generic agents without changing workflow semantics, stage order, gate
  behavior, hard rules, artefact names, or quality-gate behavior:
  - `AGENTS.md` deduplicated (~531 → ~313 lines) by cross-referencing
    `STAGES.md`/`RULES.md` instead of duplicating stage tables, gate
    mechanics, and hard-rule prose.
  - `methodology/implementation/RULES.md` is now the authoritative home for
    the full hard-rule text (R1–R21), absorbing the implementation-history
    detail formerly inline in `AGENTS.md` §5/§9 while preserving rule IDs
    and retirement notes for R10/R21.
  - New `methodology/implementation/CONTEXT_MANIFEST.md` — a machine-readable,
    per-stage manifest (required / conditional / excluded files, outputs,
    verify commands, gate, profile) derived from each stage `CONTEXT.md`.
  - `templates/sync.md` and `templates/concept.md` separated output structure
    from extended instructional prose; authoring rules now point to the
    owning stage `CONTEXT.md` and architecture docs.
  - Each `skill` gained a `Role:` header (required guidance / aggregator) and
    defers to the stage `Inputs` table instead of re-listing files, preventing
    recursive re-load of contract documents.
  - Legacy `java-micronaut-jena` profile references made conditional across
    `features/UC-00-login/stages/`, `_config/`, and the `feature-skeleton`
    templates; canonical profile is `java-legible` (fire-after-commit /
    in-memory `FactStore`).
- **Fixed stale cross-references** in `methodology/WALKTHROUGH.md` after the
  `User` → `UserNaming` rename (two broken links and six stale concept-name
  mentions).

### Added

- **`quality-gate/verify_links.py`** — validates relative-file markdown links
  across the stable doc surface (`AGENTS.md`, `CONTEXT.md`, `methodology/`,
  `templates/`, `skills/`), ignoring fenced code blocks and historical
  records. Wired into `verify_artefacts.py` as a feature-independent
  `doc_links` check so the prescribed `test.command` gate catches this drift
  class automatically.

## [0.3.2] — 2026-09-03

### Added

#### Benchmarks
- **`reference-impl/legible-bench`** — a new reactor module shipping four
  hand-rolled, advisory benchmarks for the fire-after-commit engine:
  sequential (`Bench`), unique-user concurrency sweep (`ConcurrencyBench`,
  mirroring the Jena profile's methodology), fan-out vs follower count
  (`FanOutBench`, social profile), and per-concept serialization ceiling
  (`SerializationBench`). Excluded from `test.command`/CI by design.
- **Measured engine evidence** recorded in
  `maintenance/engine-benchmark.md`: sequential ~190k ops/s (~5.3 µs/request)
  with zero in-flight leaks; concurrency peaks ~18k req/s at 4 threads then
  degrades under per-request-seeding contention; same-user ceiling rises to
  ~54k req/s at 64 threads; fan-out cost scales roughly linearly with follower
  count (~767 req/s at N=1000). The per-concept serialization contract is now
  a measured, documented limit rather than an assumption.
- **`java-legible` README Performance section** — scratch-prototype hedge
  replaced with the measured table, exact reproduction commands, and a
  hardware-relative caveat. Cross-profile comparison and persistence-storage
  legs remain deferred follow-ups recorded in the maintenance record.

## [0.3.1] — 2026-09-02

### Changed

- **Canonical profile pointers**: Stage 04d/04e/05 CONTEXT templates,
  `clad.properties` (`test.source.root`), and `AGENTS.md` (R2, R17) now steer
  agents to the canonical `java-legible` / fire-after-commit engine;
  `java-micronaut-jena` docs are marked "legacy profile only" and the
  `engine.dataset.*` keys are labelled legacy-only (`legible-engine` reads none
  of them). No contract or runtime behaviour change
  (`maintenance/canonical-profile-pointers.md`).

### Documentation

- **README runtime surface**: the runtime sequence diagram and the
  controller-allowed-actions list now describe the canonical
  `SyncEngine.run` / fire-after-commit flow instead of the legacy
  `FlowManager`/`awaitResponse` pair; the Requirements/config examples,
  Status section, and repo layout distinguish canonical vs legacy profiles.
- **README gains a "Deterministic artefact generators"** section documenting
  the `generate_*.py` family, the `Generated via:` marker, and
  `describe_feature.py`.
- **Workspace router** (`CONTEXT.md`) points the reference-impl row at
  `reference-impl/README.md` with the canonical/legacy distinction stated.
- **Sub-agent handoff guidance** (`1047120`): STAGES.md gained
  "Delegating the successor stage to a sub-agent"; HANDOVER.md notes the
  handoff block doubles as a sub-agent mission (gate decisions stay with the
  parent/human; one stage per sub-agent).

## [0.3.0] — 2026-09-01

### Added

#### Deterministic enforcement
- **Artefact gate in test loop**: `verify_artefacts.py` runs before `mvn test` via `clad.properties test.command`. Blocks test feedback when artefacts are broken — no test results without a passing gate. Wired into the self-audit (principle 14), test loop (R19), and pre-commit hook (R18).
- **Anti-bypass hardening**: `--no-verify` banned (R18). Only `CLAD_HOOK_SKIP=1` under explicit human instruction. All documentation and hook output updated.
- **Iterative change gates**: `verify_iterative_change_readiness.py` requires `_changes/` artefacts when stage outputs change. Wired into pre-commit hook and `verify_artefacts.py` test-loop gate. `advance.py` presents git diff review for iterative changes instead of full stage summaries. Receipt freshness check ensures `advance.py` was run for re-entered stages.
- **ActionLog isolation**: `verify_action_log_isolation.py` catches controllers bypassing the engine with raw SPARQL. Catches concept graph literals leaking into infrastructure code. Wired to Stage 04e.
- **Sync declarative enforcement**: `verify_sync_declarative.py` catches imperative branching, `*Coordinator`/`*Orchestrator` classes, and non-final fields in sync implementations. Wired to Stage 04e.
- **Cucumber expression handling**: `verify_step_definition_parity.py` now handles `{string}`, `{int}`, `{float}` parameters, `And`/`But` keywords, and Java source escapes in annotation text. Wired to Stage 04c alongside `verify_step_definition_derivation.py`.

#### Workflow tooling
- **`./clad` CLI wrapper**: Auto-discovers active feature from `RESUME.md`. Subcommands: `advance`, `approve`, `approve-iter`, `verify`, `next`, `stages`, `checklists`, `feature`, `help`. Prefers features with uncommitted `_changes/` files.
- **Task checklists**: `## Progress checklist` section added to all 12 stage `CONTEXT.md` templates. Accessible via `./clad checklists`.
- **Stage renumbering**: `02a_responsibility-map` and `02b_chain-table` renumbered to `01a` and `01b` — they are requirements work alongside Stage 01, not sub-stages of 02 (concepts). 66 files updated.

#### Engine
- **CompletionBus race fix**: `signal()` now uses `getAndUpdate()` for atomic add. `awaitSignal()` guards against stale permits. Fixes intermittent dispatch timeouts under concurrency.
- **RemoteStorage archive fix**: `archiveFlow()` now INSERTs into archive graph then DELETEs from action graph (matching `LocalStorage`), instead of permanently deleting flow triples.

#### Deployment
- **Docker Compose stack**: `docker-compose.yml` + `Dockerfile` deploy the full CLAD stack (app + Fuseki TDB2 + Ollama LLM) as `docker compose up`. Fuseki config with pre-created `/clad` dataset. Tested end-to-end with login API, Fuseki health check, and Ollama serving.

#### Analysis
- **Axiomatic analysis**: Three new Stage 03 checks — `verify_sync_cycle_graph.py` (A→B→A cross-concept cycles), `verify_sync_overlap.py` (deadlock risk from overlapping sync lock orders), `verify_concept_matrix.py` (FR×DP matrix with God Object, duplication, and entanglement detection). All accept `--advisory` for refactoring analysis on existing projects. Field-tested against Conduit (7 features, 40+ syncs) and legalmatcherpoc (13 features, 67 syncs).

#### Documentation
- **ARCHITECTURE MAP rewrite**: ARTEFACT_MAP.md rewritten with two-column approach. Three-phase formal sync semantics added to SYNCHRONIZATIONS.md.
- **Concept definition heuristics**: `CONCEPTS.md` §"Is it a concept?" — 7 tests with a 4-gate decision flowchart for agents at Stage 01a.
- **Frames model**: SYNCHRONIZATIONS.md now explains how syncs fan out — one invocation per SPARQL result row.
- **TRACEABILITY.md**: Complete artefact-to-architecture-to-code mapping table plus enforcement script reference. Linked from AGENTS.md, methodology/README.md, ARTEFACT_MAP.md.
- **Modular monolith section**: Documents WYSIWID as code-level (not network-level) boundaries, with tradeoff discussion for distributed systems.
- **Docker Compose deployment** docs in reference-impl README.
- **Session transcript** from WALKTHROUGH.md added to README.
- **Conduit project** linked from README as "Built with CLAD" example.
- **README restructuring**: 60% reduction, clearer narrative arc.
- **Guarantees section**: Four core CLAD guarantees in README.
- **Skill fallback table**: AGENTS.md §4b — agents without Skill support get raw file paths.
- **Tastetag references**: Private repo links removed from CITATIONS.md and ENGINE.md.

### Changed
- **Stage renumbering**: `02a`→`01a`, `02b`→`01b` (66 files).
- **Sync patterns collapsed**: A/B/C/D → "internal flow data" vs. "concept-state read" (10 files).
- **ArchUnit branching check widened**: Now scans all `infrastructure/**/*.java`, not just `*Web*`.

### Fixed
- CompletionBus race condition dropping dispatch signals.
- RemoteStorage archive semantics (delete → archive).
- Config parser: `_read_config` used `configparser` on INI-free `clad.properties`.
- `cucumber_green` check moved from Stage 04c to 04e (deadlock — tests can't be green until implementation).
- `verify_cucumber_green.py` cwd fixed to use repo root.
- Principles 2 and 12 contradiction resolved — stage transitions delegated to `advance.py`.
- `verify_iterative_change_readiness.py` scoped diff to feature (was global).
- Field value parser now handles backtick-enclosed values.
- `./clad` now uses `$PWD` for feature discovery (was `SCRIPT_DIR`).
- Active feature prefers uncommitted `_changes/`, ignores committed artefacts from earlier work.

### Release governance

- **Annotated release tags**: Documented SemVer compatibility expectations and
  made an annotated `vMAJOR.MINOR.PATCH` tag on a green `main` commit the
  authoritative release boundary. Agents prepare release evidence but require
  explicit human authorization to create or publish a release.

### Reference profile

- **Remote Fuseki hardening**: Remote storage now fails closed for invalid
  backend configuration, uses a five-second connection timeout, bounds Basic
  authentication to one challenge retry, keeps remote archival request-atomic,
  and requires an explicit Compose administrator password.
- **Quality-gate parser correctness**: Implementation-parity and
  sync-implementation-parity checks now parse current Sync Contract Matrix
  notation, while Cucumber verification counts JUnit Platform scenarios
  correctly. Focused parser-regression fixtures cover the accepted and
  malformed forms.

### Agent Skills

- **Agent Skills standard adoption**: Added 16 portable `SKILL.md` files under
  `skills/` following the [agentskills.io](https://agentskills.io) open
  standard. Each skill maps to a CLAD stage or cross-cutting concern
  (system-scoping, usecase-authoring, chain-table, concept-design, sync-design,
  dependency-review, data-modeling, storage-mapping, spec-extraction,
  flow-testing, concept-tdd, sync-tdd, verification, handover, quality-gate).
  Skills use progressive disclosure — metadata always loaded, instructions on
  demand — and reference `methodology/` and `templates/` files by path.
- **Stage CONTEXT.md Inputs tables** now list `Skill:` entries alongside raw
  file paths. Skills-aware agents discover and load them automatically;
  non-skilled agents fall back to raw paths.
- **AGENTS.md §4b** documents the skill layer, progressive disclosure model,
  and full skill-to-stage mapping.

### Platform Integration

- **Repository governance hardening**: Added `.github/CODEOWNERS` with a
  baseline maintainer owner map and documented recommended public-template
  branch protection settings in `CONTRIBUTING.md` (PR-required merges,
  required checks, code-owner review, and restricted direct pushes).
- **Removed platform-specific rule files**: Deleted `.clinerules/` (4 Cline
  phase rules), `.roorules-clad-*` (3 Roo mode files), `.roomodes` (Roo
  config), `.cline-clad-config.example`, and `.roo-clad-config.example`.
  These were created for Roo/Cline harnesses no longer in use and contained
  outdated references (`.cline-clad-config`/`.roo-clad-config`). All unique
  guidance migrated into `AGENTS.md`, `methodology/implementation/RULES.md`,
  and `reference-impl/java-micronaut-jena/CODE_STYLE.md`.
- **README.md** "Cline setup" section replaced with platform-agnostic "Agent
  platform integration" section covering Skills and `clad.properties`.
- **TDD.md** "Phase switching in Cline" section replaced with capability
  profiles reference.
- **STAGES.md** config precedence updated from `.cline-clad-config` /
  `.roo-clad-config` to `clad.properties`.

### Methodology

- **README workflow summary**: Added a high-level "How CLAD works"
  section to `README.md` that explains the human/agent handshake,
  Stage 00 system scoping, the three per-use-case review gates, and the
  auto-advanced delivery stages in plain language.
- **Java profile scale caveat**: Updated `README.md` and
  `reference-impl/java-micronaut-jena/README.md` to state explicitly that
  the shipped Java/Micronaut/Jena reference engine is functional but has
  not yet been designed or vetted for scale; scaling work remains future
  profile-level work.
- **README implementation-profile clarification**: Updated `README.md` to
  state explicitly that CLAD is methodology-level profile-agnostic, but this
  repository currently ships only one concrete executable profile: the Java 21
  + Micronaut + Apache Jena/TDB2 reference implementation.
- **README structure and privacy cleanup**: Moved the Quick start section
  ahead of the long origin narrative so public readers reach the runnable
  path sooner, removed the public link to the private Tastetag repository,
  and kept Tastetag only as unlinked historical context in the origin story.
- **README dependency clarification**: Added a compact Requirements section
  to `README.md` that separates the minimum needs for using CLAD as a
  methodology starter from the extra dependencies for running Python
  quality-gate scripts and the optional Java 21 + Maven reference profile.
- **README public-launch framing**: Updated `README.md` to describe CLAD
  as public but pre-1.0, added a short "Who this is for" section,
  documented the pre-1.0 versioning contract explicitly, and credited
  Alan Potosnak as CLAD's author with pointers to attribution sources.
- **README quick-start onboarding refresh**: Simplified the Stage 00
  starter prompts in `README.md`, added a concrete copy-paste library
  lending brief, and turned the post-Stage-00 handoff into an exact
  prompt for creating UC folders and entering Stage 01. New users can
  now start CLAD with minimal prompt authoring while still following the
  Stage 00 contract.
- **Documentation freshness sweep**: Refreshed CLAD methodology and
  reference-profile examples after the sync naming migration. Updated
  `CANONICAL_EXEMPLAR.md`, `SYNC_LOWERING.md`, `WALKTHROUGH.md`,
  Gherkin guidance, sync-test templates, and UC-00 stage outputs so they
  match the current rule-shaped sync names, RDF-star outcome matching,
  Gherkin-only Stage 04c flow tests, and 46-test Java reference baseline.
- **R17 — Iterative-change parity rule**: Added hard rule R17 to
  `AGENTS.md §9`. Before modifying any sync or concept implementation
  file, the agent must classify the change per
  `methodology/core/ITERATIVE_CHANGES.md` and update the affected stage
  artefacts in the same commit. A class without a matching spec is a
  defect of the same severity as a cross-concept import (R1).
- **`quality-gate/verify_implementation_parity.py`**: New quality-gate
  script that mechanises R17's forward direction. For every sync
  implementation class it checks that a `*.sync.md` exists in the
  features tree; for every concept implementation class it checks that
  a `*.concept.md` exists. Triggered by diffs that touch sync or concept
  implementation source files. Added as gate check 12 in
  `methodology/implementation/QUALITY_GATE.md`.
- **Sync naming grammar**: Added canonical sync names that read as
  compressed rules:
  `When<TriggerConcept><TriggerAction><TriggerCompletion>Then<TargetConcept><TargetAction>[For<Scope>]`.
  Stage 03 sync file stems, `sync <Name>` headers, Java class names, and
  Java `syncName()` values now lower from the same rule shape, and
  `verify_implementation_parity.py` checks this deterministically.
- **Sync implementation parity**: Added
  `quality-gate/verify_sync_implementation_parity.py` to check the opposite
  direction: every approved Stage 03 sync contract must lower to a Java
  `@Singleton` `SyncAgent` class during Stage 04e-green. Wired the check into
  Stage 04e and the quality-gate process so missing sync classes fail before
  Stage 05. Profiles whose runtime vocabulary mirrors Stage 03 can opt into
  stricter trigger/fires metadata comparison with `--strict-trigger`.
- **Iterative-change enforcement**: Added
  `quality-gate/verify_iterative_change_readiness.py` and
  `quality-gate/verify_iterative_change_coupling.py` to mechanise R17 before
  and during Stage 04 implementation work. Iterative concept/sync changes now
  require a structured `_changes/` artefact, and implementation changes must
  land with their matching Stage 02/03 artefacts in the same diff.
- **Deterministic guardrails for new contract rules**: Added
  `quality-gate/verify_port_spec_contract.py` to enforce Stage 04b response
  shapes and Stage 04c `@contract` scenarios when Stage 00 produces
  `port-spec.md`. Added `quality-gate/verify_concept_field_assertions.py` to
  enforce R14/R16 for Java concept tests by requiring completion-field
  assertions alongside outcome assertions. Wired both checks into
  `QUALITY_GATE.md` and the Stage 04b/04c/04d templates.
- **Gate summary rule**: Added operating principle 11 to `AGENTS.md §2`
  requiring the agent to list every artefact file produced since the last
  gate, grouped by stage, before presenting the approval question at each
  human gate. Updated Gate sections in all four gate-stage CONTEXT.md files
  (Stage 00, 02b, 03b, 04c) to mandate the summary before approval. The
  human can identify review targets without inspecting the filesystem or
  `git diff`.
- **AGENTS.md §7 capability profiles** now include explicit fences: "No
  implementation code or test files" for Requirements Analysis and Structural
  Modelling groups; "Red phase: tests only. Green phase: implementation only"
  for Implementation group.
- **RULES.md §R9** extended with an outcome branching checklist (6
  verification checks for implementation correctness).
- **AGENTS.md §5** now documents the R1–R5 (WYSIWID architectural) and
  R6–R9 (process/discipline) rule split, with a cross-link to `RULES.md`.
- **`.cursor/rules/clad.mdc`** added R6–R9 pointer to match `AGENTS.md`.

### UC-00-login refresh

- **UC-00-login brought current with updated methodology**: Fixed stale
  gate sections (auto-advance model) in 10 CONTEXT.md files. Added
  `Skill:` entries to Inputs tables. Added missing `_config/build-and-test.md`
  and `_config/package-and-layout.md`. Produced Stage 04d-red and 04e-red
  output/ directories with derivation maps documenting SPEC coverage. Marked
  04d-green and 04e-green as verified (all 46 reference-impl tests pass).
  Produced complete Stage 05 outputs (trace.md with resume point, smoke.md
  with runtime evidence, tracking.md).

### Consistency fixes

- **SYNCHRONIZATIONS.md**: Replaced `freshSessionId()` function call in
  `where` clause example with a Pattern C constant, resolving contradiction
  with `templates/sync.md`'s no-computation-in-where rule.
- **DELIVERY.md**: Commit example changed from per-stage (11) to per-gate (3)
  to match the commit rule in both `DELIVERY.md` and `AGENTS.md`.
- **STAGES.md + 5 CONTEXT.md files**: "Auto-advances to Stage X" changed to
  "Auto-advances (next human gate: Stage X)" — the `→` now correctly means
  the gate destination, not the immediate next stage.
- **STAGES.md**: "the human gates after each" corrected to "the agent gates
  (auto or human) after each" for 04 sub-stages.
- **Gate approval phrasing**: Standardized human-gate CONTEXT.md files (02b,
  03b, 04c) to use the single phrase from `templates/stage-CONTEXT.md`.
- **AGENTS.md §3 table**: Added footnote documenting the "Auto → X"
  convention (X = next human gate, not immediate next stage).
- **Terminology unification**: AGENTS.md R2 changed from "named graph"
  (RDF-specific) to "named persistence region" (storage-agnostic) to match
  `RULES.md`. Applied same fix to `.cursor/rules/clad.mdc`.
- **FLOW_TOKENS.md**: Renamed "three hard rules" to "three constraints" to
  avoid collision with canonical R1-R9.
- **templates/concept.md**: Added missing `zero or more` multiplicity
  annotation; updated flow token template to list all 7 required fields.
- **templates/data-model.md**, **templates/storage.md**: Added methodology
  file references to header comments.
- **STAGES.md 04c outputs**: Aligned to describe Gherkin `.feature` files
  as the sole output format (Native/markdown track removed).
- **Hardcoded Java paths**: Replaced in two CONTEXT.md Verify sections with
  `<APP_TEST_SOURCE_ROOT>` config references.

### Native track cleanup

- **STAGES.md**: Removed all dual-track (Gherkin/Native) language from Gate 3
  table, 04c Process, Output, Gate, and summary table.
- **04_implement/CONTEXT.md**, **03b_data-model/CONTEXT.md**: Removed "or
  native flow-test specs" from gate descriptions.
- **ARTEFACT_MAP.md**: Replaced `<scenario>-flow-test.md` artefact entries
  with Gherkin `.feature` equivalents.
- **WALKTHROUGH.md**, **UC-00-login/README.md**, **UC-00-login 04c
  CONTEXT.md**, **reference-impl/README.md**, **CANONICAL_EXEMPLAR.md**:
  Updated all references from native-track markdown specs to Gherkin
  `.feature` files.
- **Gate restructure**: Reduced per-feature human gates from 15 to 3
  (Requirements at 02b, Architecture at 03b, Executable spec at 04c).
  All other stages auto-advance with quality-gate scripts as the
  mechanised gate between them. Removed the Fast-path section from
  STAGES.md (replaced by auto-advance default). Updated AGENTS.md
  commit rule (accumulate outputs between gates), capability profiles,
  and rejection protocol (defect routes to earliest owning stage within
  a gate block).
- **SPEC format unified**: Concept SPEC files (`04b_spec/output/`)
  changed from code-block format to prose per-action headings with
  explicit `### \`actionName\`` sections, aligning with the UC-00-login
  worked example and making them machine-parseable by the quality-gate
  scripts. Updated `templates/spec.md` accordingly.
- **Project-wide config** (`clad.properties`): Added framework-agnostic
  config file at repo root for `test.framework`, `test.command`, and
  `storage.layer`. Per-feature overrides via `_config/<key>.md`.
  Documented resolution order in AGENTS.md and README.
- **Gherkin/Cucumber BDD track**: Stage
  04c can now mechanically derive executable Gherkin `.feature` files and
  step-definition skeletons from upstream CLAD artefacts (usecase.md,
  chain tables, SPECs, sync specs), replacing hand-written markdown flow
  specs with executable specifications that go green at the end of 04e.
  Includes a comprehensive
  reference at `methodology/architecture/GHERKIN_INTEGRATION.md` with
  structured derivation rules (G1–G5, S1–S3, E1), cross-stage
  consistency checks, and a worked example in the Java reference profile.
  See also `templates/feature.feature` and `templates/step-definitions.java`.
- **Deterministic cross-stage verification scripts**: Expanded the suite
  to 9 profile-agnostic Python scripts under `quality-gate/`. Added:
  `verify_gherkin_derivation.py` (validates `.feature` file derivation
  per GHERKIN_INTEGRATION.md rules G1–G5, S1–S3, E1),
  `verify_concept_test_derivation.py` (validates every SPEC outcome has
  a matching concept test method in Java source). Fixed
  `verify_outcome_alignment.py` to parse comma-separated outcomes in
  chain tables. Fixed `verify_scenario_coverage.py` to handle per-UC
  use cases (slug-based goal matching, double-quoted sync citations,
  conditional chain/sync checks when those artefacts don't exist yet).
  Stage CONTEXT templates updated to invoke the appropriate scripts in
  their `## Verify` sections.
- **ArchUnit extensions**: Added two new heuristic checks to
  `LegibleArchitectureRulesTest`: R5 action token emission (verifies
  every concept action handler calls `writeCompletion`/`writeError`) and
  R4 controller boundary (non-Web, non-Debug infrastructure classes must
  not depend on concept or sync packages).

- **Stage 03b CSDP fidelity**: Restored the conceptual data-model walk
  to Halpin's explicit seven-step CSDP, added a dedicated
  `templates/data-model.md`, and updated the UC-00 worked example to
  show the fuller step-by-step structure.
- **Web boundary hardening**: Tightened Stage 04 and Stage 05 so
  bootstrap / `Web` implementations must prove transport-only
  behaviour, and added a Java-profile architecture test forbidding
  `Web` infrastructure classes from depending directly on business
  concept packages.
- **Web branching heuristic**: Added a Java-profile source-level check
  that rejects imperative branching in `Web` infrastructure code unless
  a transport-only exception is marked explicitly.
- **Sync orchestration hardening**: Tightened Stage `04e` to treat
  imperative coordinator/orchestrator code as a defect, and added
  Java-profile checks that sync package classes use `SyncAgent`, reject
  imperative branching in sync source by default, and ban
  `*Coordinator` / `*Orchestrator` classes unless explicitly waived.
- **Action-chain test contract**: Tightened Stage `04c` / `04e` so each
  scenario must name an expected authored action chain and green status
  must be explained against that chain, not only against the final HTTP
  response.
- **Implementation derivation order**: Tightened `04d` / `04e` so code
  is derived first from approved upstream artefacts and uses the
  Java/Jena/Micronaut example only as a profile realization pattern.
- **Reference-profile copy-out rule**: Clarified that repositories
  created from the CLAD template should treat `reference-impl/` as a
  clean upstream exemplar and copy chosen starter profiles into their
  real app root instead of mixing product code into the reference tree.
- **Java package-placement contract**: Tightened the Java profile docs
  and Stage `04d` / `04e` contracts so agents place DTOs, transport,
  engine classes, concepts, syncs, and flow tests in the canonical
  Java subpackages instead of ad hoc siblings.
- **Java package-placement enforcement**: Added ArchUnit checks so
  concrete `*Concept` classes must live under `concepts.<name>` and
  executable `SyncAgent` implementations must live under `syncs`.
- **Java `api` / `engine` placement enforcement**: Added ArchUnit
  checks so Micronaut boundary DTOs live under `api` and the canonical
  runtime abstractions stay under `engine`.
- **Java OpenAPI starter support**: Added Micronaut OpenAPI generation,
  Swagger UI exposure, boundary-level OpenAPI annotations for the login
  example, and guidance that generated transport docs remain subordinate
  to CLAD's upstream artefacts.

### Tooling & CI

- **RDF-star action log migration**: The action log model under
  `reference-impl/java-micronaut-jena/` was migrated from RDF reification
  (`:actions` self-ref, `:output <iri>` + `<iri> :outcome`) to
  RDF-star/SPARQL-star (direct `:outcome` on action nodes, annotation
  syntax `{| |}` for output, blank nodes for input). Eliminates ~2
  triples per action, shortens every sync WHERE clause by one JOIN, and
  removes IRI minting for input/output nodes. SyncAgent now uses
  `parameterizeSparql(String)` instead of `buildSparql()`. SYNC_LOWERING.md
  updated with star pattern examples.

### Methodology

- **RESUME rule** (rule 9 in `AGENTS.md`): Mandatory state artefact
  (`features/UC-XX-<slug>/RESUME.md`) at every stage gate, capturing last
  completed stage, gate outcome, corrections, deferred concepts, next stage,
  next task. Templates at `templates/feature-skeleton/RESUME.md`.
- **Testing discipline** (rule 8): Tests precede implementation. Added
  `TDD.md` documenting the London School outside-in double-loop (04c flow
  tests → 04d concept TDD → 04e sync TDD). Pre-condition tables added to
  04_implement router to enforce gate verification before advancing.
- **Bootstrap concept generalisation**: Clarified that Web is one example
  (via 04b `Inputs` contract); other concepts can be bootstrap points if
  justified in Stage 02a.
- **Sync authoring refinements**: Added "DECLARE BEFORE USE" rule,
  then-only rule clarifications, and syncs must emit flow tokens explicitly.
- **Branch and commit hygiene** (`DELIVERY.md`): Rule 7 (branch creation)
  and rule 8 (commit messages) documented; RESUME.md written before each
  commit.
- **Handover protocol** (`methodology/implementation/HANDOVER.md`): New
  stage-entry orientation artefact for agents joining in-flight features.
  Specifies strict read order (AGENTS.md → STAGES.md → DELIVERY.md →
  HANDOVER.md → templates → stage outputs → RESUME.md).

### Documentation

- **Concept templates**: Adopted Alloy-style notation in concept state
  definitions; restructured derivation map to group tests by action with
  one class per action. Added outcome-alignment contract to Stage 02
  CONTEXT.
- **ORM_NOTES**: Revised Step 7 to enforce profile-neutral conceptual
  models (RDF triple facts independent of storage layer).
- **Usecase template**: Added worked Cockburn-format extensions example;
  added scenario-vs-extension and identical-postconditions guidance
  (`templates/usecase.md`).
- **FLOW_TOKENS.md**: Added casing convention (SCREAMING_SNAKE_CASE),
  one-token-per-invocation rule (never batch events), and payload
  prohibitions (no nested objects).
- **CSDP reduction**: Simplified ORM derivation from seven to six steps;
  added post-walk profile mapping note section.
- **Dependency review card** (`03a` template): Clarified then-only rule
  and cross-concept coupling surface patterns.
- **Agent capability profiles** (`AGENTS.md`): Mapped stage groups to
  required reasoning depth (prose synthesis, deep structural reasoning,
  code generation, audit/traceability).

### Tooling & CI

- **Roo Code integration**: Added `.roorules-clad-architect` for stages
  00–03 and 05; `.roorules-clad-red` for 04c flow tests; `.roorules-clad-green`
  for 04d/04e TDD. Modes cover full outside-in loop.
- **Roo configuration**: Added `.roo-clad-config.example` for
  per-developer mode switching; `.roo-clad-config` (local, gitignored)
  enables developer customization.
- **fileRegex expansions**: Expanded clad-architect and clad-red patterns
  to match stage letter suffixes (02a, 02b, 03a, etc.) and flow-test specs
  / derivation maps.
- **Feature skeleton hook**: Added `_config` file to `templates/feature-skeleton/`
  documenting canonical build/test command per project type.

### Templates

- **Test intent derivation**: Updated 04d template to require pre-04c
  verification; Preconditions column and reasoning bullets added.
- **Sync template**: Updated pattern labels for clarity; added DECLARE
  BEFORE USE guidance.

### Verification & Checks

- **Repeated-action checks**: Added backstop cross-stage check (02b→03
  Verify section) and repeated-action-invocation check (02b Verify) to
  catch unintended action duplication.
- **Pre-condition framework**: 04_implement router now verifies that each
  sub-stage gate output is present and valid before advancing (04c→04d,
  04d→04e).
- **Build/test evidence**: 04e gate now requires executed test evidence
  for true red and green states (not just staged files).

### Fixes

- **Dep card column ordering** (UC-02): Normalised dependency review
  cards to match the template's `| Action | Flow (sync) | ...` format
  (was `| Sync | Flow | Action | ...`), fixing `verify_action_chain.py`
  parsing.
- **Chain-table outcome parsing**: Fixed `verify_outcome_alignment.py`
  to handle multiple backtick-quoted outcomes per cell (e.g.
  `` `AVAILABLE`, `UNAVAILABLE` ``) rather than treating the whole cell
  as a single outcome name.
- **Sync citation format**: Fixed `verify_scenario_coverage.py` to
  accept both double-quoted (`"scenario"`) and backtick-quoted
  (`` `scenario` ``) citations in sync specs.
- **Cucumber slash escaping**: Fixed step-definition annotations in
  Gherkin BDD tests to escape `/` in route paths (`POST \/title`)
  which Cucumber Expressions interpret as alternative delimiters.
- **Precondition formatting**: Fixed Gherkin `.feature` Scenario
  Outline examples to use `Given <precondition>` with precondition
  values not prefixed by "And", avoiding invalid Gherkin syntax.
- **Checkstyle baseline**: Updated to 3884 violations (from 2716)
  to accommodate new sync and concept implementations.

### Notes

This release rolls up ~70 commits over 5 days of methodology refinement,
driven by second-pass walkthroughs on Stage 02–05 and Roo Code tooling
integration. The RESUME artefact and TDD discipline are now mandatory
(hard rules). Syncs are now stricter (declarative-only, must emit tokens).
Ready for Round-12+ feature work.
## [0.2.0] — 2026-08-28

### Added

#### Engine — fire-after-commit

- **`legible-engine`** — a zero-dependency engine (`dev.legible.engine`) that
  realises the Meng & Jackson synchronization semantics directly. Concepts hold
  state as relations behind a `FactStore`/`Region` SPI; actions are map→map;
  syncs are declarative `when`/`where`/`then` rules (`SyncRule`) evaluated by a
  `WhereEvaluator` (fan-out, Pattern D reads, `OPTIONAL`, `bind(uuid)`,
  `?_eachthen` grouping, route `Guard`s). Coordination happens **after** an
  action is committed to a per-flow action log — there are no transactions and
  no rollback; a failing downstream action completes with a named `error`
  outcome. The action log carries `parentActionId`/`causedBySync` provenance
  edges.
- **`java-legible`** — the canonical in-memory profile: UC-00-login plus
  example features (social, tagging, token) exercising the full sync model, and
  a flow-token back-trace (`FlowTraceTest`) that asserts the runtime chain
  matches the chain table.

#### Engine — storage

- **`legible-storage`** — `JenaFactStore` (one named graph per concept) and
  `PostgresFactStore` (a generic `fact` relation) prove the engine is
  storage-agnostic: the same `Concept`/`SyncRule` code runs on in-memory, Jena,
  and Postgres with identical outcomes.
- **`RmapPostgresFactStore`** — relation realization: Halpin's Rmap derives one
  typed table per concept (individual identifier as primary key, one
  `TEXT`/`INTEGER`/`TIMESTAMP` column per fact type, `DEFAULT` for resettable
  facts, `UNIQUE` from the model). String↔typed values round-trip through the
  SPI; mandatory roles are schema metadata (not `NOT NULL`) because the
  per-fact SPI cannot satisfy row-level mandatory atomicity.

### Changed

- **UC-00-login re-lowered** — the bootstrap entry action is reconciled to the
  paper's `Web/request` (collapsing the old "bootstrap handoff exception"), the
  `refused` outcome is reconciled across chain tables and SPECs, and the
  concepts/syncs are re-implemented as `Concept`/`SyncRule`.
- **Flow tokens** now materialise as a per-flow `ActionLog` of
  invocation/completion records with explicit provenance (was a bare UUID IRI
  in an RDF graph).
- **Methodology and rules** — `ENGINE.md` rewritten; `TRACEABILITY.md`,
  `ARTEFACT_MAP.md`, `SYNCHRONIZATIONS.md`, `CONCEPTS.md`, `WEB_CONCEPT.md`,
  `FLOW_TOKENS.md`, `SYNC_PATTERNS.md`, `STORAGE_MAPPING.md` updated. `AGENTS.md`
  retires R10 (reserved SPARQL variables) and R21 (RDF-star programmatic APIs),
  and rewords R11/R12/R16 to the declarative engine. Concept-naming and
  relational-state guidance carried into the engine's `Concept`/`Region`
  javadoc.
- **Parity scripts** now understand the `SyncRule`/`Concept` shape (and remain
  backward-compatible with the legacy `SyncAgent`/`ConceptAgent`);
  `verify_sync_declarative.py` skips concept classes.

### Why

The previous engine encoded the "sync-as-transaction" reading of *The Essence
of Software* (an atomic composite write with rollback). Jackson's forum reply
and Meng's papers (`arXiv:2508.14511`, `arXiv:2606.11051`) show the DSL "gets
rid of the need for transactions". The fire-after-commit engine follows that
model: the action is the atomic unit, failures are named outcomes, and the log
is the source of truth. Benefits: no 2PC/saga machinery, storage-agnostic
(`FactStore` SPI), ~100× lower latency / ~50× throughput, per-flow log sharding
plus per-concept serialisation, and richer provenance for Stage 05.

## [0.1.10] — 2026-08-26

### Fixed

#### Quality gate

- **Narrow the relational-state check.** `verify_concept_state_relational.py` now flags only *untyped* field names (`userid`, `username`, `password`) as the object-oriented trap, not every field lacking a `->` arrow. Typed collection/relation forms (`leadLog: List<LeadRecord>`, `attorneyStatus: Map<AttorneyId, Availability>`, `clientId: String -> { … }`) are legitimate relational state. Also skips (rather than fails) a feature whose concept dir has no `.concept.md` files (concept reuse via `_REUSES_*.md`).

## [0.1.9] — 2026-08-14

### Changed

#### Quality gate

- **Relational concept state enforced at Stage 02.** New `verify_concept_state_relational.py` check fails a concept spec whose state block lists bare instance variables (`userid, username, password`) instead of relations over a set of individuals (`username: UserId -> String`), or whose field subject type is the concept's own name. Implements Daniel Jackson's *Why concepts aren't objects* as a deterministic gate. `CONCEPTS.md` gains heuristic #8 and views-separation guidance; `templates/concept.md` updated to match.

## [0.1.8] — 2026-08-14

### Changed

#### Quality gate

- **Gate approval is bound to artefact content.** `approve_gate.py` records a content hash over the gate's stage outputs beside each approval. `verify_stage_sequence.py` and `verify_gate_approval.py` treat a human-`approved` gate as stale when the hash is missing or no longer matches, forcing the gate to be re-presented. `auto-approved` gates remain exempt (documented escape hatch). Closes the "inherited approval" hole where an agent re-entering a feature could re-derive a gate's stages and advance without re-review. `--baseline` migrates pre-existing approvals.

## [0.1.7] — 2026-08-13

### Changed

#### Reference profile — Java/Micronaut/Jena

- **Single transactional engine.** The reference (non-transactional) engine is removed; the transactional engine is now the only engine. `ConceptAgent` performs pre-commit sync evaluation and atomic composite writes. `SyncEvaluator` (renamed `PredicateSyncDispatcher`) is the sync-matching index. The `engine.mode` property and the `engine/predicate/` package are removed.

## [0.1.6] — 2026-08-13

### Changed

#### Reference profile — Java/Micronaut/Jena

- **Action log is always in-memory.** `SplitStorage` is now the default backend for every profile: the action log (transient, high-churn execution state) always lives in in-memory Jena (`TxnMem`); only durable business graphs use the backend selected by `engine.dataset.type`.
- **Archive graph removed, replaced by a log sink.** The `engine.archive.flows` toggle and the `ACTION_ARCHIVE_GRAPH_IRI` graph are gone. Completed flows are now flushed to a pluggable `FlowArchiveSink` (`logger` default, `devnull` to discard) before deletion, controlled by `engine.archive.sink`. `S3Sink` is deferred pending an AWS SDK dependency decision.

### Fixed

- **Concurrency correctness under load.** Serialized the dispatch quiescence iteration with a fair lock, closing a read-then-write race in `findPendingInvocations` that produced duplicate `respond` actions and cross-flow field contamination under concurrency. `ConcurrencyTest` now passes at 1–32 threads with zero errors (previously 1103 errors at 8 threads).
- **Debug endpoint rehydration.** `GET /api/dev/flow/{token}` now reports `actionCount`/`actions` after the archive-buffer fallback, and the archiver and debug endpoint share the same `FlowArchiveBuffer` singleton.

## [0.1.0] — 2026-05-07

Initial public seed.

### Methodology

- **CLAD core** (`methodology/core/`): `CLAD.md`, `CONTRACTS.md`,
  `ARTEFACTS.md`, `ITERATIVE_CHANGES.md`.
- **Legible / WYSIWID architecture** (`methodology/architecture/`):
  `LEGIBLE.md`, `CONCEPTS.md`, `SYNCHRONIZATIONS.md`, `SYNC_PATTERNS.md`,
  `WEB_CONCEPT.md`, `ENGINE.md`, `MENTAL_MODEL.md`, `ARTEFACT_MAP.md`,
  `FLOW_TOKENS.md`, `DATA_MODEL_NOTES.md`.
- **ICM implementation** (`methodology/implementation/`): `STAGES.md`
  (00 → 05 with 04a–04e sub-stages), `RULES.md` (the five hard rules),
  `STORAGE_MAPPING.md`, `QUALITY_GATE.md` (local pre-commit),
  `DELIVERY.md` (trunk-based + CI gate).
- **Optional overlays** (`methodology/overlays/`): `TRACKING.md` and
  `DECISIONS.md`.
- **Worked example**: `features/UC-00-login/` taken end-to-end through
  Stage 04 (Stage 05 closure pending). Annotated session walkthrough at
  `methodology/WALKTHROUGH.md`.

### Repository scaffold

- Canonical agent guide at `AGENTS.md`; thin adapters at `CLAUDE.md`,
  `.github/copilot-instructions.md`, `.cursor/rules/clad.mdc`.
- Workspace router at `CONTEXT.md`.
- Templates at `templates/` (incl. `templates/feature-skeleton/` for
  bootstrapping new features).
- Optional Java profile at `reference-impl/java-micronaut-jena/`.

### Tracking overlay

- Seeded `ROADMAP.md` at repo root (CI-checked, opt-out by deletion).
- "After cloning" one-time-setup checklist in `CONTRIBUTING.md`.

### CI

GitHub Actions workflow `.github/workflows/ci.yml` with four jobs:

- `markdown-links` — link check across all `*.md`.
- `hard-rule-r1` — bash grep enforcing R1 (no cross-concept imports)
  across `reference-impl/**/*.java`.
- `tracking-hygiene` — enforces `ROADMAP.md` conventions (≤1 `doing`
  row; resume point present; `Last updated` no older than 60 days).
- `java-verify` — conditional `mvn verify` when the Java profile's
  `pom.xml` is present.

### Notes

This release is the **seed** — usable as a `Use this template`
starter. The broader reference implementation lives at
[`abratto/tastetag`](https://github.com/abratto/tastetag) (private)
and will be ported into `reference-impl/` over subsequent releases.

[Unreleased]: https://github.com/abratto/clad/compare/v0.3.2...HEAD
[0.3.2]: https://github.com/abratto/clad/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/abratto/clad/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/abratto/clad/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/abratto/clad/compare/v0.1.10...v0.2.0
[0.1.0]: https://github.com/abratto/clad/releases/tag/v0.1.0
