#!/usr/bin/env python3
"""
generate_data_model.py — deterministic Stage 03b conceptual-data-model skeleton.

The CSDP is judgement-laden, so this generator does NOT solve it. It emits the
full seven-step structure and auto-fills the parts that ARE mechanical from the
concept `## State` annotations:

  * Step 2 Object types — Entity types from each relation's SubjectType, Value
    types from each relation's value type.
  * Step 2 Fact types — one per `field` relation.
  * Step 4/5 uniqueness + mandatory roles — auto-derived only when the state
    line carries a `-- mandatory` / `-- optional` / `-- unique` annotation;
    otherwise the subsection is left as a `<TODO: judgment>` marker.

Steps 1 (familiar examples), 3 (combination/arithmetic derivations), 6
(value/set/subtype constraints), and 7 (final checks) are genuine judgement and
are always emitted as TODO skeleton — never guessed.

The output satisfies verify_data_model.py by construction (all headings +
subsections present, no storage leakage, no cross-concept entity names).

Usage:
  python3 generate_data_model.py --feature <features/UC-XX-slug> [--write]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from typing import Dict, List, Optional

import artifact_parsers as ap
import clad_stages as cs


def _is_mandatory(r: ap.StateRelation) -> bool:
    return ap.role_flags(r.multiplicity)[0] is True


def _subject_map(concept: ap.ConceptSpec, rels) -> Dict[str, str]:
    """Map the concept's state subject type to its declared entity name.

    `entity <Name>` in the concept header says the concept's individuals are
    named entities (e.g. `Account`) rather than bare identifier types (e.g.
    `AccountId`). The state remains identifier-subjected (CONCEPTS.md), but the
    conceptual data model should expose the entity and its reference scheme.
    Only a single simple subject type is mapped; a multi-subject concept needs
    a more explicit mapping and is left unchanged.
    """
    if not concept.entity:
        return {}
    subjects = {r.subject_type.strip() for r in rels
                if r.subject_type and not r.subject_type.startswith("(")}
    if len(subjects) != 1:
        return {}
    return {next(iter(subjects)): concept.entity}


def _mapped_subject(subject: str, subject_map: Dict[str, str]) -> str:
    subject = subject.strip()
    if subject.startswith("(") and subject.endswith(")"):
        parts = [p.strip() for p in subject[1:-1].split(",")]
        return "(" + ", ".join(subject_map.get(p, p) for p in parts) + ")"
    return subject_map.get(subject, subject)


def _mapped_fact(line: str, subject_map: Dict[str, str]) -> str:
    m = re.match(r"^(\w+)\s*:\s*(.+?)\s*->\s*(.*)$", line)
    if not m:
        return line
    subject = _mapped_subject(m.group(2).strip(), subject_map)
    return f"{m.group(1)}: {subject} -> {m.group(3)}"


def render(concept: ap.ConceptSpec) -> str:
    rels = ap.parse_state_relations(concept.state_lines)
    name = concept.name
    subject_map = _subject_map(concept, rels)

    if not rels:
        return _render_stateless(name)

    entity_types = sorted({_mapped_subject(r.subject_type, subject_map)
                           for r in rels if r.subject_type})
    value_types = sorted({r.value_type for r in rels if r.value_type})
    fact_types = [r.field for r in rels]
    unique_rels = [r.field for r in rels if r.unique]
    mandatory_rels = [r.field for r in rels if _is_mandatory(r)]
    optional_rels = [r.field for r in rels
                     if ap.role_flags(r.multiplicity)[0] is False]
    value_mandatory_rels = [r.field for r in rels
                            if ap.role_flags(r.multiplicity)[1] is True]
    annotated = any(r.multiplicity for r in rels)
    unique_groups = [line.strip() for line in concept.state_lines
                     if re.match(r"^unique\s*\(", line.strip())]
    disjoint_lines = [line.strip() for line in concept.state_lines
                      if re.match(r"^disjoint\s*\(", line.strip())]
    exhaustive_lines = [line.strip() for line in concept.state_lines
                        if re.match(r"^exhaustive\s*\(", line.strip())]
    discriminator_lines = [line.strip() for line in concept.state_lines
                           if "discriminator" in line]

    L: List[str] = []
    add = L.append

    add(_snapshot_header(name))
    add(f"# {name} — conceptual data model")
    add("")
    add("## Step 1 — Familiar examples and elementary facts")
    add("")
    add("### Familiar examples")
    add("")
    add("- <TODO: judgment — example sentence from the approved state section>")
    add("")
    add("### Elementary facts")
    add("")
    for r in rels:
        add(f"- <TODO: judgment — elementary fact for `{r.field}`>")
    add("")
    add("### Step 1 quality checks")
    add("")
    add("- <TODO: judgment — object identification check>")
    add("- <TODO: judgment — split/recombine check>")
    add("")
    add("## Step 2 — Draft fact model and population check")
    add("")
    add("### Object types")
    add("")
    for e in entity_types:
        add(f"- Entity: `{e}`")
    for v in value_types:
        if v not in entity_types:
            add(f"- Value: `{v}`")
    add("")
    add("### Fact types")
    add("")
    for f in fact_types:
        add(f"- `{f}`")
    add("")
    add("### Population check")
    add("")
    add("- <TODO: judgment — at least one example populates each fact type>")
    add("")
    add("## Step 3 — Combination and arithmetic derivation checks")
    add("")
    add("### Entity-type combination check")
    add("")
    add("- <TODO: judgment — combined entity types, or `None`>")
    add("")
    add("### Arithmetic derivations")
    add("")
    add("- <TODO: judgment — derivable quantity/count, or `None`>")
    add("")
    add("## Step 4 — Uniqueness constraints and arity checks")
    add("")
    add("### Uniqueness constraints")
    add("")
    if annotated or unique_groups:
        for f in unique_rels:
            add(f"- `{f}` is unique")
        for line in unique_groups:
            add(f"- `{line}`")
        if not unique_rels and not unique_groups:
            add("- None")
    else:
        add("- <TODO: judgment — no state `-- unique` annotation; cannot auto-derive>")
    add("")
    add("### Arity checks")
    add("")
    add("- <TODO: judgment — arity of each fact type>")
    add("")
    add("## Step 5 — Mandatory roles and logical derivations")
    add("")
    add("### Mandatory role constraints")
    add("")
    if annotated:
        for f in mandatory_rels:
            add(f"- subject role of `{f}` is mandatory")
        for f in optional_rels:
            add(f"- subject role of `{f}` is optional")
        for f in value_mandatory_rels:
            add(f"- value role of `{f}` is mandatory")
    else:
        add("- <TODO: judgment — no `-- mandatory`/`-- optional` annotation; cannot auto-derive>")
    add("")
    add("### Logical derivations")
    add("")
    add("- <TODO: judgment — logical derivation rule, or `None`>")
    add("")
    add("## Step 6 — Value, set comparison, and subtype constraints")
    add("")
    add("### Value constraints")
    add("")
    add("- <TODO: judgment — value constraint, or `None`>")
    add("")
    add("### Set comparison constraints")
    add("")
    add("- <TODO: judgment — subset/equality/exclusion constraint, or `None`>")
    add("")
    add("### Subtype constraints")
    add("")
    for line in disjoint_lines + exhaustive_lines + discriminator_lines:
        add(f"- `{line}`")
    if not (disjoint_lines or exhaustive_lines or discriminator_lines):
        add("- <TODO: judgment — subtype constraint, or `None`>")
    add("")
    add("## Step 7 — Other constraints and final checks")
    add("")
    add("### Other constraints")
    add("")
    add("- <TODO: judgment — other constraint, or `None`>")
    add("")
    add("### Final checks")
    add("")
    add("- <TODO: judgment — consistency with approved concept state>")
    add("- <TODO: judgment — redundancy or completeness note>")
    add("")
    add("## Conceptual model")
    add("")
    add("<!-- CSDP-aligned fact/constraint block consumed by Rmap. Generated from")
    add("     the concept `## State`; keep it a faithful transcription of Steps")
    add("     2/4/5. See DATA_MODEL_NOTES.md §\"The conceptual model block\". -->")
    add("")
    add("```")
    for line in _machine_model_block(name, rels, concept.state_lines,
                                     subject_map):
        add(line)
    add("```")
    add("")
    add("## Modeling Notes")
    add("")
    add("- <TODO: judgment — non-obvious modeling decision, or `No notable decisions.`>")

    return "\n".join(L)


def _model_entity_types(rels) -> List[str]:
    """Distinct object types a fact subject ranges over.

    A compound subject (`(A, B)`) contributes each component; a simple subject
    contributes its type. Value types (the `->` targets) are not object types.
    """
    out: List[str] = []
    for r in rels:
        subject = r.subject_type.strip()
        parts = [p.strip() for p in subject.strip("()").split(",")] if subject.startswith("(") else [subject]
        for p in parts:
            if p and p not in out:
                out.append(p)
    return out


def _machine_model_block(name: str, rels, state_lines: List[str],
                         subject_map: Optional[Dict[str, str]] = None) -> List[str]:
    """The CSDP-aligned conceptual model consumed by Rmap.

    Object types are declared with their reference scheme (the first relation
    whose subject is that type identifies it). Every `## State` relation line is
    copied verbatim as a `fact` line — the two grammars are identical — and
    subtype / independent declarations carry over unchanged.
    """
    subject_map = subject_map or {}
    L: List[str] = []
    # Subtype relations: a subtype has no reference scheme of its own — it
    # inherits the root supertype's, transitively (ORM: `isA` is transitive).
    supertype_of: Dict[str, str] = {}
    for raw in state_lines:
        m = re.match(r"^(\w+)\s+is a\s+(\w+)", raw.strip())
        if m:
            supertype_of[m.group(1)] = m.group(2)

    def _root_entity(etype: str) -> str:
        current, seen = etype, set()
        while current in supertype_of and current not in seen:
            seen.add(current)
            current = supertype_of[current]
        return current

    def _identifying_type(entity: str) -> str:
        """The entity's reference-scheme type.

        An identifier type (the entity's own name ends in `Id`) is identified
        by itself — never by an `…Id`-valued fact it happens to carry (a claim
        subject `ClaimId` with `claimEmployee: ClaimId -> EmployeeId` is still
        identified by `ClaimId`, not by the employee). Any other (objectified)
        entity is identified by a unique `…Id`-valued fact over it when one is
        declared, else by its intrinsic `<Entity>.id` scheme. This is the CSDP
        `E is identified by <id>` reference scheme.
        """
        if entity.endswith("Id"):
            return entity
        candidates = []
        for raw in state_lines:
            m = re.match(r"^(\w+)\s*:\s*(\w+)\s*->\s*(\w+)\b(.*)$",
                         raw.strip())
            if not m or m.group(2) != entity or not m.group(3).endswith("Id"):
                continue
            candidates.append((m.group(3), "unique" in m.group(4).lower()))
        for value, unique in candidates:
            if unique:
                return value
        return candidates[0][0] if candidates else f"{entity}.id"

    # Reference scheme per object type: the ROOT entity's identifying-fact type
    # (a subtype inherits it transitively; a root with no `…Id` identifying fact
    # falls back to its own name). Declared types come first.
    entity_refs = {mapped: original for original, mapped in subject_map.items()
                   if original.endswith("Id")}
    for etype in _model_entity_types(rels):
        mapped = subject_map.get(etype, etype)
        ref = entity_refs.get(mapped,
                              _identifying_type(_root_entity(etype)))
        L.append(f"object-type {mapped} identified-by {ref}")
    for raw in state_lines:
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(">"):
            continue
        if line.startswith("```") or line.startswith("--"):
            continue
        if " is a " in line or line.startswith("independent "):
            L.append(line)  # subtype / independent carry over unchanged
        elif re.match(r"^(unique|disjoint|exhaustive)\s*\(", line):
            L.append(line)  # set constraint carries over unchanged
        elif "->" in line:
            L.append("fact " + _mapped_fact(line, subject_map))
        # anything else is prose and contributes no clause
    return L


def _snapshot_header(name: str) -> str:
    """The proposal header for a feature-local model.

    A feature's `03b_data-model/output/` file is a *proposal snapshot*: the one
    authoritative model lives with the canonical concept
    (`features/_system/concepts/<Name>.data-model.md`), and promotion replaces
    this header with the canonical one. Saying so here is what stops the two
    copies from being mistaken for each other.
    """
    return ("<!-- proposal snapshot — generated by generate_data_model.py; "
            "review, then resolve <TODO> items; canonical model: "
            f"features/_system/concepts/{name}.data-model.md -->")


def _render_stateless(name: str) -> str:
    L: List[str] = []
    add = L.append
    add(_snapshot_header(name))
    add(f"# {name} — conceptual data model")
    add("")
    add("## Step 1 — Familiar examples and elementary facts")
    add("")
    add("### Familiar examples")
    add("")
    add(f"- None — `{name}` is stateless.")
    add("")
    add("### Elementary facts")
    add("")
    add(f"- None — `{name}` is stateless.")
    add("")
    add("### Step 1 quality checks")
    add("")
    add("- None — no state to check.")
    add("")
    add("## Step 2 — Draft fact model and population check")
    add("")
    add("### Object types")
    add("")
    add("- None")
    add("")
    add("### Fact types")
    add("")
    add("- None")
    add("")
    add("### Population check")
    add("")
    add("- None — no fact types.")
    add("")
    add("## Step 3 — Combination and arithmetic derivation checks")
    add("")
    add("### Entity-type combination check")
    add("")
    add("- None")
    add("")
    add("### Arithmetic derivations")
    add("")
    add("- None")
    add("")
    add("## Step 4 — Uniqueness constraints and arity checks")
    add("")
    add("### Uniqueness constraints")
    add("")
    add("- None")
    add("")
    add("### Arity checks")
    add("")
    add("- None")
    add("")
    add("## Step 5 — Mandatory roles and logical derivations")
    add("")
    add("### Mandatory role constraints")
    add("")
    add("- None")
    add("")
    add("### Logical derivations")
    add("")
    add("- None")
    add("")
    add("## Step 6 — Value, set comparison, and subtype constraints")
    add("")
    add("### Value constraints")
    add("")
    add("- None")
    add("")
    add("### Set comparison constraints")
    add("")
    add("- None")
    add("")
    add("### Subtype constraints")
    add("")
    add("- None")
    add("")
    add("## Step 7 — Other constraints and final checks")
    add("")
    add("### Other constraints")
    add("")
    add("- None")
    add("")
    add("### Final checks")
    add("")
    add(f"- Confirmed: `{name}` is stateless; no conceptual data model required.")
    add("")
    add("## Conceptual model")
    add("")
    add("<!-- Stateless concept — no facts, so an empty conceptual model. -->")
    add("")
    add("```")
    add(f"# {name} is stateless — no conceptual model.")
    add("```")
    add("")
    add("## Modeling Notes")
    add("")
    add("- Stateless concept — no fact model.")
    return "\n".join(L)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deterministically generate Stage 03b conceptual data models")
    parser.add_argument("--feature", required=True, help="Feature root path")
    parser.add_argument("--write", action="store_true",
                        help="Write files (default dry-run)")
    args = parser.parse_args()

    feature_root = os.path.abspath(args.feature)
    data_dir = cs.DATA_DIR(feature_root)

    # Concept sources: the feature's own proposals shadow the canonical corpus
    # by concept name (M1 union resolution). A per-UC artefact is produced only
    # for the concepts THIS feature uses (its 01a map) — the union also holds
    # every other concept in the corpus.
    specs = ap.concept_spec_paths(cs.concept_source_dirs(feature_root))
    # The canonical model lives with the canonical concept, so derive one only
    # for concepts this feature introduces or changes the state of (new /
    # state-changing extend); a reused concept binds the canonical model. Apply
    # the rule whenever the feature HAS a responsibility map — an empty result
    # means "no models", not "no filter" (only a legacy map, which has no
    # `Origin` column, falls back to one model per concept).
    resp_map = os.path.join(feature_root, "stages", "01a_responsibility-map",
                            "output", "responsibility-map.md")
    if os.path.isfile(resp_map):
        wanted = set(cs.feature_model_concepts(feature_root))
        specs = {n: p for n, p in specs.items() if n in wanted}
    if not specs:
        print("No concept directory found.")
        sys.exit(1)

    n = 0
    for name, path in sorted(specs.items()):
        concept = ap.parse_concept(path)
        if concept.name == "Web":  # bootstrap — no data model
            continue
        out_path = os.path.join(data_dir, concept.name + ".data-model.md")
        content = render(concept)
        if args.write:
            os.makedirs(data_dir, exist_ok=True)
            with open(out_path, "w") as fh:
                fh.write(content + "\n")
            print(f"WROTE {cs.relpath(out_path, feature_root)}")
        else:
            rels = len(ap.parse_state_relations(concept.state_lines))
            print(f"WOULD WRITE {concept.name}.data-model.md  ({rels} relations)")
        n += 1

    if not args.write:
        print(f"\n{n} data models (dry run). Re-run with --write to emit files.")


if __name__ == "__main__":
    main()
