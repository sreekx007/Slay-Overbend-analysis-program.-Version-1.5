"""The CSV step's computed columns -- the ones no other test reaches.

`surrogate/make_csv_v4.py` adds three columns that are not in the run file:
`elem_over_OD`, `mesh_suspect` and `over_table`. They are arithmetic on
fields that are, which makes them look too simple to test, and one of them
was wrong for 300 rows for exactly that reason (L129): it divided a module
constant that had been true of every row on the day it was written and was
false once the NPS 6 block was re-run at a finer mesh.

What is tested here is therefore not the arithmetic. It is that the mesh
column is read FROM THE ROW, and that a row which does not say what mesh it
ran at is refused rather than given a plausible default.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'surrogate'))

import make_csv_v4 as mk                                   # noqa: E402

RUNS = REPO / 'surrogate' / 'plain_runs_v4.jsonl'


@pytest.fixture(scope='module')
def rows():
    return [json.loads(ln) for ln in RUNS.read_text().splitlines()
            if ln.strip()]


def test_elem_over_OD_follows_the_row_not_a_constant():
    """The same diameter at two meshes must give two different answers."""
    coarse = {'case_id': 'x', 'OD': 0.1683, 'target_len_m': 0.8128}
    fine = {'case_id': 'y', 'OD': 0.1683, 'target_len_m': 0.3366}
    assert mk._elem_over_OD(coarse) == pytest.approx(4.83, abs=0.01)
    assert mk._elem_over_OD(fine) == pytest.approx(2.00, abs=0.01)


def test_a_row_without_its_mesh_is_refused():
    """Not defaulted. A guessed element length is indistinguishable in the
    CSV from a measured one, which is the whole of L129."""
    with pytest.raises(SystemExit) as exc:
        mk._elem_over_OD({'case_id': 'nomesh', 'OD': 0.1683})
    assert 'target_len_m' in str(exc.value)


def test_every_run_row_carries_the_mesh_it_used(rows):
    """If this fails the dataset has rows whose mesh is unknown, and the
    column above cannot be computed for them at all."""
    missing = [r['case_id'] for r in rows if r.get('target_len_m') is None]
    assert not missing, missing[:10]
    unruled = [r['case_id'] for r in rows if not r.get('mesh_rule')]
    assert not unruled, unruled[:10]


def test_the_two_meshes_are_distinguishable(rows):
    """Two meshes coexist in one file. `mesh_rule` is what stops them being
    averaged by accident, so it must actually separate them."""
    by_rule = {}
    for r in rows:
        by_rule.setdefault(r['mesh_rule'], set()).add(
            round(r['target_len_m'], 6))
    assert len(by_rule) == 2, sorted(by_rule)
    for rule, lens in by_rule.items():
        assert len(lens) == 1, (rule, sorted(lens))


def test_mesh_suspect_marks_the_coarse_section_and_not_the_rerun_one(rows):
    """After the re-run, NPS 6 is at 2 x OD and NPS 10 is the coarsest
    left. A flag still pointing at NPS 6 would send a fit to drop the rows
    that were just corrected."""
    flagged = {r.get('NPS') for r in rows if mk._mesh_suspect(r)}
    assert 10 in flagged
    assert 6 not in flagged
