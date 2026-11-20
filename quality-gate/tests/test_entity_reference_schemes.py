#!/usr/bin/env python3
"""Stage 03b regression: `entity <Name>` names the conceptual object type.

The concept state stays identifier-subjected (`AccountId`), but the data model
must expose the entity (`Account`) and its reference scheme (`AccountId`).
"""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
QG = REPO_ROOT / "quality-gate"
sys.path.insert(0, str(QG))

import artifact_parsers as ap  # noqa: E402
import generate_data_model as gdm  # noqa: E402
import verify_data_model as vdm  # noqa: E402


CONCEPT = """concept AccountEnrollment [AccountId]
entity Account
introduced-by UC-01-register-account
purpose
    to enroll a consumer account

## State

```
name: AccountId -> String        -- mandatory
email: AccountId -> String       -- mandatory, unique
status: AccountId -> Status      -- mandatory
```

## Actions

```
register [ name: String ; email: String ] => [ accountId: AccountId ]
    creates a pending account
```
"""


class EntityReferenceSchemeTests(unittest.TestCase):
    def test_entity_directive_names_the_object_type(self):
        spec = ap.parse_concept_text(CONCEPT, name="AccountEnrollment")
        self.assertEqual("Account", spec.entity)
        rendered = gdm.render(spec)
        self.assertIn("object-type Account identified-by AccountId", rendered)
        self.assertIn("fact name: Account -> String", rendered)
        self.assertNotIn("object-type AccountId identified-by AccountId", rendered)

    def test_entity_directive_keeps_machine_model_fidelity(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            concepts = root / "concepts"
            models = root / "models"
            concepts.mkdir()
            models.mkdir()
            (concepts / "AccountEnrollment.concept.md").write_text(
                CONCEPT, encoding="utf-8")
            spec = ap.parse_concept_text(CONCEPT, name="AccountEnrollment")
            model = models / "AccountEnrollment.data-model.md"
            model.write_text(gdm.render(spec), encoding="utf-8")
            self.assertEqual([], vdm.check_machine_model_fidelity(
                str(model), [str(concepts)]))
            self.assertEqual([], vdm.check_data_model(
                str(model), [str(concepts)]))


if __name__ == "__main__":
    unittest.main()
