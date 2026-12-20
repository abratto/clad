# Maintenance change — `concept-entity-reference-schemes`

- **Rulebook:** `methodology/core/ITERATIVE_CHANGES.md`
- **Change class:** `platform`
- **Status:** `closed`
- **Affected profile(s):** `all profiles`
- **Feature-contract impact:** `preserved`
- **Design gate:** `approved`
- **Evidence gate:** `approved`
- **Change summary:** Add an optional `entity <Name>` concept-header directive so Stage 03b can model a conceptual entity (`Account`, `TasteProfile`) with its reference scheme while the concept `## State` stays identifier-subjected.

## Mechanism

- `quality-gate/artifact_parsers.py#parse_concept_text` reads the optional `entity <Name>` line into `ConceptSpec.entity`.
- `quality-gate/generate_data_model.py#_subject_map` maps the single state subject type to the declared entity; `_machine_model_block` emits `object-type <Entity> identified-by <OriginalIdType>` and facts over `<Entity>`.
- `quality-gate/verify_data_model.py#check_machine_model_fidelity` compares against the same generated form, so the machine block and the approved state remain in lockstep.

## Contract impact

| Invariant | Status | Evidence or re-entry |
|---|---|---|
| Action outcomes and response contracts | preserved | No action or outcome change; only conceptual entity naming. |
| Action ordering and sync deduplication | preserved | No sync change. |
| Flow-token lineage | preserved | No runtime or flow-token change. |
| Storage/retention semantics | preserved | Table/PK names may be re-derived (`account`, `taste_profile`) from the clean model; persistence behavior unchanged. |

## Impact matrix

| Surface | Touched? | How |
|---|---|---|
| Engine or profile contract documentation | yes | `CONCEPTS.md`, `DATA_MODEL_NOTES.md`, `templates/concept.md` document the optional directive. |
| Profile configuration or deployment files | no | No configuration change. |
| Engine/runtime implementation | no | Quality-gate Python only. |
| Profile tests | yes | `quality-gate/tests/test_entity_reference_schemes.py` added. |
| UC artefact chain | no | Downstream features may re-enter 03b/04a to adopt the cleaner names. |

## Test matrix

| Invariant | Test level | Command or test | Status | Evidence |
|---|---|---|---|---|
| `entity` names the object type and reference scheme | unit | `test_entity_reference_schemes.EntityReferenceSchemeTests.test_entity_directive_names_the_object_type` | pass | 2026-11-19. |
| Entity mapping keeps machine-model fidelity | unit | `test_entity_reference_schemes.EntityReferenceSchemeTests.test_entity_directive_keeps_machine_model_fidelity` | pass | 2026-11-19. |
| Existing generator/gate tests remain green | regression | `python3 -m unittest quality-gate.tests.test_generators quality-gate.tests.test_gate_false_green_and_parity quality-gate.tests.test_parser_regressions` | pass | 2026-11-19. |
| Full quality-gate suite | integration | `python3 -m unittest discover -s quality-gate/tests -p 'test_*.py'` | pass | 2026-11-19. |
| Artefact pipeline intact | integration | `python3 quality-gate/verify_artefacts.py` | pass | 2026-11-19. |

## Gates

### Design gate

Approved in-conversation: add an optional `entity <Name>` directive and map it
in Stage 03b without changing the concept-state subject rule.

### Evidence gate

Approved after the regression tests and canonical gate suite passed.

## Notes

- Backwards-compatible: a concept without `entity` generates exactly as before.
- A multi-subject concept is not auto-mapped; it needs an explicit mapping or
  keeps the identifier-named form.
- Rollback: revert the parser/generator/docs/test changes; no feature artefact
  is rewritten by the rollback.
