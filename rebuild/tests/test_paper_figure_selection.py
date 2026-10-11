"""A profile's sections table holds more than one body. Split it first.

The `sections` table of a profile artifact carries the pipeline AND each
attached structure's own elements, under their own owner, and their x
ranges OVERLAP because a frame sits over the pipe it is bolted to. Read
unfiltered and sorted by x, the two interleave: a line plot zig-zags
between the pipe's strain and the frame's, and an interpolator built for
colour drags the pipe's contour toward the frame's near-zero values. On
the EA-ST case that produced apparent spikes either side of each connector
and a peak that looked displaced from it (L132).

`tools/plot_from_schema.py` has always filtered `owner == 'pipeline'`
before building its strain staircase. The paper's figure script borrowed
that file's drawing helpers and reimplemented its selection; these tests
pin the selection so the two cannot drift apart again.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'rebuild' / 'Papers'))

import make_figures as mf                                     # noqa: E402


class _Stub:
    """The two attributes the selection helpers touch, and nothing else."""

    def __init__(self, rows):
        self.sect = rows

    def at(self, rows, step=None):
        return [r for r in rows
                if step is None or int(float(r['step'])) == step]


def _row(owner, x0, strain, step=0, in_band='true'):
    return {'owner': owner, 'x_0': f'{x0}', 'x_1': f'{x0 + 1.0}',
            'strain': f'{strain}', 'moment': '0.0', 'step': f'{step}',
            'in_band': in_band}


# A frame's elements SPAN the pipe elements in x, which is the whole
# problem: sorting by x alone interleaves them.
ROWS = [_row('pipeline', 0.0, 0.001), _row('ST', 0.5, 0.00001),
        _row('pipeline', 1.0, 0.009), _row('ST', 1.5, 0.00002),
        _row('pipeline', 2.0, 0.002)]


def test_the_pipeline_series_excludes_the_attached_structure():
    got = mf.pipe_sections(_Stub(ROWS))
    assert [r['owner'] for r in got] == ['pipeline'] * 3
    assert [float(r['x_0']) for r in got] == [0.0, 1.0, 2.0]


def test_each_other_body_is_returned_under_its_own_owner():
    got = mf.body_sections(_Stub(ROWS))
    assert set(got) == {'ST'}
    assert [float(r['x_0']) for r in got['ST']] == [0.5, 1.5]


def test_the_colour_field_is_built_from_the_pipeline_alone():
    """Sampled between two pipe elements, the field must not dip toward
    the frame element that happens to sit there."""
    f, hi = mf.strain_at(_Stub(ROWS))
    assert hi == pytest.approx(0.9, abs=1e-9)        # the pipe's 0.009
    # Midway between the pipe elements at x 0.5 and 1.5 -- exactly where a
    # frame element sits. Unfiltered, this read the frame's 0.001%.
    assert float(f(1.0)) > 0.1


def test_a_single_body_table_is_unchanged_by_the_split():
    plain = [_row('pipeline', float(i), 0.001 * (i + 1)) for i in range(4)]
    assert len(mf.pipe_sections(_Stub(plain))) == 4
    assert mf.body_sections(_Stub(plain)) == {}


def test_the_repository_plotter_filters_the_same_way():
    """The rule lives in two files; this fails if one of them drops it."""
    src = (REPO / 'tools' / 'plot_from_schema.py').read_text()
    assert "== 'pipeline'" in src, (
        'tools/plot_from_schema.py no longer filters its strain rows by '
        'owner; make_figures.py still does, and the two figures of the '
        'same case will now disagree')
