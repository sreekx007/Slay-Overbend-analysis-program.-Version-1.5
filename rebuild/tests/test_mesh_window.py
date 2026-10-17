"""A study must be able to refine ONE span without refining the model.

THE DEFECT, measured (tracker item 30). `build_model` applies one
`target_len` to the whole model. Per-segment element lengths DO reach the
mesher -- `mesh_line` honours `Segment.target_elem_len` and
`_claiming_segment` resolves overlaps by taking the smallest -- but the only
thing that could SET one was a component's own `MeshAdvice`, built inside
`component_spec.py`, which is mirrored and hashed and so off limits under G7.

A neutral GD-TP's advice is `min_elements = 1, target_elem_len = None`, so a
GD-Simple body takes the global density and nothing refines it. At
`L_body` = 1 D on an 8 in pipe that is a 0.219 m body against a 0.438 m
ruled element: ONE element over the whole component, and a located peak over
one element has nowhere to be located.

The only lever before this was the global `target_len`, and taking it to
0.25 x OD to fix a 0.44 m component took the whole 8 in model from 238
elements to 1876 -- measured, and the reason the first ILS-SIMPLE design
cost 150 of its 243 core-hours in one set.

WHAT THE WINDOW MUST NOT DO is the other half of these tests: it must not
coarsen a component that asked for something finer, it must not leave an
ungraded size jump at its own edge (item 23 -- a 0.184 m sliver made A2/R70
fail to converge outright), and it must not silently do nothing when its
ends land where no node can be placed.
"""
from __future__ import annotations

import pytest

pytest.importorskip('numpy')

from slay.define import simple as sp                        # noqa: E402
from slay.model import assemble as asm                      # noqa: E402
from slay.model.mesh import Segment, _claiming_segment      # noqa: E402
from slay.study import sweep                                # noqa: E402

OD8 = 0.2191


def _build(L_body_OD, mesh_OD=None, **kw):
    """One body-only GD-Simple on 8 in pipe, meshed. Nothing is solved."""
    sm = sp.build(E=2 * 210e9, L_body=L_body_OD * OD8, OD=OD8,
                  t_wall=OD8 / 20.0)
    L = sm.extent[1] - sm.extent[0]
    scene = sweep.scene_for(R=85.0, spacing=9.0, L_comp=L)
    s_centre = sweep.start_centre(scene, L)
    windows = ()
    if mesh_OD is not None:
        lo, hi = sm.body_span(s_centre)
        windows = (asm.MeshWindow(s_lo=lo, s_hi=hi,
                                  target_elem_len=mesh_OD * OD8),)
    model = sweep.passage_model(scene, sm.ils, s_centre=s_centre,
                               extra_segments=windows, **kw)
    return sm, model, s_centre


def _body_elements(model, sm, s_centre):
    """Pipeline-line elements wholly inside the body span."""
    at = {n.index: n for n in model.nodes}
    lo, hi = sm.body_span(s_centre)
    out = []
    for e in model.elements:
        if getattr(e, 'connector', None) is not None:
            continue
        a, b = at[e.n1].s, at[e.n2].s
        if min(a, b) >= lo - 1e-9 and max(a, b) <= hi + 1e-9:
            out.append(abs(b - a))
    return out


def test_the_unrefined_body_is_two_elements():
    """The defect itself, MEASURED rather than reasoned.

    The arithmetic says one: a 0.219 m body against a 0.438 m ruled element
    rounds to a single element. The mesher gives TWO, each 0.110 m, because
    grading subdivides the interval to reach `max_ratio` against its
    neighbours. Two is still not a located peak -- the midpoints are the only
    two places a peak can be reported -- so the window is still needed; what
    is wrong is the number, and a gate that asserts the reasoning instead of
    the measurement is how a wrong number survives.
    """
    sm, model, s_centre = _build(1.0)
    lens = _body_elements(model, sm, s_centre)
    assert len(lens) == 2, f'expected 2 elements over a 1 D body, got {lens}'
    assert all(abs(L - 0.5 * OD8) < 1e-4 for L in lens), lens


def test_a_window_refines_the_body():
    sm, model, s_centre = _build(1.0, mesh_OD=0.25)
    lens = _body_elements(model, sm, s_centre)
    assert len(lens) == 4, f'expected 4 elements over the body, got {lens}'
    for L in lens:
        assert abs(L - 0.25 * OD8) < 1e-6


def test_the_refinement_is_LOCAL():
    """The whole point: the model must not grow by the refinement ratio.

    Eight times the density over a 1 D body is four extra elements, not
    eight times the model. The bound is generous -- grading adds a run-up --
    and it is there to catch a global refinement, which would multiply the
    count.
    """
    _, coarse, _ = _build(1.0)
    _, fine, _ = _build(1.0, mesh_OD=0.25)
    grew = len(fine.elements) - len(coarse.elements)
    assert 0 < grew <= 20, (
        f'the window added {grew} elements to a {len(coarse.elements)}-element '
        f'model; a global refinement at this ratio would add thousands')


def test_a_window_does_not_coarsen_what_asked_for_less():
    """`_claiming_segment` takes the most refined claimant, and a window is
    just another claimant. Asserted at the mesher, where the rule lives."""
    fine = Segment(arc_lo=0.0, arc_hi=1.0, target_elem_len=0.05,
                   owner='GD-TT')
    window = Segment(arc_lo=0.0, arc_hi=1.0, target_elem_len=0.40,
                     owner='window')
    got = _claiming_segment([fine, window], 0.0, 1.0, 1e-6, [])
    assert got.target_elem_len == 0.05, (
        'a coarse window must not override a taper that asked for 0.05 m')


def test_the_window_edge_is_graded():
    """No adjacent pair may exceed `max_ratio`. Item 23 is the record of
    what an ungraded jump costs, and it is a convergence failure."""
    sm, model, s_centre = _build(1.0, mesh_OD=0.25)
    at = {n.index: n for n in model.nodes}
    runs = sorted(
        (min(at[e.n1].s, at[e.n2].s), abs(at[e.n2].s - at[e.n1].s))
        for e in model.elements
        if getattr(e, 'connector', None) is None
        and getattr(e, 'line_id', '') == 'pipeline')
    worst = max(max(a, b) / min(a, b)
                for (_s1, a), (_s2, b) in zip(runs[:-1], runs[1:])
                if min(a, b) > 0)
    assert worst <= 2.0 + 1e-6, f'ungraded jump of {worst:.2f}:1'


def test_a_window_outside_the_scene_is_REFUSED_not_ignored():
    """The failure mode found while writing this gate, and it was worse than
    a no-op.

    A window at s = 1e6 did not do nothing: its ends were registered as
    header nodes, the pipeline chain took them in, and the polyline was
    EXTENDED to reach them -- a 1,000,049 m model with a dutifully refined
    interval at the far end, no error, and a warning no reader would take as
    fatal. The check therefore runs BEFORE the ends are registered.
    """
    sm = sp.build(E=2 * 210e9, L_body=1.0 * OD8, OD=OD8, t_wall=OD8 / 20.0)
    L = sm.extent[1] - sm.extent[0]
    scene = sweep.scene_for(R=85.0, spacing=9.0, L_comp=L)
    s_centre = sweep.start_centre(scene, L)
    with pytest.raises(asm.AssemblyError, match='outside the scene extent'):
        sweep.passage_model(
            scene, sm.ils, s_centre=s_centre,
            extra_segments=(asm.MeshWindow(
                s_lo=1.0e6, s_hi=1.0e6 + 1.0, target_elem_len=0.05),))


def test_a_window_does_not_warn_about_claiming_what_it_is_for():
    """A window overlapping a component is the DESIGNED case, so it must not
    file the 'claimed by 2 segments' warning -- that warning exists for a
    component silently losing its refinement to another component, and
    emitting it on every case would bury the ones that matter."""
    _, model, _ = _build(1.0, mesh_OD=0.25)
    noisy = [w for w in model.warnings if 'claimed by' in w]
    assert not noisy, noisy


def test_run_and_passage_model_mesh_identically():
    """`passage_model` exists so a re-pose agrees with the solve. A window
    passed to one and not the other would silently re-index every element,
    so the window has to travel the same route."""
    sm = sp.build(E=2 * 210e9, L_body=2.5 * OD8, OD=OD8, t_wall=OD8 / 20.0)
    L = sm.extent[1] - sm.extent[0]
    scene = sweep.scene_for(R=85.0, spacing=9.0, L_comp=L)
    s_centre = sweep.start_centre(scene, L)
    lo, hi = sm.body_span(s_centre)
    w = (asm.MeshWindow(s_lo=lo, s_hi=hi, target_elem_len=0.5 * OD8),)
    a = sweep.passage_model(scene, sm.ils, s_centre=s_centre,
                            extra_segments=w)
    b = sweep.passage_model(scene, sm.ils, s_centre=s_centre,
                            extra_segments=w)
    assert [n.s for n in a.nodes] == [n.s for n in b.nodes]
    assert len(a.elements) == len(b.elements)
    assert 'extra_segments' in sweep.run.__code__.co_varnames, (
        'sweep.run must take the window explicitly -- its **problem_kw goes '
        'to build_problem, not build_model, so a window passed there would '
        'be swallowed and the solve would mesh differently from the re-pose')


# ---------------------------------------------------------------------------
# The ILS-SIMPLE component mesh rule (L138, tracker item 33)
# ---------------------------------------------------------------------------

def _design():
    """`surrogate/ilssimple/propose_cases`, imported by path.

    It is a design script rather than a library, and it imports no solver,
    so loading it here costs nothing and keeps the rule it encodes under
    test instead of under review.
    """
    import sys
    from pathlib import Path
    d = Path(__file__).resolve().parents[2] / 'surrogate' / 'ilssimple'
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    import propose_cases
    return propose_cases


def test_the_component_element_never_becomes_a_sliver():
    """The floor, and it is the whole of L138.

    `min(2 x OD, L_body / 8)` -- the withdrawn rule -- put 0.125 x OD on a
    1 D body: 27.4 mm on a 219.1 mm pipe. Measured over S1's 3789 rows, the
    median equilibrium residual DEGRADED 176x as the element shrank
    (1.59e-05 at 0.625 x OD to 2.80e-03 at 0.125) and 74 of 96 refusals
    landed on those bodies against ZERO on the 5 D ones. Transverse
    stiffness goes as EI/L^3, so a 16x shorter element is ~4000x stiffer in
    bending than its neighbours; item 23 records the same failure at
    0.45 x OD.
    """
    d = _design()
    for L_body_OD in (0.5, 1.0, 2.5, 4.0, 5.0, 10.0, 20.0, 40.0, 50.0):
        m = d.mesh_comp_mult(L_body_OD)
        assert m >= 0.5 * min(1.0, L_body_OD), (
            f'L_body {L_body_OD} D gives a {m} x OD element, which is the '
            f'sliver regime L138 exists to keep out')
        assert m <= 2.0, (
            f'L_body {L_body_OD} D gives {m} x OD, coarser than the ruled '
            f'2 x OD density -- a window must never coarsen the mesh')


def test_the_component_gets_at_least_two_elements():
    """A located peak needs somewhere to be (item 31), and two is the floor
    ruled on 16 Oct 2026 -- not eight, which bought resolution with
    slivers."""
    d = _design()
    for L_body_OD in (1.0, 2.5, 4.0, 5.0, 10.0, 40.0):
        m = d.mesh_comp_mult(L_body_OD)
        n = max(1, int(L_body_OD / m + 0.5))
        assert n >= 2, (
            f'L_body {L_body_OD} D gives {n} element(s); a peak over one '
            f'element has nowhere to be located')


def test_case_id_is_a_function_of_the_whole_design():
    """L141: the id names a POSITION, so a design edit renames every case.

    This is not a bug to fix in `propose_cases` -- numbering over the whole
    design and filtering afterwards is L134, and it is what keeps a
    `--only-set` run from renumbering. The hazard is that the numbering is
    a function of the DESIGN, so editing the design invalidates every id
    already issued, silently, because a stale id is a well-formed id.

    Measured 17 Oct 2026: dropping S3's taper level after S1 and S2 had run
    left 3888 rows carrying ids that named other cases, and the resume
    logic read them as proof that 864 S3 cases were done.

    The test pins the property so nobody mistakes it for stability.
    """
    d = _design()
    base = [c['case_id'] for c in d.cases()[0]]
    saved = dict(d.SETS['S3'])
    try:
        d.SETS['S3'] = dict(saved, L_body=saved['L_body'][:-1])
        after = [c['case_id'] for c in d.cases()[0]]
    finally:
        d.SETS['S3'] = saved
    assert base != after, (
        'the design changed and no case_id moved -- if that is now true, '
        'the ids have become stable and L141 can be relaxed')
    assert [c['case_id'] for c in d.cases()[0]] == base, (
        'restoring the design did not restore the ids: the numbering is '
        'not deterministic, which is worse than being positional')
