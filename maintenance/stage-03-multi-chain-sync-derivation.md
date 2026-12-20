# Maintenance change — `stage-03-multi-chain-sync-derivation`

- **Rulebook:** `methodology/core/ITERATIVE_CHANGES.md`
- **Change class:** `platform`
- **Status:** `closed`
- **Affected profile(s):** `all profiles`
- **Feature-contract impact:** `preserved`
- **Design gate:** `approved`
- **Evidence gate:** `approved`
- **Change summary:** Make Stage 03 derivation route-aware and make the Sync Contract Matrix checker resolve row ids against the cited per-scenario chain, so multi-scenario features no longer drop route-scoped carriers or fail on overlapping row numbers.

## Mechanism

- Route/method scope is part of a generated sync's identity: `quality-gate/generate_syncs.py#edge_identity`. Two chains sharing the same trigger completion and target action but pinned to different flow roots are two carriers, not one.
- Matrix row lookup is per-scenario: `quality-gate/verify_sync_matrix.py#_chain_rows` returns `{scenario: {row_id: ...}}`, `_sync_scenario` reads the sync's `Cites` scenario, and `_resolve_row` prefers the cited chain with a unique-match fallback.

## Contract impact

| Invariant | Status | Evidence or re-entry |
|---|---|---|
| Action outcomes and response contracts | preserved | No feature artefact or runtime contract changes; only derivation and checking. |
| Action ordering and sync deduplication | preserved | Route-scoped edges are now distinct; same-route/same-edge dedup is unchanged. |
| Flow-token lineage | preserved | No engine, sync runtime, or flow-token change. |
| Storage/retention semantics | n/a | No storage or profile change. |

## Impact matrix

| Surface | Touched? | How |
|---|---|---|
| Engine or profile contract documentation | no | No methodology or profile contract change. |
| Profile configuration or deployment files | no | No configuration or deployment change. |
| Engine/runtime implementation | no | Quality-gate Python only. |
| Profile tests | yes | New regression tests in `quality-gate/tests/test_stage03_multi_chain.py`. |
| UC artefact chain | no | No feature artefact is rewritten; downstream features can now derive correctly. |

## Test matrix

| Invariant | Test level | Command or test | Status | Evidence |
|---|---|---|---|---|
| Route is part of edge identity | unit | `test_stage03_multi_chain.EdgeIdentityTests` | pass | 3 tests passed (2026-11-18). |
| Same route still deduplicates | unit | `test_stage03_multi_chain.EdgeIdentityTests.test_same_route_still_deduplicates` | pass | Passed (2026-11-18). |
| Bootstrap route is part of edge identity | unit | `test_stage03_multi_chain.EdgeIdentityTests.test_bootstrap_route_is_part_of_edge_identity` | pass | Passed (2026-11-18). |
| Overlapping row ids resolve per cited scenario | regression | `test_stage03_multi_chain.MatrixScenarioResolutionTests` | pass | Two syncs citing register/verify with overlapping row 3 passed (2026-11-18). |
| Existing generator behaviour is unchanged | regression | `python3 -m unittest quality-gate.tests.test_generators` | pass | 16 tests passed (2026-11-18). |
| Existing false-green/parity coverage is unchanged | regression | `python3 -m unittest quality-gate.tests.test_gate_false_green_and_parity` | pass | 18 tests passed (2026-11-18). |
| Parser regressions remain green | regression | `python3 -m unittest quality-gate.tests.test_parser_regressions` | pass | 9 tests passed (2026-11-18). |
| Full quality-gate suite | integration | `python3 -m unittest discover -s quality-gate/tests -p 'test_*.py'` | pass | Exit 0 (2026-11-18). |
| Artefact pipeline intact | integration | `python3 quality-gate/verify_artefacts.py` | pass | Pipeline intact (one pre-existing unreleased-CHANGELOG warning) (2026-11-18). |

## Gates

### Design gate

Approved: make the generator route-aware and the matrix checker scenario-aware,
with no change to feature artefacts or runtime behaviour.

### Evidence gate

Approved: regression tests and the canonical gate suite pass.

## Notes

- Backwards-compatible: syncs without a `Cites` scenario use a unique
  cross-scenario row match; ambiguous row ids no longer produce a false pass or
  a false failure.
- Rollback: revert the two gate scripts and the regression test; no feature
  artefacts are involved.
