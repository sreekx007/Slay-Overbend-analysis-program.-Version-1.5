"""Every table in a profile artifact is written in the SAME world frame.

A profile writes the pipe (geometry), the attached structure (members) and
the rollers (stations) into one picture. The pipe does not ride on the axle
locus its radius is measured to -- it rides `r_roller + OD/2` above it --
and the geometry table has carried that lift since 6 Oct 2026. The members
table, added afterwards, did not, so an attached structure was written
0.5032 m below the pipe it is bolted to and its ZERO-LENGTH connectors
hung in space. Nothing solved was affected; the drawing was simply in two
frames at once (L131).

The invariant pinned here is the one that makes that impossible to repeat
and needs no eye to check it:

    A ZERO-LENGTH CONNECTOR LANDS ON THE PIPE.

It is checked in the reference configuration with no displacement, which
needs no Newton solve and so costs milliseconds: with `U = 0` the pipe
centreline and the connector are both wherever the frame says they are,
which is exactly what is being tested.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'rebuild'))
sys.path.insert(0, str(REPO / 'tools'))

from slay.data.materials import material                       # noqa: E402
from slay.define.archetypes import build_component_ils         # noqa: E402
from slay.report import profile as rprof                       # noqa: E402
from slay.solve.kernel import mesh_of_problem                  # noqa: E402
from slay.study import sweep                                   # noqa: E402

EA = ('ILS-EASB', 'ILS-EAST')
TON = 9806.65


def _reference(arch, R=85.0, spacing=9.0, tension_mt=100.0):
    """Model, mesh, problem and a ZERO displacement vector."""
    ils = build_component_ils(arch)
    OD = ils.assembly.pipe.OD_pipe
    L = ils.extent[1] - ils.extent[0]
    sc = sweep.scene_for(R=R, spacing=spacing, L_comp=L, OD=OD)
    s_centre = sweep.start_centre(sc, L)
    mesh_kw = {'emit_unenforced_conn_types': frozenset({'S'})}
    m = sweep.passage_model(sc, ils, s_centre=s_centre, **mesh_kw)
    p = sweep.repose(m, sc, shift=0.0, s_centre=s_centre, ils=ils,
                     tension=tension_mt * TON, material=material('j2'))
    ms, _mdl, _ix = mesh_of_problem(p)
    U = np.zeros(2 * len(p.nodes) + len(p.nodes))      # generous; see below
    # The kernel indexes dofs through `dof(ms, i, k)`; a vector long enough
    # for every node's every dof is all this needs, and zero everywhere.
    U = np.zeros(max(int(np.max([[rprof.dof(ms, n.index, k)
                                  for k in (0, 1)]
                                 for n in m.nodes])) + 1, 1))
    return sc, m, ms, U, p, OD, s_centre, ils


def _ctx():
    return {}


@pytest.mark.parametrize('arch', EA)
def test_a_zero_length_connector_lands_on_the_pipe(arch):
    sc, m, ms, U, p, OD, s_centre, ils = _reference(arch)
    off = rprof.contact_offset_of(sc, OD)
    assert off > 0.0, 'no roller radius: the test is not testing anything'

    geo = rprof.geometry_rows(sc, m, ms, U, ils, s_centre, OD, 0.0, 0, True,
                              _ctx(), n=1200)
    gx = np.array([r['x'] for r in geo], float)
    gy = np.array([r['y'] for r in geo], float)
    order = np.argsort(gx)
    gx, gy = gx[order], gy[order]

    mem = rprof.member_rows(p, m, ms, U, 0.0, 0, True, _ctx(),
                            contact_offset=off)
    conns = [r for r in mem if r['kind'] == 'connector']
    assert conns, f'{arch} has no connectors to check'
    for r in conns:
        assert abs(r['x_1'] - r['x_0']) < 1e-9, 'not a zero-length connector'
        pipe_y = float(np.interp(r['x_0'], gx, gy))
        assert abs(r['y_0'] - pipe_y) < 0.05, (
            f'{arch}: a zero-length connector at x = {r["x_0"]:.3f} is '
            f'{r["y_0"] - pipe_y:+.4f} m off the pipe centreline. The '
            f'members table is in a different frame from the geometry '
            f'table; the contact offset is {off:.4f} m.')


@pytest.mark.parametrize('arch', EA)
def test_the_members_table_moves_with_the_contact_offset(arch):
    """The offset is applied, not merely accepted as an argument."""
    sc, m, ms, U, p, OD, s_centre, ils = _reference(arch)
    off = rprof.contact_offset_of(sc, OD)
    a = rprof.member_rows(p, m, ms, U, 0.0, 0, True, _ctx(),
                          contact_offset=0.0)
    b = rprof.member_rows(p, m, ms, U, 0.0, 0, True, _ctx(),
                          contact_offset=off)
    assert a and len(a) == len(b)
    for ra, rb in zip(a, b):
        assert ra['y_0'] - rb['y_0'] == pytest.approx(off, abs=1e-12)
        assert ra['x_0'] == pytest.approx(rb['x_0'], abs=1e-12)


def test_the_contact_offset_is_r_roller_plus_half_a_diameter():
    sc, _m, _ms, _U, _p, OD, _sc2, _ils = _reference('ILS-EASB')
    radii = {st.radius for st in sc.stations if getattr(st, 'radius', None)}
    assert len(radii) == 1
    assert rprof.contact_offset_of(sc, OD) == pytest.approx(
        radii.pop() + OD / 2.0, abs=1e-12)
