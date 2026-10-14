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
    averaged by accident, so it must actually separate them.

    A RULE IS NOT A LENGTH. The library default is a fixed 0.8128 m and has
    exactly one length; `2 x OD` is a RATIO and has one length per diameter
    -- 0.3366 m at NPS 6, 0.5462 m at NPS 10 -- which is the point of
    re-running a block at its own diameter. The invariant is that the rule
    predicts the length, not that it is the same number everywhere."""
    by_rule = {}
    for r in rows:
        by_rule.setdefault(r['mesh_rule'], []).append(r)
    assert set(by_rule) == {'2 x OD', 'library default 0.8128 m'}, \
        sorted(by_rule)
    fixed = {round(r['target_len_m'], 6)
             for r in by_rule['library default 0.8128 m']}
    assert fixed == {0.8128}, sorted(fixed)
    for r in by_rule['2 x OD']:
        assert abs(r['target_len_m'] - 2.0 * r['OD']) < 1e-9, r['case_id']


def test_no_factorial_row_is_meshed_coarser_than_two_diameters(rows):
    """Both coarse blocks have been re-run (results sections 13 and 14), so
    a factorial row above 2 x its own OD means a block was missed."""
    bad = [r['case_id'] for r in rows
           if r['block'] == 'F' and mk._elem_over_OD(r) > 2.0 + 1e-9]
    assert not bad, bad[:5]


def test_mesh_suspect_is_clear_of_the_factorial_and_still_marks_block_A(rows):
    """A flag pointing at a re-run section would send a fit to drop the rows
    that were just corrected. Block A is the other way round: it keeps the
    library's own call because the ledger's numbers came from it, so its
    168.3 mm anchors stay coarse and stay flagged."""
    flagged = [r for r in rows if mk._mesh_suspect(r)]
    assert not [r for r in flagged if r['block'] == 'F']
    assert {r['block'] for r in flagged} == {'A4', 'A5'}
    assert {round(r['OD'], 4) for r in flagged} == {0.1683}
