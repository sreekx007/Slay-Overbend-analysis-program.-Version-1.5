"""The datum every offset in this program is measured from.

An offset body's depth `P_v` is documented as being measured from the pipe
CENTRELINE, and the lift it produces is `P_v - OD/2`. Nothing enforced
that. The question "is this measured from the centreline or from the bottom
of the pipe?" is a fair one to ask of any such figure or table, and the
answer has to be checkable rather than remembered -- an offset read from
the wrong datum is wrong by one pipe radius, which at 16 in is 203 mm and
looks entirely plausible.

Two properties are pinned here:

  THE DATUM. Plain pipe reports its contact at exactly `OD/2` below the
  axis, and an offset body reports `P_vt + P_v` on the same axis. Those two
  are only comparable if both are measured from the centreline, so the
  plain-pipe value being `OD/2` is what proves the datum.

  THE SCALING. `P_v` defaults to a multiple of the pipe's OWN diameter, not
  of the 16 in default the archetype library happens to be drawn at. A
  depth frozen at `4 x 0.4064` would be four diameters on a 16 in pipe and
  sixteen on a 6 in one.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'rebuild'))

import ils_builder as ib                                      # noqa: E402

FIXTURE = REPO / 'rebuild' / 'fixtures' / 'standard_ils_layouts.json'
OFFSET_ARCHETYPES = ('ILS-EASB', 'ILS-SH')


def _defn(arch):
    return {a['id']: a['definition']
            for a in json.loads(FIXTURE.read_text())['archetypes']}[arch]


def _build(arch, OD=None, **comp):
    d = copy.deepcopy(_defn(arch))
    if OD is not None:
        d['pipeline']['OD_pipe'] = OD
    d['components'][0].update(comp)
    return ib.build_ils(d)


@pytest.mark.parametrize('arch', OFFSET_ARCHETYPES)
def test_plain_pipe_contact_is_half_a_diameter_below_the_axis(arch):
    """Which is what makes the axis the centreline and not the pipe's
    bottom. If this ever reads 0.0, every offset in the program is being
    measured from the wrong place."""
    ils = _build(arch)
    OD = ils.assembly.pipe.OD_pipe
    far = ils.assembly.contact_at(ils.header[1])
    assert far.owner == 'pipe'
    assert far.y == pytest.approx(OD / 2.0, abs=1e-12)


def test_the_base_structure_depth_is_measured_from_the_centreline():
    """P_v straight down from the axis, and the lift is what is left of it
    after the pipe's own radius."""
    OD = 0.4064
    ils = _build('ILS-EASB', P_v=2.0 * OD)          # the published F2 case
    deep = ils.assembly.contact_at(0.0)
    assert deep.owner == 'GD-SB'
    assert deep.y == pytest.approx(2.0 * OD, abs=1e-12)
    assert deep.y - OD / 2.0 == pytest.approx(0.6096, abs=1e-9)


@pytest.mark.parametrize('OD', [0.1683, 0.2731, 0.4064, 0.8128])
def test_the_default_depth_scales_with_the_pipe_it_is_built_on(OD):
    """Not with the 16 in pipe the archetype library is drawn at."""
    d = copy.deepcopy(_defn('ILS-EASB'))
    d['pipeline']['OD_pipe'] = OD
    d['components'][0].pop('P_v', None)             # take the default
    ils = ib.build_ils(d)
    assert ils.components[0].P_v == pytest.approx(4.0 * OD, rel=1e-12)
    assert ils.assembly.contact_at(0.0).y == pytest.approx(4.0 * OD,
                                                           rel=1e-12)


@pytest.mark.parametrize('arch', OFFSET_ARCHETYPES)
def test_an_offset_body_is_deeper_than_the_pipe_it_holds(arch):
    """A body that claims contact must claim it BELOW the pipe's own wall,
    or it is not holding the pipe off anything."""
    ils = _build(arch)
    OD = ils.assembly.pipe.OD_pipe
    lo, hi = ils.extent
    deepest = max(ils.assembly.contact_at(lo + (hi - lo) * i / 200).y
                  for i in range(201))
    assert deepest > OD / 2.0
