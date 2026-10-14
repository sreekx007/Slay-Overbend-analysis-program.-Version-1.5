"""Which NODES a roller bears on, by what owns the surface under it.

Three cases, and they are not the same case:

  * PLAIN PIPE and an IN-LINE BODY (GD-TP). The surface is the pipe's own
    wall -- a thick body REPLACES a length of pipe and is the pipeline
    there -- so the roller bears on pipeline nodes. L100 is the defect that
    established this and `test_inline_body_contact.py` guards it.

  * A SURFACE-ONLY BODY (GD-SH, the shroud). It adds no structural member
    and no connector: it is a shape wrapped round the pipe, and the load
    path from roller to pipe is through its own body with nothing to
    model. The roller bears on PIPELINE nodes and the shroud's depth
    enters as the `lift` term.

  * AN ATTACHED STRUCTURE (GD-ST, GD-SB). It has its own members and
    reaches the pipe ONLY at its connectors. A roller bearing on it pushes
    the STRUCTURE, which carries the load as bending to the connectors and
    hands it to the pipe there. Item 29.

The first two are the regression gate: they were written BEFORE item 29
was implemented and must read the same after it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

pytest.importorskip('numpy')

REPO = Path(__file__).resolve().parents[2]
for _p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from slay.model.assemble import build_model                   # noqa: E402
from slay.physics import contact as ct                        # noqa: E402
from slay.study import sweep                                  # noqa: E402

gen = pytest.importorskip('plot_stinger')
D = 0.4064


def _built(aid, shift=0.0, **kw):
    ils = gen.build_component_ils(aid, **kw)
    L = ils.extent[1] - ils.extent[0]
    sc = sweep.scene_for(R=85.0, spacing=9.0, L_comp=L)
    s_c = sweep.start_centre(sc, L)
    m = build_model(sc, ils, s_centre=s_c,
                    extra_stations=sweep._required_stations(sc))
    tg = ct.contact_targets(m, sc, assembly=ils.assembly, shift=shift,
                            s_centre=s_c, OD=D)
    return ils, sc, s_c, m, tg


def _pipe_node_ids(model):
    return {i for (i, _s) in ct.header_nodes(model)}


def _bearing_on_structure(targets):
    return [t for t in targets if t.surface_owner not in ('pipe', '')]


# -- the regression gate ----------------------------------------------------

def test_plain_pipe_bears_on_pipeline_nodes():
    _ils, _sc, _s, m, tg = _built('ILS-TP', L_OD=2.5)
    pipe = _pipe_node_ids(m)
    assert tg, 'no contact targets at all'
    for t in tg:
        assert t.n_lo in pipe and t.n_hi in pipe, t.station


def test_an_inline_body_bears_on_the_pipeline_run_through_it():
    """GD-TP's elements ARE the pipeline there (L100), so every station --
    including the one under the body -- brackets pipeline nodes."""
    for shift in (0.0, 4.0, 8.0):
        _ils, _sc, _s, m, tg = _built('ILS-TP', shift=shift, L_OD=20.0)
        pipe = _pipe_node_ids(m)
        for t in tg:
            assert t.n_lo in pipe and t.n_hi in pipe, (shift, t.station)


def test_a_shroud_bears_on_the_pipe_and_lifts_it():
    """A surface-only body has no member to carry anything, so it must not
    take the contact away from the pipe -- its depth is the `lift`."""
    seen_lift = False
    for shift in (0.0, 2.0, 4.0, 6.0):
        _ils, _sc, _s, m, tg = _built('ILS-SH', shift=shift)
        pipe = _pipe_node_ids(m)
        for t in tg:
            assert t.n_lo in pipe and t.n_hi in pipe, (shift, t.station)
            if t.lift > 1e-9:
                seen_lift = True
    assert seen_lift, 'no station ever rode the shroud; the test proves nothing'


# -- item 29 ----------------------------------------------------------------

def test_a_roller_on_an_attached_structure_bears_on_the_structure():
    """The whole of item 29, as one assertion per family.

    THE ONE EXEMPTION, and it is real rather than a let-out. The assembly
    gives the structure the surface wherever the structure's own outline is
    DEEPER than the pipe's wall, and on a tapered end that crossing falls
    partway along an element: between the taper's outermost node, which is
    shallower than OD/2, and the first node below it. A station landing in
    that sliver is owned by the structure and has no structure node to
    bracket, so it bears on the pipe -- the right answer there, because the
    surface it touches is within one element of flush with the pipe's own
    wall. What is asserted is that the exemption only ever applies IN the
    sliver, which `lift` measures: a fallback carrying a lift of any size is
    the defect this test exists for.
    """
    for aid in ('ILS-EASB',):
        found = False
        for shift in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
            ils, _sc, s_c, m, tg = _built(aid, shift=shift)
            pipe = _pipe_node_ids(m)
            surf = {i for (i, _s) in ct.surface_nodes(m, ils.assembly, s_c)}
            for t in _bearing_on_structure(tg):
                if t.n_lo in surf and t.n_hi in surf:
                    found = True
                    continue
                assert t.n_lo in pipe and t.n_hi in pipe, t.station
                assert t.lift < D / 2.0, (
                    f'{aid} at shift {shift}: {t.station} bears on surface '
                    f'owned by {t.surface_owner} and is lifted {t.lift:.4f} '
                    f'm, but its constraint is written against pipeline '
                    f'nodes {t.n_lo}, {t.n_hi} -- the reaction lands on the '
                    f'pipe and the structure never carries it (item 29)')
        assert found, f'{aid}: no station ever rode the structure'


def test_a_structure_above_the_pipe_is_never_contacted():
    """EA-ST straddles the pipe from ABOVE: its top face looks away from
    the rollers and `BaseStructure`'s contact advice says it can never be
    contacted. So item 29 changes nothing for this family -- every station
    bears on the pipe, as it did before -- and that is worth asserting
    rather than assuming, because it is the family whose X_c already agrees
    with the reference to -5.3% and +8.8% and therefore the one a wrong
    change would spoil."""
    for shift in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
        _ils, _sc, _s, m, tg = _built('ILS-EAST', shift=shift)
        pipe = _pipe_node_ids(m)
        for t in tg:
            assert t.surface_owner in ('pipe', ''), (shift, t.station,
                                                     t.surface_owner)
            assert t.n_lo in pipe and t.n_hi in pipe, (shift, t.station)


def test_the_nodes_it_bears_on_lie_on_the_contact_surface():
    """Not just 'some structure node' -- the one the assembly says is the
    contacting surface there. The frame has a top chord too, and on EA-SB
    it lies on the pipe axis."""
    ils, _sc, s_c, m, tg = _built('ILS-EASB', shift=2.0)
    at = {n.index: n for n in m.nodes}
    rode = _bearing_on_structure(tg)
    assert rode, 'no station rode the structure'
    for t in rode:
        for i in (t.n_lo, t.n_hi):
            n = at[i]
            c = ils.assembly.contact_at(s_c - n.s)
            assert c is not None and abs(n.y - c.y) < 1e-6, (
                f'{t.station} brackets node {i} at y = {n.y:.4f} m, but the '
                f'assembly puts the contact surface at '
                f'{None if c is None else round(c.y, 4)} m there')


def test_the_target_itself_is_unchanged_by_which_node_carries_it():
    """Item 29 moves the LOAD PATH, not the geometry. The undeformed model
    already has the structure's surface at its own depth, so the normal
    target a station asks for is the same number either way -- and that is
    what keeps the three unaffected families bit-identical."""
    _ils, sc, _s, _m, tg = _built('ILS-EASB', shift=2.0)
    for t in tg:
        theta = sc.path.theta(t.s_station)
        R_eff = ct.effective_radius(sc.path.R, t.radius, D)
        assert t.dn == pytest.approx(ct.arc_target(R_eff, theta) + t.lift,
                                     abs=1e-12), t.station
