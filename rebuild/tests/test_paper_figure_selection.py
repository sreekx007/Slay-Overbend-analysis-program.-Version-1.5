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

L133 added the other half. An EXTERNALLY ATTACHED body sits on the pipe
and the pipe is still there, which is what the filter above is for; a
THICKENED body REPLACES the pipe and the pipe is NOT there, so a field
built from the pipeline alone has a hole exactly where the component is
and an interpolator bridges it with the junction peaks either side. The
rule that satisfies both is layered: read the pipe where the pipe exists,
fall back to a body's own elements only where it does not.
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
    # s_station runs the other way from x, as it does in a real profile,
    # so a helper keyed on one cannot quietly be reading the other.
    return {'owner': owner, 'x_0': f'{x0}', 'x_1': f'{x0 + 1.0}',
            's_station_0': f'{-x0}', 's_station_1': f'{-(x0 + 1.0)}',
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


def test_the_colour_field_reads_the_pipe_where_the_pipe_is_there():
    """An attached frame overlaps the pipe in x and in station. The wall
    drawn there is the PIPE's wall, so it takes the PIPE's strain."""
    f, hi = mf.strain_at(_Stub(ROWS))
    assert hi == pytest.approx(0.9, abs=1e-9)        # the pipe's 0.009
    # Inside the pipe element at x 1..2, which the frame element at
    # x 1.5..2.5 also covers. Unfiltered, this read the frame's 0.002%.
    assert float(f(-1.5)) == pytest.approx(0.9, abs=1e-9)


# A THICKENED body is the other case: it replaces the pipe, so the
# pipeline's own elements stop at one junction and resume at the other.
REPLACED = [_row('pipeline', 0.0, 0.009), _row('TP', 1.0, 0.0008),
            _row('TP', 2.0, 0.0009), _row('pipeline', 3.0, 0.008)]


def test_the_field_over_a_replacing_body_takes_that_body_own_strain():
    f, hi = mf.strain_at(_Stub(REPLACED))
    # Mid-body. Before L133 the pipeline-only field bridged the junction
    # peaks and painted this at about 0.85%.
    assert float(f(-2.0)) == pytest.approx(0.08, abs=1e-9)
    assert float(f(-2.5)) == pytest.approx(0.09, abs=1e-9)
    assert hi == pytest.approx(0.9, abs=1e-9)


def test_the_field_steps_at_a_junction_rather_than_ramping():
    """A strain STEPS across a section change; the lookup is piecewise
    constant, so no sample between two elements takes a blended value."""
    f, _hi = mf.strain_at(_Stub(REPLACED))
    assert float(f(-0.5)) == pytest.approx(0.9, abs=1e-9)   # last pipe
    assert float(f(-1.5)) == pytest.approx(0.08, abs=1e-9)  # first body


def test_the_pipeline_line_is_cut_where_the_body_replaces_it():
    """The line plot has the same hole, and must show it as a hole."""
    import math
    x, e = mf.pipe_series(mf.pipe_sections(_Stub(REPLACED)))
    assert len(x) == 3                              # two points and a gap
    assert math.isnan(x[1]) and math.isnan(e[1])
    assert [round(v, 6) for v in (x[0], x[2])] == [0.5, 3.5]


def test_an_unbroken_pipeline_is_not_cut():
    rows = mf.pipe_sections(_Stub([_row('pipeline', float(i), 0.001)
                                   for i in range(4)]))
    x, _e = mf.pipe_series(rows)
    assert len(x) == 4 and not any(v != v for v in x)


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
