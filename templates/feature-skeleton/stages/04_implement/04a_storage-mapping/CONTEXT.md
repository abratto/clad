# Stage 04a — Storage mapping (optional)

## Pre-condition

`advance.py` enforces stage order and upstream gate approval before this
stage runs — see `STAGES.md` §"Stage lifecycle (standard)". Do not start
until it has printed this stage as `NEXT STAGE`.

## Why this stage exists

For profiles with a persistent store, this is where each concept's
approved conceptual data model becomes a **profile-specific storage
mapping** in its own named region (hard rule R2 — no concept reads
another's region directly). This stage no longer decides the fact model;
it only realizes the approved one in RDF, SQL, document storage, or an
equivalent profile mechanism.

> **Completed example.** A worked instance of this stage's output is at
> [`../../../../../examples/UC-00-login/stages/04_implement/04a_storage-mapping/output/`](../../../../../examples/UC-00-login/stages/04_implement/04a_storage-mapping/output/) — read it if useful; it is illustrative, not a template.

**Feeds:**

- `<Name>.storage.md` → 04d (the test fixture builds against this mapping), and the runtime data layer in the profile.
- `_NOT_APPLICABLE.md` → a record that this stage was consciously skipped (e.g. for an in-memory profile).

**Agent stance for this stage:** if a required fact is missing from the
approved data model, do not add it here "to make the storage work" — go
back to Stage 03b and repair the conceptual model first.

## Inputs

| Path | Layer | Section/Scope | Why |
|---|---|---|---|
| `../../03b_data-model/output/` | 4 | Full file | Approved conceptual data models |
| `../../../_config/package-and-layout.md` | 3 | Full file | Canonical package/source-root settings for this feature |
| Skill: `clad-storage-mapping` | 3 | Full file | Storage mapping reference (see .agents/skills/ directory) |
| `../../../../../methodology/implementation/RULES.md` | 3 | §"R2. One named persistence region per concept" | Hard rule R2 |
| `../../../../../methodology/implementation/STORAGE_MAPPING.md` | 3 | Full file | Profile mapping procedure |
| `../../../../../templates/storage.md` | 3 | Full file | Default storage-mapping output shape |
| Profile reference docs (e.g. `reference-impl/<profile>/README.md`) | 3 | Full file | Storage conventions |

## Process

If the chosen profile uses a relational/RDF/document store, map each
approved conceptual data model into the selected profile's storage
primitives by following `STORAGE_MAPPING.md` — one named region per
concept (R2). Otherwise write `_NOT_APPLICABLE.md` explaining why and
skip.

For a relational profile, do **not** hand-write SQL. Generate it from the
approved Stage 03b model:

```
./clad rmap --write <profile>/src/main/resources/db/migration/V<n>__<name>_rmap.sql
./clad rmap --check <same path>
```

The same command emits the runtime descriptor when given
`--json <feature>/_generated/rmap-schema.json`. `Rmap` is the single derivation
implementation; the LLM reviews the conceptual model, not the SQL.

Record the committed paths in `_config/rmap.migration.md` and
`_config/rmap.descriptor.md` (or the repo-root `rmap.migration` /
`rmap.descriptor`). Stage 04a's generated checks then fail when either file is
stale.

For review, run `./clad rmap --review`. It prints generated object-type,
fact-type, constraint, subtype, and relational-realization tables from the same
conceptual block — review that, not the SQL.

Every storage field, property, or region-level structure must trace 1:1
to an approved fact or constraint in `../../03b_data-model/output/`. Do
not add helper fields, indexes-as-design, lifecycle concepts, or
commentary that is not present upstream.

For RDF / named-graph profiles, the `.storage.md` output must name:

- the concept's graph URI
- the subject-IRI rule for each entity type
- the literal/datatype rule for each value type
- the predicate used for each approved fact type
- whether each approved constraint is enforced by SHACL, code/tests, or
  explicitly not enforced in the storage layer

Do not treat `rdfs:domain`, `rdfs:range`, or OWL axioms as required
outputs unless the selected profile explicitly carries ontology
metadata. They are optional metadata, not the default storage contract.

Before writing any implementation-adjacent artefact, read
`../../../_config/package-and-layout.md` and confirm this feature's
`APP_PACKAGE_ROOT` and `APP_SOURCE_ROOT`. Treat reference-profile
package names as examples only.


## Progress checklist

- [ ] CSDP facts mapped to profile-specific storage
- [ ] One named region per concept (R2)
- [ ] Storage mapping consistent with data model
- [ ] Self-audit: `./clad verify` passes
## Outputs

- `output/<Name>.storage.md` per concept — the profile-specific storage
  realization of the approved conceptual data model. **or**
- `output/_NOT_APPLICABLE.md` if the profile does not use a persistent store

## Verify

### Automated checks

Run the following before requesting the human gate:

```
python3 ../../../../../quality-gate/verify_profile_paths.py \
  --feature ../../../
quality-gate/verify_relational_mapping.py \
  --storage-dir output
python3 ../../../../../quality-gate/rmap.py \
  --feature ../../../ --check <rmap.migration>
python3 ../../../../../quality-gate/verify_rmap_descriptor.py \
  --feature ../../../ --descriptor <rmap.descriptor>
python3 ../../../../../quality-gate/verify_rmap_companion_fresh.py \
  --feature ../../../
```

- **rmap.py:** the configured migration is current for the approved 03b
  model. It runs only for a persistent relational profile; a generated Rmap
  makes this stage a no-op with nothing to author.
- **verify_rmap_companion_fresh.py:** the canonical data-model companion this
  migration is generated from is not stale. Aggregate Rmap treats the corpus as
  authoritative, so if this feature re-derived its 03b model but has not
  refreshed `features/_system/concepts/<Name>.data-model.md`, the migration
  would be silently generated from the old model. Run
  `./clad promote-concepts <feature> --companions-only` to refresh it.
- **verify_rmap_descriptor.py:** the runtime descriptor matches the same
  model, so the SQL and the in-process schema cannot drift apart.
- **verify_relational_mapping.py:** for relational profiles, the mapping
  honours Rmap (no foreign key crosses a concept boundary). Skips when
  the profile is not relational or `_NOT_APPLICABLE.md` is used. It is the
  manifest check for this stage — either the per-concept `.storage.md` files
  or a single `_NOT_APPLICABLE.md` — so there is no separate
  `verify_file_manifest.py` invocation.
- **verify_profile_paths.py:** the effective `test.source.root` /
  `concept.impl.dir` / `sync.impl.dir` resolve inside this feature's declared
  `_config/package-and-layout.md` roots, and that file is **no longer `TBD`**.
  This runs at 04a, not only at 04c, so a feature cannot advance into
  implementation while its layout is still a template — a TBD layout silently
  makes every later path check audit the seed's tree instead of this app's.

### Semantic checks (human)

- Each concept's storage mapping lives in exactly one named region.
- No region is shared across concepts.
- Every mapped fact or constraint in a `.storage.md` file traces back to
  an approved `.data-model.md` file.
- No new fact type, status, default, or region structure is introduced
  during mapping.
- For RDF mappings, entity IRIs, literal typing, predicate choice, and
  constraint-enforcement surface are all stated explicitly.
- Package/source-root decisions used by later implementation stages are
  sourced from `../../../_config/package-and-layout.md`, not inferred from
  `reference-impl/` paths.
- When the profile needs no storage mapping, `output/_NOT_APPLICABLE.md` is
  not a bare placeholder: it names the profile and the feature's business
  concepts and records that one runtime region per concept (R2) remains the
  contract (this note has no structural validator, so its content is the
  review surface).

## Gate

Auto-advances (next human gate: Stage 04c). The `verify_relational_mapping.py`,
`verify_profile_paths.py`, `rmap.py`, and `verify_rmap_descriptor.py` scripts
must pass before advancing.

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
