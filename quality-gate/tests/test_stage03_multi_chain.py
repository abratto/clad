#!/usr/bin/env python3
"""Regression tests for multi-scenario Stage 03 derivation.

Two per-scenario chain files may restart at row 1 and contain different
transitions. The generator must keep route-scoped edges distinct, and the
matrix checker must resolve row ids against the scenario a sync cites.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
QG = REPO_ROOT / "quality-gate"
sys.path.insert(0, str(QG))

from generate_syncs import GeneratedSync, edge_identity  # noqa: E402


def generated(**overrides):
    base = dict(
        name="", stem="", trigger_concept="A", trigger_action="foo",
        trigger_completion="Ok", target_concept="B", target_action="bar",
        source_row="2", target_row="3",
        when_sig="A/foo: [...] => [ OK ]",
        then_sig="B/bar: [ x: ?x ]", literals="<none>",
        binds=[], pattern_d_notes=[], cited_scenario="register",
        trigger_outcome_raw="OK",
    )
    base.update(overrides)
    return GeneratedSync(**base)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class EdgeIdentityTests(unittest.TestCase):
    def test_route_is_part_of_edge_identity(self):
        register = generated(flow_route="register")
        resend = generated(flow_route="resend")
        self.assertNotEqual(edge_identity(register), edge_identity(resend))

    def test_same_route_still_deduplicates(self):
        self.assertEqual(edge_identity(generated(flow_route="register")),
                         edge_identity(generated(flow_route="register")))

    def test_bootstrap_route_is_part_of_edge_identity(self):
        self.assertNotEqual(edge_identity(generated(route="register")),
                            edge_identity(generated(route="resend")))


class MatrixScenarioResolutionTests(unittest.TestCase):
    def test_overlapping_row_ids_resolve_per_cited_scenario(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            chain_dir = root / "chains"
            sync_dir = root / "syncs"
            write(chain_dir / "register-chain.md", """# Chain table — register

| # | When | Then | Inputs | Outcome | Why this step |
|---|---|---|---|---|---|
| 1 | `Web/request[route: "register"]` | `Web.request` | route | `ROUTED(x)` | entry |
| 2 | `Web.request[ROUTED(x)]` | `A.foo` | `x` | `OK` | guard |
| 3 | `A.foo[OK]` | `B.bar` | `x` | `DONE` | write |
""")
            write(chain_dir / "verify-chain.md", """# Chain table — verify

| # | When | Then | Inputs | Outcome | Why this step |
|---|---|---|---|---|---|
| 1 | `Web/request[route: "verify"]` | `Web.request` | route | `ROUTED(y)` | entry |
| 2 | `Web.request[ROUTED(y)]` | `A.foo` | `y` | `OK` | guard |
| 3 | `A.foo[OK]` | `C.baz` | `y` | `DONE` | write |
""")
            write(sync_dir / "BarWhenFooOk.sync.md", """sync BarWhenFooOk

## Sync Contract Matrix

| Source row | Target row | `when` signature | `then` signature | Allowed literals |
|---|---|---|---|---|
| `2` | `3` | `A/foo: [...] => [ OK ]` | `B/bar: [ x: ?x ]` | `<none>` |

## Rule

```
when {
    A/foo: [ ?x ] => [ OK ]
}
then {
    B/bar: [ x: ?x ]
}
```

## Cites

- `../01_usecase/output/usecase.md` — scenario "register"
""")
            write(sync_dir / "BazWhenFooOk.sync.md", """sync BazWhenFooOk

## Sync Contract Matrix

| Source row | Target row | `when` signature | `then` signature | Allowed literals |
|---|---|---|---|---|
| `2` | `3` | `A/foo: [...] => [ OK ]` | `C/baz: [ y: ?y ]` | `<none>` |

## Rule

```
when {
    A/foo: [ ?y ] => [ OK ]
}
then {
    C/baz: [ y: ?y ]
}
```

## Cites

- `../01_usecase/output/usecase.md` — scenario "verify"
""")
            result = subprocess.run(
                [sys.executable, str(QG / "verify_sync_matrix.py"),
                 "--sync-dir", str(sync_dir),
                 "--chain-dir", str(chain_dir)],
                cwd=REPO_ROOT, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
