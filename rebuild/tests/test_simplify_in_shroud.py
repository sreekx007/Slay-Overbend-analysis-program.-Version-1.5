"""GD-TP inside GD-SH: stiffness from the body, lift from the shroud.

`simplify.equivalent` refuses this layout because it assumes one component
carries both the stiffness and the roller contact. `simplify_in_shroud`
takes each from the component that actually has it. These tests pin the
three things that could go wrong quietly: the stiffness drifting from the
plain GD-TP reduction, the shroud being re-measured differently from the
EA-SB path, and a layout GD-Simple cannot represent being accepted.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import ils_builder                                          # noqa: E402
from slay.define import simplify as S                       # noqa: E402

D = 0.4064
FIXTURE = REPO / 'rebuild' / 'fixtures' / 'standard_ils_layouts.json'


def _arch(name):
    a = json.loads(FIXTURE.read_text())
    return next(v for v in a['archetypes'] if v.get('id') == name)


def _shtp(t_mm=53, L_body=2.5, V=1.0, L1=10.0, L2=2.5, sh_centre=0.0):
    d = copy.deepcopy(_arch('ILS-SHTP')['definition'])
    for c in d['components']:
        if c['code'] == 'GD-SH':
            c.update(V=V * D, L1=L1 * D, L2=L2 * D, centre_x=sh_centre * D)
        else:
            c.update(t_comp=t_mm / 1000.0, L_comp=L_body * D)
    d['associations'][0]['value'] = V * D
    return ils_builder.build_ils(d)


def test_the_plain_reducer_still_refuses_it_and_says_where_to_go():
    with pytest.raises(S.ReductionError, match='simplify_in_shroud'):
        S.equivalent(_shtp())


def test_the_fixture_reduces_and_comes_back_as_measured():
    sm, eq = S.simplify_in_shroud(_shtp())
    assert eq.body.code == 'GD-TP'
    assert eq.shroud.V == pytest.approx(1.0 * D, abs=1e-4)
    assert eq.shroud.L1 == pytest.approx(10.0 * D, abs=0.01)
    assert eq.shroud.L2 == pytest.approx(2.5 * D, abs=0.01)
    assert eq.body.L == pytest.approx(2.5 * D, abs=0.01)
    assert sm.has_body and sm.has_shroud


def test_the_stiffness_is_the_SAME_as_the_plain_GD_TP_reduction():
    """The shroud must not change the body's equivalent: same wall, same
    E_equiv as `equivalent` gives the bare GD-TP."""
    d = copy.deepcopy(_arch('ILS-TP')['definition'])
    d['components'][0].update(t_comp=0.053, L_comp=2.5 * D)
    bare = S.equivalent(ils_builder.build_ils(d))
    _sm, eq = S.simplify_in_shroud(_shtp(t_mm=53))
    assert eq.body.E_equiv == pytest.approx(bare.E_equiv, rel=1e-9)
    assert eq.body.EA_error == pytest.approx(bare.EA_error, rel=1e-9)


def test_a_body_sticking_out_of_the_shroud_is_REFUSED():
    """Then the roller sees a step at the body's end, which a neutral
    GD-Simple body cannot have."""
    with pytest.raises(S.ReductionError, match='holds the roller contact'):
        S.simplify_in_shroud(_shtp(L_body=12.0, L1=5.0, L2=1.0))


def test_an_off_centre_shroud_is_REFUSED_not_recentred():
    with pytest.raises(S.ReductionError, match='centred'):
        S.simplify_in_shroud(_shtp(L_body=2.5, L1=10.0, sh_centre=2.0))


def test_the_EA_SB_footprint_and_this_rule_measure_a_shroud_ONE_way():
    """`study_easb_simple.footprint` delegates to `contact_profile`; if
    either ever re-grows its own copy, the two reductions could disagree
    about the same surface."""
    import study_easb_simple as es
    ils = _shtp()
    V, L1, L2 = es.footprint(ils)
    p = S.contact_profile(ils, n=es.N_SAMPLE)
    assert (V, L1, L2) == (p.V, p.L1, p.L2)
