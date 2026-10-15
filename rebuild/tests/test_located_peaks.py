"""Peaks must be LOCATED and owner-filtered. Tracker item 31.

THE ILS-SIMPLE TARGETS are the peak strain and the peak moment on two
owner-filtered regions -- the component body and the pipeline -- each with
WHERE it occurred, as a signed offset in diameters from the component
centre, enveloped over the whole passage. `region_peaks` reported none of
that and carried two defects besides, and the order matters because the
second hides the first:

  * NO OWNER FILTER. A band taken on arc span alone reads a STRUCTURE
    element as pipe wherever the two overlap -- measured on EA-SB F2 Case 1,
    whose frame line spans s 1.904 to 8.000 directly over the pipeline run.
    That is L132, found twice before: once in the paper's figures and once
    in my own diagnostic.
  * A SILENT ZERO. `ends.get(i, (0.0, 0.0))` returned a zero PAIR for an
    element it had no end data for, placing it at s = 0 and classifying it
    by where that happens to fall. Together with the missing filter this is
    how 74% of elements came to be misclassified in the withdrawn mesh-ladder
    finding: the numbers looked plausible because the fallback made them
    plausible.

AND ONE THING TO ASSERT RATHER THAN ASSUME: a located peak over ONE element
has nowhere to be located. It reports that element's centre whatever the
field does, so `n_elements` travels with every peak.
"""
from __future__ import annotations

import pytest

pytest.importorskip('numpy')

from slay.report import regions as rg                       # noqa: E402

OD = 0.4064
S_CENTRE = 10.0


class _Pos:
    def __init__(self, shift, strains, moments=()):
        self.shift = shift
        self.result = type('R', (), {'strains': strains,
                                     'moments': moments})()


class _Problem:
    def __init__(self, nodes, elements):
        self.nodes = nodes
        self.elements = elements


def _model():
    """A body of two elements, pipeline either side, and a frame element
    sitting ON the body's span -- the EA-SB geometry in miniature.

    s runs toward the stinger and x_local = s_centre - s runs toward the
    vessel, so the node at s = 9 is 1 m on the VESSEL side of the centre.
    """
    nodes = [(0, 8.0, 0.0), (1, 9.0, 0.0), (2, 10.0, 0.0), (3, 11.0, 0.0),
             (4, 12.0, 0.0), (5, 9.0, -0.5), (6, 11.0, -0.5)]
    elements = [
        (0, 0, 1, 'pipeline', 'pipeline'),     # pipe, vessel side
        (1, 1, 2, 'BODY', 'pipeline'),         # body, vessel half
        (2, 2, 3, 'BODY', 'pipeline'),         # body, stinger half
        (3, 3, 4, 'pipeline', 'pipeline'),     # pipe, stinger side
        (4, 5, 6, 'SB', 'SB:GD-SB@+0.0000:frame'),   # frame, OVER the body
    ]
    return _Problem(nodes, elements)


def _peaks(positions, problem=None):
    return rg.located_peaks(positions, problem or _model(),
                            body_owner='BODY', s_centre=S_CENTRE, OD=OD,
                            zone_s_max=1.0e9)


def test_a_frame_element_is_not_the_pipeline():
    """L132, as a gate. The frame carries ten times the strain of anything
    on the pipe and must not appear in either region."""
    pos = [_Pos(0.0, ((0, 8.5, 0.001), (1, 9.5, 0.002), (2, 10.5, 0.003),
                      (3, 11.5, 0.001), (4, 10.0, 0.030)))]
    out = _peaks(pos)
    assert out['C']['peak_strain'] == pytest.approx(0.003)
    assert out['P']['peak_strain'] == pytest.approx(0.001)
    assert out['C']['n_elements'] == 2
    assert out['P']['n_elements'] == 2, (
        'the frame element must not be counted as pipeline either -- a count '
        'that includes it makes an unmeasured region look measured')


def test_an_element_with_no_ends_RAISES():
    """The silent zero. An unknown element index placed itself at s = 0 and
    was classified by whatever lives there."""
    pos = [_Pos(0.0, ((99, 0.0, 0.05),))]
    with pytest.raises(KeyError, match='99'):
        _peaks(pos)


def test_the_location_is_signed_from_the_component_centre():
    """x_local = s_centre - s, positive toward the VESSEL -- the sense
    `simple.body_extent` and the plotter already use, which is what makes
    the sign carry the end."""
    pos = [_Pos(0.0, ((1, 9.5, 0.004), (2, 10.5, 0.001)))]
    out = _peaks(pos)
    # the vessel-side body element spans s 9..10, midpoint 9.5
    assert out['C']['strain_x_OD'] == pytest.approx((10.0 - 9.5) / OD)
    assert out['C']['strain_x_OD'] > 0, 'vessel side must read positive'
    pos = [_Pos(0.0, ((1, 9.5, 0.001), (2, 10.5, 0.004)))]
    assert _peaks(pos)['C']['strain_x_OD'] < 0, (
        'stinger side must read negative, or the sign carries nothing')


def test_the_moment_peak_is_its_own_maximum():
    """Not the moment at the strain peak. Past yield the M-kappa curve
    flattens and the two separate; the located peaks are what carry that."""
    pos = [_Pos(0.0,
                strains=((1, 9.5, 0.004), (2, 10.5, 0.001)),
                moments=((1, 9.5, 50.0), (2, 10.5, 900.0)))]
    out = _peaks(pos)
    assert out['C']['peak_strain'] == pytest.approx(0.004)
    assert out['C']['peak_moment'] == pytest.approx(900.0)
    assert out['C']['strain_x_OD'] > 0 > out['C']['moment_x_OD'], (
        'the two peaks are on opposite sides here and must report so')
    assert out['C']['strain_moment_gap_OD'] == pytest.approx(
        out['C']['strain_x_OD'] - out['C']['moment_x_OD'])


def test_the_envelope_is_over_every_position():
    """Max over positions, never a sum (G3), and the recorded step and shift
    are the ones the winner came from."""
    pos = [_Pos(0.0, ((1, 9.5, 0.002),)),
           _Pos(1.5, ((1, 9.5, 0.009),)),
           _Pos(3.0, ((1, 9.5, 0.004),))]
    out = _peaks(pos)
    assert out['C']['peak_strain'] == pytest.approx(0.009)
    assert out['C']['strain_step'] == 1
    assert out['C']['strain_shift'] == pytest.approx(1.5)


def test_a_one_element_region_says_so():
    """Ruling 2 floors the ILS-SIMPLE body at one element, so 31 of its 481
    components land here. The location is then the element centre whatever
    the field does, and the row must carry the means to see that."""
    nodes = [(0, 9.0, 0.0), (1, 11.0, 0.0)]
    p = _Problem(nodes, [(0, 0, 1, 'BODY', 'pipeline')])
    out = _peaks([_Pos(0.0, ((0, 10.0, 0.005),))], p)
    assert out['C']['n_elements'] == 1
    assert out['C']['strain_x_OD'] == pytest.approx(0.0)
    assert out['P']['measured'] is False
    assert out['P']['n_elements'] == 0


def test_an_empty_region_is_flagged_not_zeroed():
    """The same rule `body_peaks` and `region_peaks` already hold to."""
    out = _peaks([_Pos(0.0, ((1, 9.5, 0.004),))])
    assert out['C']['measured'] is True
    assert out['P']['measured'] is False, (
        'no pipeline strain was reported, so P is an absence, not a zero')
    assert out['P']['peak_strain'] == 0.0


def test_region_peaks_also_filters_on_owner():
    """The library's five-region scheme has the same exposure, and EA-SB is
    where it bites: its frame line runs s 1.904 to 8.000 over the pipe."""
    geom = rg.OffsetGeometry(
        owner='GD-SH', OD=OD, V=OD, lift_max=OD / 2,
        s_deep_cat=1.016, s_deep_ves=-1.016,
        s_cat_end=2.032, s_ves_end=-2.032)
    nodes = [(0, 0.5, 0.0), (1, -0.5, 0.0), (2, 0.5, -0.5), (3, -0.5, -0.5)]
    elements = [(0, 0, 1, 'pipeline', 'pipeline'),
                (1, 2, 3, 'SB', 'SB:GD-SB@+0.0000:frame')]
    p = _Problem(nodes, elements)
    pos = [_Pos(0.0, ((0, 0.0, 0.002), (1, 0.0, 0.050)))]
    out = rg.region_peaks(pos, p, geom, zone_s_max=1.0e9)
    assert out['X3']['peak_strain'] == pytest.approx(0.002), (
        'the frame element must not set a pipeline band peak')
    assert out['X3']['n_elements'] == 1


def test_region_peaks_raises_on_an_unknown_element():
    geom = rg.OffsetGeometry(
        owner='GD-SH', OD=OD, V=OD, lift_max=OD / 2,
        s_deep_cat=1.016, s_deep_ves=-1.016,
        s_cat_end=2.032, s_ves_end=-2.032)
    p = _Problem([(0, 0.5, 0.0), (1, -0.5, 0.0)],
                 [(0, 0, 1, 'pipeline', 'pipeline')])
    with pytest.raises(KeyError, match='77'):
        rg.region_peaks([_Pos(0.0, ((77, 0.0, 0.01),))], p,
                        geom, zone_s_max=1.0e9)
