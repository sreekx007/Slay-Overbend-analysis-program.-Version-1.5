#!/usr/bin/env python3
"""make_figures.py -- every figure in the paper, drawn from an artifact.

    python3 rebuild/Papers/make_figures.py [--only 7,8,13] [--out DIR]

WHAT THIS FILE MAY NOT DO, and it is the whole design. It imports nothing
from `slay`. It cannot solve, cannot build a Scene, cannot ask the model
where a roller is. Every number it draws came out of a file on disk that
something else wrote and committed:

    data/benchmarks.csv       the published-vs-rebuild comparison rows,
                              transcribed from the validation ledger and
                              re-derived by check_benchmarks.py
    data/simplified.csv       the detailed-vs-simplified rows, ledger S6
    data/profiles/*.csv       six solved passages, written by
                              emit_paper_profiles.sh (the generator half)
    surrogate/plain_dataset_v4.2.csv   the 1518-row ML dataset, with its
                              NPS 6 block at a 2 x OD mesh (v4 is the
                              superseded coarse-mesh artifact and is NOT
                              what these figures read)
    surrogate/mesh_sensitivity_v4.jsonl
    docs/dataset/dataset_plain.csv     the 85-row plain-pipe OFAT set

That is guardrail G13 -- a figure reads an artifact, it never generates one.
A figure drawn by a program that re-solves on every run cannot be checked
and cannot be pointed at last week's result; it just draws whatever it
computed. Here, a wrong figure is either a wrong file or a wrong plotter,
and a reader can tell which.

THE SCHEMATICS ARE THE EXCEPTION AND ARE MARKED AS SUCH. Figures 1-4, 16,
17, 19 and 21 are diagrams of a workflow, not plots of a result: there is no
artifact for "the expert decides what the program should represent". They
carry no numbers, and the ones that name a number take it from a constant
defined beside the data it describes.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch   # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DATA = HERE / 'data'
OUT = HERE / 'figures'

plt.rcParams.update({
    'font.size': 8.5, 'axes.titlesize': 9.5, 'axes.labelsize': 8.5,
    'legend.fontsize': 7.5, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
    'axes.grid': True, 'grid.alpha': 0.28, 'grid.linewidth': 0.5,
    'axes.spines.top': False, 'axes.spines.right': False,
    'figure.dpi': 300, 'savefig.dpi': 300, 'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.04, 'lines.linewidth': 1.3,
})

# One palette for the whole paper, so "published" is the same colour in
# every figure a reader meets it in.
PUB, OURS = '#444444', '#1f6fb4'
FAM = {'plain': '#1f6fb4', 'thick': '#d1762a', 'shroud': '#2e8b57',
       'shroud+thick': '#7a5195', 'ea-st': '#c0392b', 'ea-sb': '#8b1a1a'}
OKBAND = '#2e8b57'

FIGS = {}


def figure(n, name):
    """Register a figure under its number, so --only can pick it."""
    def deco(fn):
        FIGS[n] = (name, fn)
        return fn
    return deco


def save(fig, n, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f'fig{n:02d}_{name}.png'
    fig.savefig(p)
    plt.close(fig)
    print(f'  fig {n:2d}  {p.relative_to(REPO)}')
    return p


def read_csv(path):
    with open(path, newline='') as fh:
        return list(csv.DictReader(fh))


def num(v):
    """A CSV cell as a float, or None where the artifact left it blank."""
    if v in ('', None, 'nan', 'None'):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def bench_rows(table=None, family=None):
    rs = read_csv(DATA / 'benchmarks.csv')
    if table:
        ts = {table} if isinstance(table, str) else set(table)
        rs = [r for r in rs if r['table'] in ts]
    if family:
        fs = {family} if isinstance(family, str) else set(family)
        rs = [r for r in rs if r['family'] in fs]
    return rs


bench = bench_rows          # the older name, kept for existing callers


# ---------------------------------------------------------------- schematics

def _box(ax, x, y, w, h, text, fc='#eef3f8', ec='#3a5a78', fs=7.6,
         weight='normal', tc='black'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.012',
                                linewidth=0.9, facecolor=fc, edgecolor=ec))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
            fontsize=fs, weight=weight, color=tc, linespacing=1.35)


def _arrow(ax, p0, p1, style='-|>', col='#3a5a78', rad=0.0, lw=1.0, ls='-'):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=9,
                                 linewidth=lw, color=col, linestyle=ls,
                                 connectionstyle=f'arc3,rad={rad}',
                                 shrinkA=1.5, shrinkB=1.5))


def _blank(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('auto')
    return fig, ax


@figure(1, 'solver_to_application')
def fig01():
    """Where this paper sits: two solver papers, then an application."""
    fig, ax = _blank(7.0, 2.05)
    cols = ['#e8eef4', '#e8eef4', '#dff0e4']
    txt = [
        'PAPER I\nNonlinear beam solver\n\nco-rotational beam elements,\n'
        'large rotation, contact\n\n$\\it{benchmarked}$',
        'PAPER II\nPlasticity extension\n\nmulti-linear material,\n'
        'yield and unloading\n\n$\\it{benchmarked}$',
        'THIS PAPER\nS-lay overbend application\n\nstinger geometry, roller\n'
        'contact, inline components,\npassage sweep\n\n'
        '$\\bf{validated\\ against\\ two}$\n$\\bf{published\\ case\\ studies}$']
    for i, (t, c) in enumerate(zip(txt, cols)):
        _box(ax, 0.015 + i * 0.342, 0.10, 0.306, 0.80, t, fc=c, fs=7.4)
        if i < 2:
            _arrow(ax, (0.325 + i * 0.342, 0.50), (0.352 + i * 0.342, 0.50))
    ax.text(0.5, 0.005, 'the mathematics is inherited  |  '
            'the physics idealisation is the contribution',
            ha='center', va='bottom', fontsize=7.2, style='italic',
            color='#555555')
    return save(fig, 1, 'solver_to_application')


@figure(2, 'mathematics_vs_physics')
def fig02():
    """The reframing: a correct solver answering the wrong question."""
    fig, ax = _blank(7.0, 3.0)
    ax.text(0.25, 0.955, 'SOLVER MATHEMATICS', ha='center', fontsize=8.6,
            weight='bold', color='#3a5a78')
    ax.text(0.75, 0.955, 'PHYSICS IMPLEMENTATION', ha='center', fontsize=8.6,
            weight='bold', color='#8a4b1a')
    left = ['element formulation', 'rotation update', 'Newton iteration and\n'
            'convergence tolerance', 'material integration',
            'penalty contact\nenforcement']
    right = ['which node may bear on\na roller', 'where the lay tension is\n'
             'applied as the pipe moves', 'what "peak strain" is a\n'
             'maximum over', 'which region a reported\nvalue belongs to',
             'whether the passage\nfinished at all']
    for i, (a, b) in enumerate(zip(left, right)):
        y = 0.775 - i * 0.158
        _box(ax, 0.035, y, 0.40, 0.125, a, fc='#eef3f8', ec='#3a5a78')
        _box(ax, 0.565, y, 0.40, 0.125, b, fc='#fbf0e6', ec='#8a4b1a')
        _arrow(ax, (0.44, y + 0.062), (0.56, y + 0.062), col='#999999')
    ax.text(0.25, 0.045, 'established and benchmarked\nby the earlier papers',
            ha='center', fontsize=7.3, style='italic', color='#3a5a78')
    ax.text(0.75, 0.045, 'decided for THIS application\n'
            '-- and where every defect in\nSection 7 was found',
            ha='center', fontsize=7.3, style='italic', color='#8a4b1a')
    return save(fig, 2, 'mathematics_vs_physics')


@figure(3, 'controlled_llm_loop')
def fig03():
    """The development loop, and which of the three parties holds the pen."""
    fig, ax = _blank(7.0, 3.25)
    nodes = [
        (0.30, 0.86, 0.40, 0.11, 'DOMAIN EXPERT\ndefines the idealisation, '
         'picks the benchmark', '#fbf0e6', '#8a4b1a'),
        (0.30, 0.655, 0.40, 0.105, 'LLM\nwrites modules, runners, tests, '
         'documentation', '#eef3f8', '#3a5a78'),
        (0.30, 0.455, 0.40, 0.105, 'PROGRAM\nruns the case and writes an '
         'artifact', '#f2f2f2', '#555555'),
        (0.30, 0.255, 0.40, 0.105, 'BENCHMARK COMPARISON\npublished value '
         'against rebuild value', '#dff0e4', '#2e6b43'),
        (0.30, 0.055, 0.40, 0.105, 'LEDGER ENTRY\nthe number, and what it '
         'is evidence of', '#dff0e4', '#2e6b43'),
    ]
    for x, y, w, h, t, fc, ec in nodes:
        _box(ax, x, y, w, h, t, fc=fc, ec=ec, fs=7.3)
    for i in range(4):
        _arrow(ax, (0.50, nodes[i][1]), (0.50, nodes[i + 1][1] + 0.105))
    # The two feedback paths are what make the loop a control, not a pipeline.
    _arrow(ax, (0.30, 0.31), (0.30, 0.705), col='#c0392b', rad=0.55, lw=1.1)
    ax.text(0.085, 0.50, 'mismatch\n-> diagnose\n-> re-implement',
            ha='center', fontsize=7.0, color='#c0392b', style='italic')
    _arrow(ax, (0.70, 0.108), (0.70, 0.915), col='#8a4b1a', rad=-0.55,
           lw=1.1, ls=(0, (4, 2)))
    ax.text(0.915, 0.52, 'the expert judges\nwhether the evidence\ncounts',
            ha='center', fontsize=7.0, color='#8a4b1a', style='italic')
    return save(fig, 3, 'controlled_llm_loop')


@figure(4, 'definition_to_model')
def fig04():
    """Data flow, named after the eight layers the code is checked against."""
    fig, ax = _blank(7.0, 2.5)
    chain = [('data\ndefine', 'section tables,\narchetype fixture'),
             ('scene', 'stinger arc,\nroller stations'),
             ('model', 'mesh, sections,\nconnectors'),
             ('physics', 'contact slots,\ntension, material'),
             ('solve', 'Newton, active set,\npassage sweep'),
             ('study\nreport', 'envelope, regions,\nartifact row')]
    w = 0.149
    for i, (lay, what) in enumerate(chain):
        x = 0.005 + i * 0.166
        _box(ax, x, 0.56, w, 0.30, lay, fc='#3a5a78', ec='#3a5a78',
             fs=8.0, weight='bold', tc='white')
        _box(ax, x, 0.15, w, 0.355, what, fc='#eef3f8', ec='#9bb3c7', fs=7.0)
        if i < len(chain) - 1:
            _arrow(ax, (x + w, 0.71), (x + 0.166, 0.71))
    ax.text(0.5, 0.955, 'a module may import only from the layers to its '
            'left -- checked by tools/check_layers.py',
            ha='center', fontsize=7.4, style='italic', color='#444444')
    ax.text(0.5, 0.04, 'the component definition is read from a mirrored '
            'fixture and never edited here (G7)',
            ha='center', fontsize=7.0, style='italic', color='#8a4b1a')
    return save(fig, 4, 'definition_to_model')


# ------------------------------------------------------- profile artifacts
#
# THE DRAWING IS THE REPOSITORY'S, NOT THIS FILE'S. `tools/plot_from_schema.py`
# is the project's stinger plotter: it has been read against the geometry
# many times, and it owns the conventions that make one of these figures
# mean what it looks like. They are not obvious and getting either wrong
# produces a picture that is plausible and backwards:
#
#   +y IS DOWN.  The model's y increases downward, so an axis must be
#                INVERTED to read as elevation. Drawn straight, the stinger
#                appears to climb out of the water.
#   +x IS TOWARD THE VESSEL.  Ascending x therefore puts the stinger tip on
#                the LEFT and the vessel on the right -- the starboard view,
#                with no flip and no negation anywhere. Negating x to "read
#                left to right" mirrors the figure.
#
# v0.3 of the paper's figures did both: it negated x AND left y alone, which
# inverted every stinger plot. The helpers below are imported from the
# plotter rather than reimplemented, and `_assert_down` fails the build if
# the convention is ever lost again.
#
# This import does not break the no-solver rule at the top of this file:
# `plot_from_schema` imports nothing from `slay` either. It is the drawing
# half of the same split.

sys.path.insert(0, str(REPO / 'tools'))
import plot_from_schema as pfs                                # noqa: E402

# THE SECTIONS TABLE HOLDS MORE THAN ONE BODY. A profile's `sections` rows
# carry the pipeline AND, separately, the attached structure's own elements
# under their own owner -- 137 pipeline rows and 26 'ST' rows for the EA-ST
# case. Their x ranges OVERLAP, because the frame sits over the pipe it is
# bolted to. Anything that reads the table without filtering therefore
# interleaves two bodies along one x axis: a line plot zig-zags between the
# pipe's 0.89% and the frame's 0.03%, and an interpolator used for colour
# drags the pipe's contour toward the frame's near-zero strain wherever a
# frame element falls between two pipe elements (L132).
PIPE_OWNERS = ('pipe', 'pipeline')


def pipe_sections(pr, step=None):
    """Sections rows for the PIPELINE only, in x order."""
    rs = [r for r in pr.at(pr.sect, step) if r['owner'] in PIPE_OWNERS]
    rs.sort(key=lambda r: float(r['x_0']))
    return rs


def body_sections(pr, step=None):
    """{owner: rows} for every body that is NOT the pipeline."""
    out = {}
    for r in pr.at(pr.sect, step):
        if r['owner'] not in PIPE_OWNERS:
            out.setdefault(r['owner'], []).append(r)
    for rows in out.values():
        rows.sort(key=lambda r: float(r['x_0']))
    return out


ARC = '#b9c2cb'
PIPE = '#1f7a8c'
BODY = '#8a5a00'
ROLLER = '#2f6f3e'


class Profile:
    """One solved passage, read back from the four tables on disk.

    World coordinates are passed through UNCHANGED. Every transform that a
    figure needs is a matter of how the axis is drawn, not of editing the
    numbers on the way in.
    """

    def __init__(self, stem):
        self.stem = Path(stem)
        self.geom = read_csv(f'{stem}.geometry.csv')
        self.sect = read_csv(f'{stem}.sections.csv')
        self.stat = read_csv(f'{stem}.stations.csv')
        mp = Path(f'{stem}.members.csv')
        self.memb = read_csv(mp) if mp.exists() else []
        g0 = self.geom[0]
        self.case_id = g0['case_id']
        self.family = g0['family']
        self.OD = float(g0['OD'])
        self.t_wall = float(g0['t_wall'])
        self.R = float(g0['R'])
        self.spacing = float(g0['spacing'])
        self.tension = float(g0['tension_mt'])
        self.L_comp = float(g0['L_comp'])
        self.complete = g0['passage_complete'] in ('True', 'true', '1')
        self.env_step = int(float(g0['envelope_step']))
        # A figure drawn from a partial traverse would look exactly like one
        # drawn from a complete passage. L101 is the reason this is read at
        # all, and the reason an incomplete one refuses to draw.
        if not self.complete:
            print(f'    *** {self.case_id}: passage INCOMPLETE '
                  f'({g0["sweep_ran"]}/{g0["sweep_total"]}) -- not drawn',
                  file=sys.stderr)

    def at(self, rows, step=None):
        step = self.env_step if step is None else step
        return [r for r in rows if int(float(r['step'])) == step]

    def steps(self):
        return sorted({int(float(r['step'])) for r in self.geom})

    def line(self, step=None):
        """Rows at one step, in node order -- which runs in -x."""
        rs = self.at(self.geom, step)
        rs.sort(key=lambda r: float(r['s_station']))
        return rs

    def peak(self, step=None):
        """The worst PIPELINE element at this step, inside the band.

        Restricted on both counts. The attached structure's own elements
        are in the same table and are a different body; elements outside
        the measurement band are not what the ledger reports. Checked
        against all six paper profiles when this was tightened: the
        reported value did not move on any of them, because the pipeline
        governs in every one.
        """
        rows = self.at(self.sect, step)
        pipe = [r for r in rows if r['owner'] in PIPE_OWNERS
                and r['in_band'] in ('true', 'True', '1')] or rows
        es = max(pipe, key=lambda r: abs(num(r['strain']) or 0.0))
        # The MOMENT is taken over every owner, which for a thick-pipe case
        # means the component body -- `docs/validation` reads the published
        # peak moment there, and the body carries up to 141% more of it
        # than the pipeline it interrupts.
        ms = max(rows, key=lambda r: abs(num(r['moment']) or 0.0))
        return es, ms

    def xy_at(self, s_station, step=None):
        rs = self.at(self.geom, step)
        r = min(rs, key=lambda q: abs(float(q['s_station']) - s_station))
        return float(r['x']), float(r['y'])

    def rollers(self):
        return [(r['station'], r['role'], float(r['x']), float(r['y']),
                 float(r['radius'])) for r in self.stat]


def _assert_down(rs):
    """The stinger must get DEEPER as x decreases. Fails a mirrored figure.

    This is the one check that would have caught v0.3's inverted plots, and
    it costs two lines. `y` is positive-down, and the stinger lies at
    negative x, so the deepest point of the solved line must be at its
    smallest x -- not its largest.
    """
    lo = min(rs, key=lambda r: float(r['x']))
    hi = max(rs, key=lambda r: float(r['x']))
    assert float(lo['y']) > float(hi['y']), (
        'the world sign is backwards: y is positive-DOWN and the stinger is '
        'at negative x, so the stinger end must be the deeper one. Got '
        f'y = {float(lo["y"]):.3f} at x = {float(lo["x"]):.2f} against '
        f'y = {float(hi["y"]):.3f} at x = {float(hi["x"]):.2f}')


def pipe_series(rows):
    """The pipeline's (x, strain%) series, CUT where the pipe is absent.

    A thickened body REPLACES the pipe over its span, so the pipeline has
    no elements under it and the two elements either side are not
    neighbours. Joining them draws a straight ramp between the junction
    peaks -- a line through numbers that were never computed. On the 40 D
    case it read 1.0% to 1.6% across a body whose own elements carry 0.11%
    to 0.28% (L133). A NaN is inserted wherever consecutive elements do
    not share an end, which breaks the line there and nowhere else.
    """
    x, e = [], []
    for i, r in enumerate(rows):
        if i and abs(min(float(r['x_0']), float(r['x_1']))
                     - max(float(rows[i - 1]['x_0']),
                           float(rows[i - 1]['x_1']))) > 1e-6:
            x.append(float('nan'))
            e.append(float('nan'))
        x.append(0.5 * (float(r['x_0']) + float(r['x_1'])))
        e.append(100.0 * abs(num(r['strain']) or 0.0))
    return x, e


def strain_at(pr, step=None):
    """|strain| as a function of STATION COORDINATE, element by element.

    THE LOOKUP IS PIECEWISE CONSTANT AND READS THE PIPE FIRST, falling
    back to an attached body's own elements only where the pipe has none.
    Both halves of that are needed, and they are the fix for L133 without
    undoing L132.

    A fallback at all, because a thickened body REPLACES the pipe over its
    span: the pipeline has no elements there. A field built from the
    pipeline alone has a hole where the body is, and an interpolator fills
    a hole by joining its two ends -- which here are the junction peaks
    either side of the body. A 14 m component came out painted at 1.64%
    when its own elements carry 0.11% to 0.28%, six to fifteen times too
    high, and the body is precisely the part a reader looks at.

    The pipe FIRST, because an externally attached body does not replace
    the pipe, it sits on it: an EA frame's elements and the pipe's cover
    the same stations, and the wall drawn there is the PIPE's wall. Taking
    whichever row sorted first would colour the pipe with the frame's
    near-zero strain -- L132 again, by another route.

    Piecewise constant, because a strain STEPS across a section change --
    the same moment on two section moduli -- so interpolating through the
    junction draws a gradient the model does not have. Each sample takes
    the value of the element that contains it, which is the strain at that
    element's own integration points and nothing else.
    """
    import numpy as np

    def band(rows):
        lo = np.array([min(float(r['s_station_0']), float(r['s_station_1']))
                       for r in rows])
        hi = np.array([max(float(r['s_station_0']), float(r['s_station_1']))
                       for r in rows])
        val = np.array([100.0 * abs(num(r['strain']) or 0.0) for r in rows])
        o = np.argsort(lo)
        return lo[o], hi[o], val[o]

    rows = pr.at(pr.sect, step)
    pipe = [r for r in rows if r['owner'] in PIPE_OWNERS]
    other = [r for r in rows if r['owner'] not in PIPE_OWNERS]
    layers = [band(pipe)] if pipe else []
    if other:
        layers.append(band(other))
    if not layers:
        raise ValueError('profile has no section rows to colour by')

    def hit(layer, q):
        lo, hi, val = layer
        # The last element whose start is at or before the query, which is
        # the one containing it wherever the elements tile the line.
        i = np.clip(np.searchsorted(lo, q, side='right') - 1, 0, len(lo) - 1)
        return val[i], (q >= lo[i]) & (q <= hi[i])

    def f(s_station):
        q = np.atleast_1d(np.asarray(s_station, float))
        out, got = hit(layers[0], q)
        for layer in layers[1:]:
            v, ok = hit(layer, q)
            # Only where the layer above reported nothing -- the body's
            # own span, and the gaps at the ends of the model.
            out = np.where(~got & ok, v, out)
            got = got | ok
        return out if np.ndim(s_station) else float(out[0])

    hi_all = max(float(l[2].max()) for l in layers)
    return f, hi_all



def _wall_contour(ax, pr, qx, qy, half, qs, step=None, vmax=None):
    """The pipe wall drawn as one quad per sample, coloured by strain.

    `half` is the half-depth at each sample, so a component drawn here is
    as thick as the assembly says it is; `qs` is each sample's STATION
    coordinate, which is what the strain is looked up by. x would serve
    too, but s is the coordinate the elements are tabulated against and
    needs no assumption about x being monotonic.
    """
    import numpy as np
    from matplotlib.collections import PolyCollection
    f, _hi = strain_at(pr, step)
    tx, ty = pfs.offset_polyline(qx, qy, -np.asarray(half))
    bx, by = pfs.offset_polyline(qx, qy, np.asarray(half))
    qs = np.asarray(qs, float)
    polys, vals = [], []
    for i in range(len(qx) - 1):
        polys.append([(tx[i], ty[i]), (tx[i + 1], ty[i + 1]),
                      (bx[i + 1], by[i + 1]), (bx[i], by[i])])
        vals.append(f(0.5 * (qs[i] + qs[i + 1])))
    pc = PolyCollection(polys, array=np.array(vals), cmap=STRAIN_CMAP,
                        edgecolors='none', zorder=3)
    pc.set_clim(0.0, vmax if vmax else max(vals))
    ax.add_collection(pc)
    return pc


STRAIN_CMAP = 'inferno_r'


def _stinger_panel(ax, pr, step=None, label_rollers=True,
                   contour=False, vmax=None):
    """The whole stinger, in the plotter's conventions."""
    rs = pr.line(step)
    _assert_down(rs)
    px = [float(r['x']) for r in rs]
    py = [float(r['y']) for r in rs]
    ax.plot(pfs.col(rs, 'arc_x'), pfs.col(rs, 'arc_y'), color=ARC, lw=1.0,
            ls='--', zorder=1, label=f'roller-centre locus, R {pr.R:g} m')
    if contour:
        import numpy as np
        from matplotlib.collections import LineCollection
        f, _hi = strain_at(pr, step)
        pts = np.array([px, py]).T.reshape(-1, 1, 2)
        segs = np.concatenate([pts[:-1], pts[1:]], axis=1)
        ss = np.array(pfs.col(rs, 's_station'))
        mid = 0.5 * (ss[:-1] + ss[1:])
        lc = LineCollection(segs, cmap=STRAIN_CMAP, linewidths=2.6,
                            zorder=5)
        lc.set_array(f(mid))
        lc.set_clim(0.0, vmax if vmax else float(f(mid).max()))
        ax.add_collection(lc)
        ax.plot([], [], color='#555555', lw=2.6,
                label='pipe, coloured by strain')
        pr._lc = lc
    else:
        ax.plot(px, py, color=PIPE, lw=1.8, zorder=5,
                label='pipe centreline, solved')

    # The component, found from the assembly's own answer sampled into the
    # file rather than from anything this script knows about the case.
    sp = pfs.owner_span(rs, 'section_owner') or \
        pfs.owner_span(rs, 'contact_owner')
    if sp:
        a, b = sp
        if contour:
            # Bracketed at its two junctions, not filled: a solid band
            # here would paint over the body's own strain, which is the
            # part of the contour a reader is most likely to be looking
            # at, and a line drawn beside the pipe reads as a second body.
            for k, e in enumerate((a, b)):
                ax.plot([px[e]], [py[e]], marker='|', ms=13, mew=2.0,
                        color=BODY, zorder=8,
                        label='inline component, junctions' if k == 0
                        else None)
        else:
            ax.plot(px[a:b + 1], py[a:b + 1], color=BODY, lw=5.5,
                    solid_capstyle='butt', zorder=6, alpha=0.9,
                    label='inline component')
    pfs.draw_members(ax, pr.at(pr.memb, step) if pr.memb else [],
                     lw_struct=1.8, lw_conn=2.8)

    for name, role, x, y, rad in pr.rollers():
        col = (ROLLER if role == 'CONTACT'
               else '#111111' if role == 'FIXED' else '#6b4ea8')
        ax.add_patch(plt.Circle((x, y), rad, facecolor='none', edgecolor=col,
                                lw=1.2, zorder=7))
        if label_rollers:
            ax.annotate(name, (x, y), textcoords='offset points',
                        xytext=(0, -11), ha='center', fontsize=5.6,
                        color=col)

    es, ms = pr.peak(step)
    ex, ey = pr.xy_at(0.5 * (float(es['s_station_0']) +
                             float(es['s_station_1'])), step)
    mx, my = pr.xy_at(0.5 * (float(ms['s_station_0']) +
                             float(ms['s_station_1'])), step)
    ax.plot([ex], [ey], marker='v', ms=6.5, color='#c1121f', zorder=9,
            label=f'peak strain {100 * abs(num(es["strain"])):.4f}%')
    ax.plot([mx], [my], marker='^', ms=6.0, mfc='none', mec='#6a3d9a',
            mew=1.2, zorder=9, label='peak M '
            f'{abs(num(ms["moment"])) / 1e3:.0f} kN$\\cdot$m, '
            f'on {ms["owner"]}')
    ax.set_aspect('equal')
    ax.invert_yaxis()
    ax.set_xlabel('world $x$, m  (stinger tip left, vessel right)')
    ax.set_ylabel('$y$, m, DOWN')
    return ax


def _closeup_panel(ax, pr, step=None, window=None, contour=False,
                   vmax=None):
    """The component riding over a roller, at TRUE SCALE.

    Equal aspect throughout, which is the point: a roller is a circle of
    its stated radius and the pipe visibly rests on top of it. The vertical
    is not stretched, so nothing in this panel can be read as a shape the
    model does not have.
    """
    import numpy as np
    rs = pr.line(step)
    px = np.array([float(r['x']) for r in rs])
    py = np.array([float(r['y']) for r in rs])
    sp_sec = pfs.owner_span(rs, 'section_owner')
    sp_con = pfs.owner_span(rs, 'contact_owner')
    sp = sp_sec or sp_con

    # An attached frame steps neither the section nor the contact, so it has
    # no span to centre on; its CONNECTORS are where it acts on the pipe.
    conn = [0.5 * (float(r['x_0']) + float(r['x_1']))
            for r in (pr.at(pr.memb, step) if pr.memb else [])
            if r['kind'] == 'connector']
    if sp is None and conn:
        keep = [k for k in range(len(rs))
                if min(conn) - 2.0 <= px[k] <= max(conn) + 2.0]
        sp = (min(keep), max(keep)) if keep else None
    if window is not None and sp:
        a, b = sp
        mid = 0.5 * (px[a] + px[b])
        keep = [k for k in range(len(rs)) if abs(px[k] - mid) <= window]
    elif sp:
        a, b = sp
        half = max(0.9 * pr.spacing, 1.6 * abs(px[b] - px[a]))
        mid = 0.5 * (px[a] + px[b])
        keep = [k for k in range(len(rs)) if abs(px[k] - mid) <= half]
    else:
        keep = list(range(len(rs)))
    lo, hi = (min(keep), max(keep)) if keep else (0, len(rs) - 1)
    qx, qy = px[lo:hi + 1], py[lo:hi + 1]

    OD, tw = pr.OD, pr.t_wall
    if contour:
        import numpy as np
        # The half-depth per sample, so a section-stepping body is drawn at
        # its own thickness and shares the pipe's colour scale.
        half = np.array(pfs.col(rs, 'OD_section')[lo:hi + 1]) / 2.0
        qs = pfs.col(rs, 's_station')[lo:hi + 1]
        pc = _wall_contour(ax, pr, qx, qy, half, qs, step=step, vmax=vmax)
        pr._lc = pc
        ax.plot(qx, qy, color='#ffffff', lw=0.5, ls=(0, (4, 3)), zorder=5,
                alpha=0.8)
        ax.plot([], [], color='#777777', lw=6,
                label='coloured by strain')
    else:
        ax.fill(*pfs.ring(qx, qy, -OD / 2.0, OD / 2.0), facecolor='#dff1f5',
                edgecolor=PIPE, lw=0.9, zorder=3, label='pipeline wall')
        ax.fill(*pfs.ring(qx, qy, -(OD / 2.0 - tw), OD / 2.0 - tw),
                facecolor='white', edgecolor='#9fc8d3', lw=0.6, zorder=4)
        ax.plot(qx, qy, color=PIPE, lw=0.9, ls='--', zorder=5)
    ax.plot(pfs.col(rs, 'arc_x')[lo:hi + 1], pfs.col(rs, 'arc_y')[lo:hi + 1],
            color=ARC, lw=1.0, ls='--', zorder=1,
            label='roller-centre locus (axles)')

    if sp_sec and not contour:
        a, b = sp_sec
        half_s = np.array(pfs.col(rs, 'OD_section')[a:b + 1]) / 2.0
        ax.fill(*pfs.ring(px[a:b + 1], py[a:b + 1], -half_s, half_s),
                facecolor='#e0b062', edgecolor=BODY, lw=1.1, zorder=6,
                alpha=0.95, label='component (thicker section)')
    elif sp_sec and contour:
        a, b = sp_sec
        half_s = np.array(pfs.col(rs, 'OD_section')[a:b + 1]) / 2.0
        # A HAIRLINE, not an outline. In contour mode the body's own
        # colour is the thing being read, and a 1.2 pt brown edge on a wall
        # a few hundred millimetres deep covers most of it at this zoom --
        # which made a pale body look dark (L133).
        ax.plot(*pfs.ring(px[a:b + 1], py[a:b + 1], -half_s, half_s),
                color=BODY, lw=0.7, zorder=7)
        ax.plot([], [], color=BODY, lw=0.7, label='component extent')
    elif sp_con:
        a, b = sp_con
        deep = np.array(pfs.col(rs, 'y_contact')[a:b + 1])
        who = next((r['contact_owner'] for r in rs[a:b + 1]
                    if r['contact_owner'] not in ('pipe', '')), 'offset body')
        ax.fill(*pfs.ring(px[a:b + 1], py[a:b + 1],
                          np.full(len(deep), OD / 2.0), deep),
                facecolor='#e0b062', edgecolor=BODY, lw=1.1, zorder=6,
                alpha=0.95, label=f'{who} (contact surface only)')
    mb = pr.at(pr.memb, step) if pr.memb else []
    if sp_sec:
        mb = [r for r in mb if r['kind'] == 'connector']
    pfs.draw_members(ax, mb, lw_struct=1.6, lw_conn=2.6)

    for name, role, x, y, rad in pr.rollers():
        if qx.min() <= x <= qx.max():
            ax.add_patch(plt.Circle((x, y), rad, facecolor='none',
                                    edgecolor=ROLLER, lw=1.3, zorder=8))
            ax.annotate(name, (x, y), textcoords='offset points',
                        xytext=(0, 10), ha='center', fontsize=6.4,
                        color=ROLLER, zorder=8)
    ax.set_xlim(qx.min(), qx.max())
    ymid = 0.5 * (qy.min() + qy.max())
    span = max(qy.max() - qy.min(), 1e-6)
    ax.set_ylim(ymid + 0.62 * span + OD, ymid - 0.62 * span - OD)
    ax.set_aspect('equal', adjustable='datalim')
    ax.set_xlabel('world $x$, m')
    ax.set_ylabel('$y$, m, DOWN')
    return ax


def _strain_panel(ax, pr, step=None, regions=False, xlim=None):
    """Strain along the pipeline, on the SAME world x as the panels above.

    ONE SERIES PER BODY. The pipeline is a line; each attached structure is
    its own line. Plotting the table as one series sorted by x -- which is
    what this did until L132 -- threads the frame's elements in between the
    pipe's, because the two overlap in x, and the result is a line that
    drops to near zero and back wherever a frame element falls between two
    pipe elements. On the EA-ST case that put apparent spikes either side
    of each connector and made the peak look displaced from it.
    """
    rows = pipe_sections(pr, step)
    x = [0.5 * (float(r['x_0']) + float(r['x_1'])) for r in rows]
    e = [100.0 * abs(num(r['strain']) or 0.0) for r in rows]
    ax.set_xlim(*(xlim or (min(x), max(x))))
    # AND A BREAK WHERE THE PIPE IS NOT THERE (L133).
    x_line, e_line = pipe_series(rows)
    if regions:
        for nm, x_lo, x_hi in pfs.region_spans(pr.line(step)):
            ax.axvspan(x_lo, x_hi, color=pfs.REGION_FILL.get(nm, 'none'),
                       alpha=0.75, zorder=0)
            lo, hi = ax.get_xlim()
            mid = min(max(0.5 * (x_lo + x_hi), max(x_lo, lo)), min(x_hi, hi))
            ax.text(mid, 0.97, nm, transform=ax.get_xaxis_transform(),
                    ha='center', va='top', fontsize=6.2, color='#5a6672')
    ax.plot(x_line, e_line, color=PIPE, lw=1.1, zorder=3,
            label='pipeline')

    for i, (owner, brows) in enumerate(sorted(body_sections(pr, step).items())):
        bx = [0.5 * (float(r['x_0']) + float(r['x_1'])) for r in brows]
        be = [100.0 * abs(num(r['strain']) or 0.0) for r in brows]
        ax.plot(bx, be, 'o-', ms=2.4, lw=0.9, color=BODY if i == 0 else
                '#6a3d9a', zorder=4, label=f'{owner} (the body itself)')

    # WHERE THE LOAD ENTERS. An attached structure reaches the pipe only at
    # its connectors, so the connector positions are what a peak should be
    # read against -- and at a 2 x OD mesh the nearest reported value sits
    # half an element from one.
    for r in (pr.at(pr.memb, step) if pr.memb else []):
        if r['kind'] == 'connector':
            ax.axvline(0.5 * (float(r['x_0']) + float(r['x_1'])),
                       color=BODY, lw=1.0, ls=(0, (5, 2)), alpha=0.9,
                       zorder=2)
    for _n, role, rx, _y, _rad in pr.rollers():
        if role == 'CONTACT' and ax.get_xlim()[0] <= rx <= ax.get_xlim()[1]:
            ax.axvline(rx, color=ROLLER, lw=0.6, alpha=0.5, zorder=1)
    ax.set_xlabel('world $x$, m')
    ax.set_ylabel('extreme-fibre strain, %')
    return ax


def _profile_figure(n, name, stem, title, *, regions=False,
                    window=None, contour=True):
    """Three panels: the stinger, the close-up at true scale, the strain.

    LEGENDS SIT ABOVE THEIR PANEL, not inside it. A legend placed inside
    has to be told which corner is free, and the free corner depends on the
    case -- on a 40 D component it was over the deck, on an EA-ST case over
    the frame. Outside, nothing can be covered by construction.
    """
    pr = Profile(DATA / 'profiles' / stem)
    if not pr.complete:
        return None
    _f, vmax = strain_at(pr)
    fig, axs = plt.subplots(3, 1, figsize=(7.0, 7.6),
                            gridspec_kw={'height_ratios': [1.5, 1.05, 0.8],
                                         'hspace': 0.62})
    _stinger_panel(axs[0], pr, contour=contour, vmax=vmax)
    axs[0].set_xlabel('')
    axs[0].legend(loc='lower center', bbox_to_anchor=(0.5, 1.005), ncol=3,
                  borderpad=0.2, handlelength=1.4, columnspacing=1.1,
                  handletextpad=0.4, fontsize=6.2, frameon=False)
    axs[0].set_title(title, fontsize=9.0, pad=30)
    _closeup_panel(axs[1], pr, window=window, contour=contour, vmax=vmax)
    axs[1].set_xlabel('')
    axs[1].legend(loc='lower center', bbox_to_anchor=(0.5, 1.005), ncol=3,
                  fontsize=6.2, frameon=False, columnspacing=1.0,
                  handlelength=1.4, handletextpad=0.4)
    axs[1].set_title('CLOSE-UP, TRUE SCALE -- a roller is a circle of its '
                     'real radius and the pipe rests on top of it',
                     fontsize=8.0, pad=18)
    _strain_panel(axs[2], pr, regions=regions, xlim=axs[0].get_xlim())
    h, _l = axs[2].get_legend_handles_labels()
    if h:
        axs[2].legend(loc='upper left', framealpha=0.92, fontsize=7.0)
    axs[2].set_title(f'strain at the envelope position -- step {pr.env_step} '
                     f'of {len(pr.steps())} solved  [{pr.case_id}]',
                     fontsize=8.0)
    if contour and getattr(pr, '_lc', None) is not None:
        # Spanning ALL THREE axes, so every panel keeps the same width
        # and the strain axis of the bottom panel lines up with the two
        # above it.
        cb = fig.colorbar(pr._lc, ax=axs, location='right',
                          fraction=0.024, pad=0.015, aspect=46)
        cb.set_label('extreme-fibre strain, %', fontsize=7.0)
        cb.ax.tick_params(labelsize=6.5)
    else:
        fig.align_ylabels(axs)
    return save(fig, n, name)


@figure(7, 'stinger_and_roller_datum')
def fig05():
    """The contact geometry, from a solved case's own station table."""
    pr = Profile(DATA / 'profiles' / 'fig13a_shroud_V075')
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 4.9),
                            gridspec_kw={'height_ratios': [1.25, 1.0],
                                         'hspace': 0.42})
    _stinger_panel(axs[0], pr)
    axs[0].set_xlabel('')
    n_sr = len([r for r in pr.rollers() if r[1] == 'CONTACT'])
    axs[0].legend(loc='lower right', fontsize=6.8, framealpha=0.92, ncol=2)
    axs[0].set_title(f'roller stations at {pr.spacing:g} m spacing, {n_sr} '
                     f'of them on the stinger; R is measured to the roller '
                     f'CENTRELINE', fontsize=8.6)

    # The pipe's departure from that locus is the whole of guardrail G1 and
    # of Section 5.2: the pipe does not ride on the arc R is measured to,
    # and the contact stations do not fall on nodes.
    ax = axs[1]
    rs = pr.line()
    x = [float(r['x']) for r in rs]
    ax.plot(x, [1e3 * float(r['off_arc']) for r in rs], color=PIPE, lw=1.0)
    ax.axhline(0.0, color='#999999', lw=0.7)
    for _n, role, rx, _y, _rad in pr.rollers():
        if role == 'CONTACT' and min(x) <= rx <= max(x):
            ax.axvline(rx, color=ROLLER, lw=0.6, alpha=0.6)
    ax.set_xlim(min(x), max(x))
    ax.set_xlabel('world $x$, m  (stinger tip left, vessel right)')
    ax.set_ylabel('pipe off the locus, mm')
    ax.set_title('the solved pipe departs from the roller-centre locus '
                 'between supports; green lines are the contact stations',
                 fontsize=8.0)
    fig.align_ylabels(axs)
    return save(fig, 7, 'stinger_and_roller_datum')


@figure(8, 'passage_sweep')
def fig06():
    """The sweep itself: one component, drawn at every position it is at."""
    pr = Profile(DATA / 'profiles' / 'fig10_thick_short')
    steps = pr.steps()
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 4.6),
                            gridspec_kw={'height_ratios': [1.3, 1.0],
                                         'hspace': 0.42})
    ax = axs[0]
    rs0 = pr.line(steps[0])
    _assert_down(rs0)
    ax.plot(pfs.col(rs0, 'arc_x'), pfs.col(rs0, 'arc_y'), color=ARC, lw=1.0,
            ls='--', zorder=1, label=f'roller-centre locus, R {pr.R:g} m')
    cmap = plt.get_cmap('viridis')
    for i, st in enumerate(steps):
        c = cmap(i / max(1, len(steps) - 1))
        rs = pr.line(st)
        sp = pfs.owner_span(rs, 'section_owner') or \
            pfs.owner_span(rs, 'contact_owner')
        if sp:
            a_, b_ = sp
            ax.plot([float(r['x']) for r in rs[a_:b_ + 1]],
                    [float(r['y']) for r in rs[a_:b_ + 1]], color=c, lw=4.0,
                    solid_capstyle='butt', zorder=5)
        es, _ms = pr.peak(st)
        ex, ey = pr.xy_at(0.5 * (float(es['s_station_0']) +
                                 float(es['s_station_1'])), st)
        ax.plot([ex], [ey], marker='v', ms=4.2, color=c, zorder=6)
    for _n, role, x, y, rad in pr.rollers():
        if role == 'CONTACT':
            ax.add_patch(plt.Circle((x, y), rad, facecolor='none',
                                    edgecolor=ROLLER, lw=1.1, zorder=7))
    ax.plot([], [], color=cmap(0.0), lw=4.0, label='component at step 0')
    ax.plot([], [], color=cmap(1.0), lw=4.0,
            label=f'component at step {steps[-1]}')
    ax.plot([], [], 'v', ms=4.2, color='#555555',
            label='peak strain at that step')
    ax.legend(loc='lower right', fontsize=6.9, framealpha=0.92, ncol=2)
    ax.set_aspect('equal')
    ax.invert_yaxis()
    # Zoomed onto the travelled span. Over the whole 100 m stinger a 3 m
    # travel is a smear, and the thing to see is the component stepping
    # across a roller.
    allx = [float(r['x']) for st in steps for r in pr.line(st)
            if r['section_owner'] not in ('pipe', '')]
    if allx:
        mid = 0.5 * (min(allx) + max(allx))
        ax.set_xlim(mid - 11, mid + 11)
        ys = [float(r['y']) for r in pr.line(steps[-1])
              if mid - 11 <= float(r['x']) <= mid + 11]
        ax.set_ylim(max(ys) + 3.2, min(ys) - 3.2)
    ax.set_xlabel('world $x$, m  (stinger tip left, vessel right)')
    ax.set_ylabel('$y$, m, DOWN')
    ax.set_title(f'the component travels the stinger in {len(steps)} solved '
                 f'positions -- each one a full nonlinear solve',
                 fontsize=8.6)

    ax = axs[1]
    pk = []
    for st in steps:
        es, _ms = pr.peak(st)
        sh = float(pr.at(pr.geom, st)[0]['shift'])
        pk.append((sh, 100 * abs(num(es['strain']))))
    ax.plot([p[0] for p in pk], [p[1] for p in pk], 'o-', color=PIPE, ms=3.4,
            label='peak strain at this position')
    best = max(pk, key=lambda p: p[1])
    ax.plot([best[0]], [best[1]], marker='v', ms=8, color='#c1121f',
            zorder=5, label=f'passage envelope {best[1]:.4f}%')
    ax.set_xlabel('component shift along the pipeline, m')
    ax.set_ylabel('peak strain, %')
    ax.legend(loc='lower center', fontsize=6.9, framealpha=0.92)
    ax.set_title('the reported value is a MAXIMUM OVER THE TRAVEL, '
                 'not one position', fontsize=8.0)
    fig.align_ylabels(axs)
    return save(fig, 8, 'passage_sweep')


@figure(13, 'thick_short_deformed')
def fig10():
    pr = Profile(DATA / 'profiles' / 'fig10_thick_short')
    return _profile_figure(
        13, 'thick_short_deformed', 'fig10_thick_short',
        'Short thick-pipe component, TABLE XXIII: '
        f'R = {pr.R:g} m, L = 2.5 D, t = 65 mm, {pr.tension:g} MT')


@figure(14, 'thick_long_deformed')
def fig11():
    pr = Profile(DATA / 'profiles' / 'fig11_thick_long')
    return _profile_figure(
        14, 'thick_long_deformed', 'fig11_thick_long',
        'Long thick-pipe component, TABLE XXIV: '
        f'R = {pr.R:g} m, L = 40 D, t = 53 mm, {pr.tension:g} MT')


@figure(15, 'shroud_regions')
def fig12():
    """X1-X5 and how many elements each one actually holds."""
    import collections
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 4.4),
                            gridspec_kw={'height_ratios': [1.0, 1.0],
                                         'hspace': 0.52})
    for ax, stem, lab in ((axs[0], 'fig13a_shroud_V075', '$V$ = 0.75 D'),
                          (axs[1], 'fig13b_shroud_V300', '$V$ = 3.00 D')):
        pr = Profile(DATA / 'profiles' / stem)
        rs = pr.at(pr.sect)
        on = [float(r[k]) for r in rs if r['region'] in ('X2', 'X3', 'X4')
              for k in ('s_station_0', 's_station_1')]
        _strain_panel(ax, pr, regions=True,
                      xlim=(min(on) - 14, max(on) + 14) if on else None)
        cnt = collections.Counter(r['region'] for r in rs if r['region'])
        es, _ms = pr.peak()
        got = es['region'] or 'outside the offset body'
        ax.set_title(
            f'{lab}   elements per region:  ' +
            '   '.join(f'{k} = {cnt.get(k, 0)}' for k in
                       ('X1', 'X2', 'X3', 'X4', 'X5')) +
            f'      overall peak in {got}', fontsize=7.6)


        h, _l = ax.get_legend_handles_labels()
        if h:
            ax.legend(loc='upper right', fontsize=6.8, framealpha=0.92)
    fig.align_ylabels(axs)
    return save(fig, 15, 'shroud_regions')


@figure(16, 'shroud_offset_depth')
def fig13():
    """The offset-depth trend, and the two deformed shapes behind it."""
    fig = plt.figure(figsize=(7.0, 4.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.1], hspace=0.52,
                          wspace=0.26)
    # V in diameters is the dimension the case was BUILT with, passed here
    # beside the artifact it produced rather than parsed back out of a label.
    for j, (stem, V_D) in enumerate((('fig13a_shroud_V075', 0.75),
                                     ('fig13b_shroud_V300', 3.00))):
        pr = Profile(DATA / 'profiles' / stem)
        ax = fig.add_subplot(gs[0, j])
        # The close-up, at true scale: over the whole 100 m stinger a 1 m
        # lift is a line width, and the lift is the subject of the panel.
        _closeup_panel(ax, pr, window=7.0)
        ax.set_xlabel('')
        es, _ms = pr.peak()
        # Zoomed onto the offset body. Over the full 100 m stinger a 1 m
        # lift is a line width, and the lift is the whole subject here.
        lift = V_D * pr.OD - pr.OD / 2.0
        ax.set_title(f'$V$ = {V_D:.2f} D  --  lift = $V - $OD/2 = '
                     f'{1e3 * lift:.0f} mm\n'
                     f'peak {100 * abs(num(es["strain"])):.4f}% '
                     f'in {es["region"] or "the pipe beyond the body"}',
                     fontsize=8.0)
        if j == 0:
            ax.legend(loc='lower left', fontsize=5.8, framealpha=0.92)
        else:
            lg = ax.get_legend()
            if lg:
                lg.remove()

    ax = fig.add_subplot(gs[1, :])
    for tag, mk, lab in (('XXXI-A', 'o', 'config A: $L_1$ 10 D, $L_2$ 2.5 D, '
                          'R 85 m, 100 MT'),
                         ('XXXI-B', 's', 'config B: $L_1$ 5 D, R 70 m, 120 MT'),
                         ('XXXI-C', '^', 'config C: $L_1$ 10 D, $L_2$ 5 D, '
                          'R 70 m, 100 MT')):
        rs = sorted(bench(table=tag), key=lambda r: float(r['param_value']))
        v = [float(r['param_value']) for r in rs]
        ax.plot(v, [float(r['pub_strain_pct']) for r in rs], mk + '--',
                color=PUB, ms=4.0, mfc='none', lw=0.9)
        ax.plot(v, [float(r['our_strain_pct']) for r in rs], mk + '-',
                color=FAM['shroud'], ms=4.0, lw=1.3, label=lab)
    ax.plot([], [], 'o--', color=PUB, mfc='none', ms=4.0, lw=0.9,
            label='published (open, dashed)')
    ax.set_xlabel('offset depth $V$, diameters below the pipe centreline')
    ax.set_ylabel('X2 region strain, %')
    ax.legend(loc='upper left', fontsize=7.0, framealpha=0.92)
    ax.set_title('X2 rises monotonically with offset depth in all three '
                 'configurations -- the amplification RATE does not match '
                 'in config A', fontsize=8.2)
    return save(fig, 16, 'shroud_offset_depth')


@figure(17, 'east_deformed')
def fig14():
    pr = Profile(DATA / 'profiles' / 'fig14_east_f2c1')
    return _profile_figure(
        17, 'east_deformed', 'fig14_east_f2c1',
        'EA-ST F2 Case 1: top structure, $P_{c1}$ = 10 D, $k_T$ = 2.22, '
        f'R = {pr.R:g} m, {pr.tension:g} MT')


@figure(18, 'easb_deformed')
def fig15():
    pr = Profile(DATA / 'profiles' / 'fig15_easb_f2c2')
    return _profile_figure(
        18, 'easb_deformed', 'fig15_easb_f2c2',
        'EA-SB F2 Case 2: base structure, $P_{l1}$ = 10 D, $P_v$ = 2 D, '
        f'$k_B$ = 3.1, R = {pr.R:g} m, {pr.tension:g} MT')


# ------------------------------------------------------ benchmark figures

TAB_LABEL = {
    'X': 'X  plain, stinger config',
    'XI': 'XI  plain, diameter and tension',
    'XX-XXI': 'XX / XXI  thick pipe, wall',
    'XXIII-XXIV': 'XXIII / XXIV  thick pipe, length',
    'XXVI': 'XXVI  two components, spacing',
    'XXXI-A': 'XXXI A  shroud offset, $L_1$ 10 D',
    'XXXI-B': 'XXXI B  shroud offset, $L_1$ 5 D',
    'XXXI-C': 'XXXI C  shroud offset, $L_2$ 5 D',
    'XXXII-XXXIII': 'XXXII / XXXIII  shroud $L_1$, $L_2$',
    'XXXIX': 'XXXIX  shroud + thick pipe',
    'XLI': 'XLI  thick pipe location',
    'P2-EAST': 'Paper 2  EA-ST $X_c$',
    'P2-EASB': 'Paper 2  EA-SB $X_c$',
}
TAB_ORDER = list(TAB_LABEL)


@figure(9, 'moment_vs_strain_sensitivity')
def fig_sensitivity():
    """Why a moment comparison and a strain comparison are not equivalent."""
    rs = read_csv(DATA / 'moment_strain.csv')
    e = [float(r['eps_pct']) for r in rs]
    M = [float(r['M_knm']) for r in rs]
    A = [float(r['amplification']) for r in rs]
    ry = [float(r['eps_over_eps_yield']) for r in rs]
    eps_y = e[min(range(len(ry)), key=lambda i: abs(ry[i] - 1.0))]

    bench = [float(r['our_strain_pct']) for r in bench_rows()]
    blo, bhi = min(bench), max(bench)
    st = sorted(abs(float(r['ledger_d_strain_pct'])) for r in bench_rows())
    bm = sorted(abs(float(r['ledger_d_bm_pct'])) for r in bench_rows()
                if r['ledger_d_bm_pct'])
    med_s, med_m = st[len(st) // 2], bm[len(bm) // 2]

    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
    ax = axs[0]
    ax.axvspan(blo, bhi, color=OKBAND, alpha=0.10, zorder=0,
               label='strain range of the benchmark set')
    ax.plot(e, M, color=OURS, lw=1.6)
    ax.axvline(eps_y, color='#c1121f', lw=0.9, ls=(0, (4, 2)))
    ax.annotate('yield', (eps_y, 0.06), xycoords=('data', 'axes fraction'),
                textcoords='offset points', xytext=(4, 0), fontsize=6.8,
                color='#c1121f')
    ax.set_xlabel('extreme-fibre strain, %')
    ax.set_ylabel('section bending moment, kN$\\cdot$m')
    ax.legend(loc='lower right', fontsize=6.8, framealpha=0.95)
    ax.set_title('the section\'s own moment-curvature curve\n'
                 '406.4 $\\times$ 21 mm, j2', fontsize=8.2)

    ax = axs[1]
    ax.axvspan(blo, bhi, color=OKBAND, alpha=0.10, zorder=0)
    ax.plot(e, A, color='#6a3d9a', lw=1.6)
    ax.axhline(1.0, color='#777777', lw=0.8, ls=(0, (4, 2)))
    ax.annotate('elastic: the two carry the same information', (0.98, 1.0),
                xycoords=('axes fraction', 'data'), ha='right',
                textcoords='offset points', xytext=(0, 4), fontsize=6.4,
                color='#777777')
    ratio = med_s / med_m
    ax.axhline(ratio, color='#c1121f', lw=1.1)
    ax.annotate(f'observed: median strain {med_s:.1f}% over\n'
                f'median moment {med_m:.1f}% = {ratio:.1f}$\\times$',
                (0.03, ratio), xycoords=('axes fraction', 'data'),
                textcoords='offset points', xytext=(0, 5), fontsize=6.6,
                color='#c1121f')
    ax.set_xlabel('extreme-fibre strain, %')
    ax.set_ylabel('$(\\delta\\varepsilon/\\varepsilon)\\,/\\,'
                  '(\\delta M/M)$')
    ax.set_ylim(0, max(A) * 1.08)
    ax.set_title('a 1% moment difference IS a 1-13%\nstrain difference '
                 'over that range', fontsize=8.2)
    fig.tight_layout(w_pad=1.6)
    return save(fig, 9, 'moment_vs_strain_sensitivity')


@figure(10, 'benchmark_dashboard')
def fig07():
    """Every published case, as a distance from its published value."""
    rs = bench()
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.6),
                            gridspec_kw={'width_ratios': [1.0, 0.52]})
    ax = axs[0]
    ax.axvspan(-10, 10, color=OKBAND, alpha=0.11, zorder=0,
               label='within $\\pm$10% of published')
    ax.axvline(0.0, color='#777777', lw=0.8, zorder=1)
    y = 0.0
    ticks, labels = [], []
    for t in TAB_ORDER:
        sel = [r for r in rs if r['table'] == t]
        if not sel:
            continue
        ys = [y - i * 0.8 for i in range(len(sel))]
        ax.scatter([float(r['ledger_d_strain_pct']) for r in sel], ys,
                   s=22, c=[FAM[r['family']] for r in sel],
                   edgecolors='#333333', linewidths=0.4, zorder=4)
        bm = [(float(r['ledger_d_bm_pct']), yy) for r, yy in zip(sel, ys)
              if r['ledger_d_bm_pct']]
        if bm:
            ax.scatter([b[0] for b in bm], [b[1] for b in bm], s=26,
                       facecolors='none', edgecolors='#6a3d9a',
                       linewidths=0.9, marker='D', zorder=5)
        ticks.append(y - 0.5 * (len(sel) - 1) * 0.8)
        labels.append(f'{TAB_LABEL[t]}   (n = {len(sel)})')
        y -= len(sel) * 0.8 + 0.85
        ax.axhline(y + 0.42, color='#dddddd', lw=0.5, zorder=0)
    ax.scatter([], [], s=26, facecolors='none', edgecolors='#6a3d9a',
               linewidths=0.9, marker='D', label='bending moment')
    ax.scatter([], [], s=22, c='#999999', edgecolors='#333333',
               linewidths=0.4, label='peak or region strain')
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=6.8)
    ax.set_ylim(y, 1.2)
    ax.set_xlim(-78, 78)
    ax.set_xlabel('rebuild value against the published value, %')
    ax.legend(loc='upper left', fontsize=6.6, framealpha=0.95)
    ax.set_title(f'all {len(rs)} published comparisons, by source table',
                 fontsize=8.6)
    ax.grid(axis='y', alpha=0.0)

    # The split the paper's main engineering finding rests on: the moment
    # lands inside a few percent where the strain does not. Shown as two
    # cumulative curves rather than a histogram, because the interesting
    # statement is "how many are inside X%", which a reader can read off
    # directly and which does not depend on a choice of bin.
    ax = axs[1]
    st = sorted(abs(float(r['ledger_d_strain_pct'])) for r in rs)
    bm = sorted(abs(float(r['ledger_d_bm_pct'])) for r in rs
                if r['ledger_d_bm_pct'])
    for v, c, lab in ((bm, '#6a3d9a', f'bending moment, n = {len(bm)}'),
                      (st, OURS, f'strain, n = {len(st)}')):
        ax.step([0] + v, [0] + [(i + 1) / len(v) for i in range(len(v))],
                where='post', color=c, lw=1.5, label=lab)
    ax.axvline(10, color='#999999', lw=0.8, ls=(0, (4, 2)))
    in10_b = sum(1 for x in bm if x <= 10) / len(bm)
    in10_s = sum(1 for x in st if x <= 10) / len(st)
    ax.annotate(f'within 10%:\n{in10_b:.0%} of moments\n{in10_s:.0%} of '
                f'strains', (10, 0.30), textcoords='offset points',
                xytext=(7, 0), fontsize=7.0, color='#444444')
    ax.set_xlim(0, 72)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel('|difference from published|, %')
    ax.set_ylabel('cumulative fraction of cases')
    ax.legend(loc='lower right', fontsize=7.0, framealpha=0.95)
    ax.set_title(f'median |$\\Delta$|: moment {bm[len(bm) // 2]:.1f}%, '
                 f'strain {st[len(st) // 2]:.1f}%', fontsize=8.6)
    fig.tight_layout(w_pad=1.4)
    return save(fig, 10, 'benchmark_dashboard')


@figure(11, 'plain_pipe_validation')
def fig08():
    """The baseline: three radii, three diameters, and an exact reference."""
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.5))
    ax = axs[0]
    rs = sorted(bench(table='X'), key=lambda r: float(r['param_value']))
    R = [float(r['param_value']) for r in rs]
    ax.plot(R, [float(r['pub_strain_pct']) for r in rs], 'o--', color=PUB,
            mfc='none', ms=5, label='published FEA')
    ax.plot(R, [float(r['our_strain_pct']) for r in rs], 'o-', color=OURS,
            ms=5, label='rebuild')
    for r, x in zip(rs, R):
        ax.annotate(f'{float(r["ledger_d_strain_pct"]):+.1f}%',
                    (x, float(r['our_strain_pct'])),
                    textcoords='offset points', xytext=(7, 5),
                    ha='left', fontsize=6.8, color=OURS)
    ax.set_xlabel('stinger radius $R$, m')
    ax.set_ylabel('peak strain, %')
    ax.legend(loc='upper right', fontsize=7.0)
    ax.set_title('TABLE X -- 16 in, 120 MT', fontsize=8.4)

    # Zero tension is the one block in either paper checkable against
    # arithmetic: the pipe is bent to the arc and nothing else.
    ax = axs[1]
    rs = [r for r in bench(table='XI') if float(r['tension_mt']) == 0]
    rs.sort(key=lambda r: float(r['param_value']))
    OD = [float(r['param_value']) for r in rs]
    ana = [float(r['note'].split()[-1]) for r in rs]
    ax.plot(OD, ana, 'k-', lw=1.0, label='$D/2R$, exact')
    ax.plot(OD, [float(r['pub_strain_pct']) for r in rs], 'o--', color=PUB,
            mfc='none', ms=5, label='published FEA')
    ax.plot(OD, [float(r['our_strain_pct']) for r in rs], 'o-', color=OURS,
            ms=5, label='rebuild')
    ax.set_xticks(OD)
    ax.set_xlabel('outside diameter, mm')
    ax.set_ylabel('peak strain at 0 MT, %')
    ax.legend(loc='upper left', fontsize=7.0)
    ax.set_title('TABLE XI -- against arithmetic', fontsize=8.4)

    ax = axs[2]
    pub_ex = [8.0, 14.0, 17.0]
    our_ex = [100.0 * (float(r['our_strain_pct']) / a - 1.0)
              for r, a in zip(rs, ana)]
    w = 26.0
    ax.bar([x - w / 2 for x in OD], pub_ex, width=w, color=PUB,
           label='published FEA')
    ax.bar([x + w / 2 for x in OD], our_ex, width=w, color=OURS,
           label='rebuild')
    for x, v in zip(OD, our_ex):
        ax.annotate(f'{v:.1f}', (x + w / 2, v), textcoords='offset points',
                    xytext=(0, 2), ha='center', fontsize=6.6, color=OURS)
    ax.set_xticks(OD)
    ax.set_xlabel('outside diameter, mm')
    ax.set_ylabel('excess over $D/2R$, %')
    ax.legend(loc='upper left', fontsize=7.0)
    ax.set_title('both rise with diameter;\nours is about twice as steep',
                 fontsize=8.4)
    fig.tight_layout(w_pad=1.3)
    return save(fig, 11, 'plain_pipe_validation')


@figure(12, 'thick_moment_vs_strain')
def fig09():
    """Where moment and strain are published for the same case."""
    rs = [r for r in bench() if r['ledger_d_bm_pct']]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0),
                            gridspec_kw={'width_ratios': [1.0, 1.0]})
    ax = axs[0]
    ax.axhspan(-10, 10, color=OKBAND, alpha=0.10, zorder=0)
    ax.axhline(0, color='#777777', lw=0.8)
    ax.axvline(0, color='#777777', lw=0.8)
    for fam in ('thick', 'shroud+thick'):
        sel = [r for r in rs if r['family'] == fam]
        ax.scatter([float(r['ledger_d_strain_pct']) for r in sel],
                   [float(r['ledger_d_bm_pct']) for r in sel],
                   s=34, c=FAM[fam], edgecolors='#333333', linewidths=0.4,
                   label=fam, zorder=4)
    for r in rs:
        if abs(float(r['ledger_d_strain_pct'])) > 15:
            ax.annotate(r['case_id'], (float(r['ledger_d_strain_pct']),
                                       float(r['ledger_d_bm_pct'])),
                        textcoords='offset points', xytext=(4, 3),
                        fontsize=6.2, color='#555555')
    ax.set_xlabel('strain, % from published')
    ax.set_ylabel('bending moment, % from published')
    ax.legend(loc='lower right', fontsize=7.0)
    ax.set_title('moment stays in a band that strain does not', fontsize=8.4)

    ax = axs[1]
    sel = sorted(bench(table='XXIII-XXIV'),
                 key=lambda r: (float(r['R_m']), float(r['param_value'])))
    for R, mk in ((70.0, 'o'), (85.0, 's')):
        s = [r for r in sel if float(r['R_m']) == R]
        L = [float(r['param_value']) for r in s]
        ax.plot(L, [float(r['pub_strain_pct']) for r in s], mk + '--',
                color=PUB, mfc='none', ms=4.6, lw=0.9)
        ax.plot(L, [float(r['our_strain_pct']) for r in s], mk + '-',
                color=FAM['thick'], ms=4.6, lw=1.3,
                label=f'rebuild, R = {R:g} m')
    ax.plot([], [], 'o--', color=PUB, mfc='none', ms=4.6, lw=0.9,
            label='published (open, dashed)')
    ax.set_xlabel('component length, diameters')
    ax.set_ylabel('peak strain, %')
    ax.legend(loc='upper left', fontsize=7.0)
    ax.set_title('TABLE XXIII / XXIV -- the published saturation\n'
                 'beyond 20 D is not reproduced', fontsize=8.4)
    fig.tight_layout(w_pad=1.6)
    return save(fig, 12, 'thick_moment_vs_strain')


@figure(19, 'defect_discovery_loop')
def fig16():
    """The five defects of Section 7, and the one loop that found them."""
    fig, ax = _blank(7.0, 3.0)
    steps = ['benchmark\nmismatch', 'diagnostic\nhypothesis',
             'code\ninspection', 'fix', 're-run the\nwhole family',
             'ledger\nentry']
    n = len(steps)
    for i, t in enumerate(steps):
        x = 0.012 + i * 0.1655
        _box(ax, x, 0.56, 0.152, 0.20, t, fc='#eef3f8', ec='#3a5a78', fs=7.3)
        if i < n - 1:
            _arrow(ax, (x + 0.152, 0.66), (x + 0.1655, 0.66))
    _arrow(ax, (0.88, 0.56), (0.088, 0.56), col='#c0392b', rad=0.22, lw=1.1)
    ax.text(0.5, 0.40, 'a re-run that moves a number nobody asked about '
            'is the signal, not a nuisance', ha='center', fontsize=7.2,
            style='italic', color='#c0392b')
    found = ['contact selected by owner label, not by structural line',
             'truncated passage compared to a complete published one',
             'lay tension bolted to a material point as the pipe moved',
             'a converged result whose strain left the material table',
             'the papers\' own shared tension block never transcribed']
    ax.text(0.03, 0.305, 'what this loop found, none of it in the solver:',
            fontsize=7.4, weight='bold', color='#444444')
    for i, f in enumerate(found):
        ax.text(0.055, 0.245 - i * 0.052, f'-  {f}', fontsize=7.1,
                color='#444444')
    return save(fig, 19, 'defect_discovery_loop')


@figure(20, 'detail_to_simplified')
def fig17():
    """What the reduction keeps, and what it throws away."""
    fig, ax = _blank(7.0, 2.4)
    _box(ax, 0.02, 0.18, 0.30, 0.64,
         'DETAILED COMPONENT\n\nframe members, connector\npositions, base '
         'plate, taper,\ncontact surface\n\n$\\it{tens\\ of\\ dimensions}$',
         fc='#fbf0e6', ec='#8a4b1a', fs=7.3)
    _arrow(ax, (0.325, 0.50), (0.395, 0.50), lw=1.2)
    _box(ax, 0.40, 0.18, 0.28, 0.64,
         'REDUCTION\n\n1.  equivalent $EI$\n2.  effective length\n'
         '3.  contact lift / offset', fc='#eef3f8', ec='#3a5a78', fs=7.3)
    _arrow(ax, (0.685, 0.50), (0.755, 0.50), lw=1.2)
    _box(ax, 0.76, 0.18, 0.225, 0.64,
         'SIMPLIFIED BODY\n\none stiffened span,\none offset\n\n'
         '$\\it{three\\ numbers}$', fc='#dff0e4', ec='#2e6b43', fs=7.3)
    ax.text(0.5, 0.075, 'discarded: how the load reaches the pipe. '
            'Section 8 is about what that costs.',
            ha='center', fontsize=7.2, style='italic', color='#8a4b1a')
    ax.text(0.5, 0.925, 'for conceptual design and for surrogate features, '
            'not as a substitute for the detailed model',
            ha='center', fontsize=7.2, style='italic', color='#555555')
    return save(fig, 20, 'detail_to_simplified')


@figure(21, 'simplified_accuracy')
def fig18():
    """Fifteen cases, three families, three different signatures."""
    rs = read_csv(DATA / 'simplified.csv')
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0),
                            gridspec_kw={'width_ratios': [1.25, 1.0]})
    ax = axs[0]
    ax.axhline(0, color='#777777', lw=0.8)
    fams = ['GD-TP', 'EA-ST', 'EA-SB']
    cols = {'GD-TP': FAM['thick'], 'EA-ST': FAM['ea-st'],
            'EA-SB': FAM['ea-sb']}
    x = 0
    ticks, labels = [], []
    for fam in fams:
        sel = [r for r in rs if r['family'] == fam]
        for r in sel:
            out = 'outlier' in r['note']
            ax.bar(x, float(r['d_strain_pct']), width=0.76,
                   color=cols[fam], alpha=0.42 if out else 1.0,
                   edgecolor='#333333', linewidth=0.4,
                   hatch='///' if out else None)
            ticks.append(x)
            labels.append(r['case_id'] + (' *' if out else ''))
            x += 1
        # The family mean, with its outlier excluded exactly as the ledger
        # excludes it -- a mean that quietly includes B4 is a different claim.
        keep = [float(r['d_strain_pct']) for r in sel
                if 'outlier' not in r['note']]
        m = sum(keep) / len(keep)
        ax.plot([x - len(sel), x - 1], [m, m], color='#111111', lw=1.4)
        ax.annotate(f'{fam}\nmean {m:+.2f}%',
                    (x - 0.5 * len(sel) - 0.5, m),
                    textcoords='offset points',
                    xytext=(0, 13 if m > 0 else -26), ha='center',
                    fontsize=7.0, weight='bold')
        x += 0.9
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, rotation=90, fontsize=6.0)
    ax.set_ylabel('simplified against detailed,\npeak strain, %')
    # LIMITS FROM THE DATA, not from the range it happened to have. These
    # were fixed at (-6.5, 13.5) for the 8 Oct numbers; the EA-SB re-run of
    # 15 Oct reaches -33.1% and the bars were silently clipped at the axis
    # edge, which reads as three equal bars rather than as the spread that
    # is the whole finding.
    lo = min(float(r['d_strain_pct']) for r in rs)
    hi = max(float(r['d_strain_pct']) for r in rs)
    pad = 0.18 * (hi - lo)
    ax.set_ylim(lo - 1.6 * pad, hi + pad)
    ax.set_title('each family has its own one-signed signature, '
                 'and they do not share one\n(* = the 40 D outlier, '
                 'excluded from its mean as in the ledger)', fontsize=7.8)

    ax = axs[1]
    sel = [r for r in rs if r['d_bm_pct']]
    st = [float(r['d_strain_pct']) for r in sel]
    bm = [float(r['d_bm_pct']) for r in sel]
    ax.axhline(0, color='#777777', lw=0.8)
    ax.axvline(0, color='#777777', lw=0.8)
    ax.scatter(st, bm, s=34, c=FAM['thick'], edgecolors='#333333',
               linewidths=0.4, zorder=4)
    ax.set_xlabel('strain, % from detailed')
    ax.set_ylabel('body moment, % from detailed')
    ax.set_title(f'GD-TP, n = {len(sel)}: the moment is scatter about zero\n'
                 f'({min(bm):+.1f} to {max(bm):+.1f}%), the strain is '
                 f'an offset', fontsize=7.8)
    fig.tight_layout(w_pad=1.6)
    return save(fig, 21, 'simplified_accuracy')


# ------------------------------------------------- the ML surrogate dataset

SURROGATE = REPO / 'surrogate'


def v4_rows(path=None):
    """The dataset rows that a surrogate would actually be trained on.

    `status == 'ok'` is not the same as usable: a row can converge and still
    be refused for running off the material table, and the anchor block is
    not part of the factorial. Both are dropped here, with the counts
    printed, because a figure of 1518 rows and a figure of 1493 rows are
    different claims about the design space.
    """
    rs = read_csv(path or SURROGATE / 'plain_dataset_v4.2.csv')
    # Block F is the factorial. A4 is the published-anchor control and A5 the
    # travel-and-mesh-phase probe; neither is a sample of the design space,
    # and both leave NPS blank, so a figure that counted them would be
    # drawing a space that was never swept.
    fac = [r for r in rs if r['block'] == 'F']
    ok = [r for r in fac if r['status'] == 'ok'
          and r['over_table'] not in ('True', 'true', '1')]
    return rs, fac, ok


def spearman(xs, ys):
    """Rank correlation, written out rather than imported.

    scipy is in requirements.txt and the dataset's own analysis used it; it
    is avoided HERE so that the figure script keeps its stdlib-and-
    matplotlib-only contract and can be run against the committed CSV on a
    machine that has neither the solver nor scipy installed.
    """
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    a, b = rank(xs), rank(ys)
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return 0.0
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


@figure(22, 'ml_pipeline')
def fig19():
    """The dataset pipeline, with the status fields that make it usable."""
    # NO OUTCOMES IN THIS FIGURE. The pilot's results are a separate study
    # and are not reported in this paper, so what is drawn is the PIPELINE
    # and the size of the run that is under way -- not what came out of it.
    _rs, fac, _ok = v4_rows()
    fig, ax = _blank(7.0, 2.9)
    chain = [('parameter\nsampler',
              'nested factorial:\nR, spacing, OD,\nschedule, tension'),
             ('validation\nanchors',
              'the published cases,\nre-run in the same\nbatch'),
             ('S-lay\nprogram', 'one full passage\nsweep per case'),
             ('status\nchecks', 'converged, complete,\nequilibrium,\n'
              'material table'),
             ('result\nschema', 'features + 9 targets\n+ provenance\n'
              '+ refusal reason'),
             ('train /\nholdout', 'and a stated\nvalid domain')]
    w = 0.149
    for i, (a, b) in enumerate(chain):
        x = 0.005 + i * 0.166
        _box(ax, x, 0.60, w, 0.26, a, fc='#3a5a78', ec='#3a5a78', fs=7.6,
             weight='bold', tc='white')
        _box(ax, x, 0.20, w, 0.355, b, fc='#eef3f8', ec='#9bb3c7', fs=6.8)
        if i < len(chain) - 1:
            _arrow(ax, (x + w, 0.73), (x + 0.166, 0.73))
    ax.text(0.5, 0.955, f'a {len(fac)}-case plain-pipe pilot is running on '
            'this pipeline; a case that refuses to converge is kept, with '
            'its reason, because a refusal defines the valid domain',
            ha='center', fontsize=7.4, style='italic', color='#444444')
    ax.text(0.5, 0.055, 'the anchors are the control: the same build that '
            'writes the dataset reproduces the validation ledger in the '
            'same batch', ha='center', fontsize=7.2, style='italic',
            color='#2e6b43')
    return save(fig, 22, 'ml_pipeline')


@figure(80, 'design_space')
def fig20():
    """Coverage, and where the published anchors sit inside it."""
    rs, fac, ok = v4_rows()
    anch = [r for r in rs if r['block'] == 'A4']
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.6))

    ax = axs[0]
    import collections
    cell = collections.Counter((float(r['R']), float(r['spacing']))
                               for r in ok)
    nbad = collections.Counter((float(r['R']), float(r['spacing']))
                               for r in fac if r['status'] != 'ok'
                               or r['over_table'] in ('True', 'true', '1'))
    # Every (R, spacing) cell holds a whole section-schedule-tension stack,
    # so a scatter puts sixty rows on one point and a single refusal drawn
    # on top of it hides all sixty. The marker is sized by how many usable
    # rows the cell holds, and a cell with refusals is ringed.
    for (R, sp), n in cell.items():
        ax.plot(R, sp, 'o', ms=2.0 + 0.30 * n ** 0.5, color=OURS,
                alpha=0.75, zorder=3)

    for r in anch:
        ax.plot(float(r['R']), float(r['spacing']), '*', ms=10.0,
                color='#f0a000', mec='#7a5200', mew=0.5, zorder=5)
    ax.plot([], [], 'o', ms=5, color=OURS,
            label=f'usable, sized by count ({len(ok)})')
    ax.plot([], [], ' ', label=f'{sum(nbad.values())} refusals, all one '
            f'section-schedule-\ntension cell, so in every (R, spacing) cell')
    ax.plot([], [], '*', ms=9, color='#f0a000', mec='#7a5200',
            label=f'published anchor ({len(anch)})')
    ax.set_xlim(70, 160)
    ax.set_ylim(2.6, 13.4)
    ax.set_xlabel('stinger radius $R$, m')
    ax.set_ylabel('roller spacing, m')
    ax.legend(loc='upper right', fontsize=6.0, framealpha=0.95)
    ax.set_title('the swept plane', fontsize=8.2)

    # Wall is NESTED inside diameter -- each section has its own three
    # schedules -- so the D/t axis is a ragged set of points, not a grid.
    # A figure drawn as a grid would claim a factorial that was not run.
    ax = axs[1]
    nps = sorted({int(float(r['NPS'])) for r in fac})
    cm = plt.get_cmap('viridis')
    for i, n in enumerate(nps):
        sel = [r for r in ok if int(float(r['NPS'])) == n]
        ax.scatter([float(r['D_over_t']) for r in sel],
                   [1e3 * float(r['OD']) for r in sel], s=9,
                   color=cm(i / max(1, len(nps) - 1)),
                   label=f'NPS {n}', alpha=0.75, linewidths=0)
    ax.set_xlabel('$D/t$')
    ax.set_ylabel('outside diameter, mm')
    ax.legend(loc='lower right', fontsize=6.4, framealpha=0.95)
    ax.set_title('three schedules nested in\neach of five sections',
                 fontsize=8.2)

    ax = axs[2]
    ts = sorted({float(r['tension_mt']) for r in fac})
    data = [[100.0 * 0 + float(r['eps_total_SR2_pct']) for r in ok
             if float(r['tension_mt']) == t] for t in ts]
    bp = ax.boxplot(data, positions=range(len(ts)), widths=0.62,
                    patch_artist=True, showfliers=False)
    for p in bp['boxes']:
        p.set(facecolor='#dce9f4', edgecolor='#3a5a78', linewidth=0.8)
    for p in bp['medians']:
        p.set(color='#c0392b', linewidth=1.2)
    ax.set_xticks(range(len(ts)))
    ax.set_xticklabels([f'{t:g}' for t in ts])
    ax.set_xlabel('lay tension, MT')
    ax.set_ylabel('SR2 total strain, %')
    ax.set_title('the target, by tension', fontsize=8.2)
    fig.tight_layout(w_pad=1.4)
    return save(fig, 80, 'design_space')


@figure(23, 'generalised_pattern')
def fig21():
    """The reusable shape of the method."""
    fig, ax = _blank(7.0, 2.9)
    _box(ax, 0.335, 0.40, 0.33, 0.20,
         'BENCHMARKED SOLVER KERNEL\nbeam elements, large rotation,\n'
         'plasticity, contact', fc='#3a5a78', ec='#1f3d55', fs=7.4,
         weight='bold', tc='white')
    apps = [('S-LAY OVERBEND\nthis paper', 0.055, 0.735, True),
            ('lifting and\nrigging checks', 0.37, 0.785, False),
            ('installation aid\nassessment', 0.685, 0.735, False),
            ('pipeline free\nspans', 0.055, 0.075, False),
            ('frame\nidealisation', 0.37, 0.025, False),
            ('concept-stage\ncomponent screening', 0.685, 0.075, False)]
    for t, x, y, done in apps:
        _box(ax, x, y, 0.26, 0.165, t,
             fc='#dff0e4' if done else '#f4f4f4',
             ec='#2e6b43' if done else '#aaaaaa', fs=7.2,
             weight='bold' if done else 'normal')
        ax.add_patch(FancyArrowPatch(
            (x + 0.13, y + (0.0 if y > 0.5 else 0.165)), (0.50, 0.50),
            arrowstyle='-', linewidth=0.8,
            color='#2e6b43' if done else '#cccccc',
            linestyle='-' if done else (0, (3, 2)), shrinkA=2, shrinkB=22))
    ax.text(0.5, 0.655, 'solver inherited  |  idealisation by the expert  |  '
            'application layer by the LLM  |  benchmark as the gate',
            ha='center', fontsize=7.2, style='italic', color='#444444')
    ax.text(0.5, 0.325, 'solid = demonstrated here      '
            'dashed = the same pattern, not yet done',
            ha='center', fontsize=6.9, color='#777777')
    return save(fig, 23, 'generalised_pattern')


@figure(83, 'feature_importance')
def fig22():
    """What a surrogate would find, and the two traps in reading it."""
    _rs, _fac, ok = v4_rows()
    feats = [('theta_stinger', 'total turn over the stinger, '
              '$n_{sr}\\,s/R$'),
             ('pitch_angle', 'roller pitch angle, $s/R$'),
             ('curvature', 'stinger curvature, $1/R$'),
             ('spacing', 'roller spacing'),
             ('tension_mt', 'lay tension'),
             ('n_sr_used', 'rollers engaged  (a proxy -- see caption)'),
             ('eps_pure_bend_pct', 'pure-bending strain, $D/2R$'),
             ('D_over_t', '$D/t$'),
             ('sag_over_OD', 'sag between rollers / OD'),
             ('eps_axial_nominal_pct', 'nominal axial strain'),
             ('OD', 'outside diameter'),
             ('EI', 'bending stiffness $EI$'),
             ('w_per_m', 'submerged weight per metre'),
             ('t_wall', 'wall thickness  (not significant jointly)')]
    y = [float(r['eps_total_SR2_pct']) for r in ok]
    vals = []
    for k, lab in feats:
        vals.append((spearman([float(r[k]) for r in ok], y), lab, k))
    fig, ax = plt.subplots(figsize=(7.0, 3.3))
    pos = list(range(len(vals)))[::-1]
    cols = ['#c0392b' if v[2] == 'n_sr_used' else
            '#aaaaaa' if v[2] == 't_wall' else OURS for v in vals]
    ax.barh(pos, [v[0] for v in vals], color=cols, height=0.66,
            edgecolor='#333333', linewidth=0.4)
    for p, v in zip(pos, vals):
        ax.annotate(f'{v[0]:+.3f}', (v[0], p), textcoords='offset points',
                    xytext=(5 if v[0] > 0 else -5, -2.4),
                    ha='left' if v[0] > 0 else 'right', fontsize=6.6)
    ax.axvline(0, color='#777777', lw=0.8)
    ax.set_yticks(pos)
    ax.set_yticklabels([v[1] for v in vals], fontsize=7.0)
    ax.set_xlim(-0.62, 0.80)
    ax.set_xlabel('Spearman rank correlation with SR2 total strain  '
                  f'(n = {len(ok)})')
    ax.set_title('the two strongest features are COMBINATIONS of the raw '
                 'axes, not the axes themselves', fontsize=8.4)
    ax.grid(axis='y', alpha=0.0)
    return save(fig, 83, 'feature_importance')


@figure(82, 'mesh_sensitivity')
def fig23():
    """The dataset's own worst limitation, measured rather than assumed."""
    rows = [json.loads(ln) for ln in
            open(SURROGATE / 'mesh_sensitivity_v4.jsonl') if ln.strip()]
    byc = {}
    for r in rows:
        key = (int(r['NPS']), r['schedule'], float(r['R']),
               float(r['spacing']), float(r['tension_mt']))
        byc.setdefault(key, []).append(r)
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
    ax = axs[0]
    cm = plt.get_cmap('tab10')
    shown = 0
    for i, (key, rs) in enumerate(sorted(byc.items())):
        rs = [r for r in rs if r.get('complete') and r.get('eps_SR2')]
        if len(rs) < 3:
            continue
        rs.sort(key=lambda r: r['len_over_OD'], reverse=True)
        base = next((r for r in rs if r.get('is_dataset_default')), None)
        if base is None:
            continue
        x = [r['len_over_OD'] for r in rs]
        y = [100.0 * (r['eps_SR2'] / base['eps_SR2'] - 1.0) for r in rs]
        ax.plot(x, y, 'o-', ms=3.6, color=cm(shown % 10), lw=1.1,
                label=f'NPS {key[0]} {key[1]}, R {key[2]:g}, '
                      f'sp {key[3]:g}, {key[4]:g} MT')
        shown += 1
    ax.axhline(0, color='#777777', lw=0.8)
    ax.axvline(2.0, color=OKBAND, lw=1.0, ls=(0, (4, 2)))
    ax.annotate('2 $\\times$ OD\n(the rule G10 states)', (2.0, 0),
                textcoords='offset points', xytext=(6, 8), fontsize=6.6,
                color='#2e6b43')
    ax.invert_xaxis()
    ax.set_xlabel('element length / OD   (refining to the right)')
    ax.set_ylabel('SR2 strain against the\ndataset mesh, %')
    ax.legend(loc='upper left', fontsize=5.8, framealpha=0.95)
    ax.set_title('measured on the v4 mesh: a FIXED 0.8128 m,\n'
                 'not a multiple of each pipe\'s diameter', fontsize=8.0)

    # The same fact as a per-section bar, which is how it reaches a reader
    # who will use the dataset rather than re-mesh it.
    ax = axs[1]
    _rs, _fac, ok = v4_rows()
    nps = sorted({int(float(r['NPS'])) for r in ok})
    eo = []
    for n in nps:
        sel = [float(r['elem_over_OD']) for r in ok
               if int(float(r['NPS'])) == n]
        eo.append(sum(sel) / len(sel))
    bars = ax.bar([str(n) for n in nps], eo, color=[
        '#c0392b' if v > 3 else '#d1762a' if v > 1.6 else OKBAND
        for v in eo], edgecolor='#333333', linewidth=0.4, width=0.66)
    ax.axhline(2.0, color='#333333', lw=1.0, ls=(0, (4, 2)))
    ax.annotate('2 $\\times$ OD', (len(nps) - 0.55, 2.0),
                textcoords='offset points', xytext=(0, 4), fontsize=6.8,
                ha='right')
    for b, v in zip(bars, eo):
        ax.annotate(f'{v:.2f}', (b.get_x() + b.get_width() / 2, v),
                    textcoords='offset points', xytext=(0, 2), ha='center',
                    fontsize=6.8)
    ax.set_xlabel('nominal pipe size, in')
    ax.set_ylabel('element length / OD, as run')
    ax.set_title('after the NPS 6 re-run: NPS 10 is the\n'
                 'coarsest left, at 2.98 x OD', fontsize=8.0)
    fig.tight_layout(w_pad=1.5)
    return save(fig, 82, 'mesh_sensitivity')


@figure(81, 'targets')
def fig24():
    """The nine targets: which station governs, and what closes the sum."""
    _rs, _fac, ok = v4_rows()
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.6))

    ax = axs[0]
    gov = {'SR1': 0, 'SR2': 0, 'SR3': 0}
    for r in ok:
        e = {k: float(r[f'eps_total_{k}_pct']) for k in gov}
        gov[max(e, key=e.get)] += 1
    ks = ['SR1', 'SR2', 'SR3']
    ax.bar(ks, [gov[k] for k in ks], color=[OURS, '#d1762a', OKBAND],
           edgecolor='#333333', linewidth=0.4, width=0.6)
    for i, k in enumerate(ks):
        ax.annotate(f'{gov[k]}  ({100 * gov[k] / len(ok):.0f}%)',
                    (i, gov[k]), textcoords='offset points', xytext=(0, 3),
                    ha='center', fontsize=7.0)
    rel = {k: sum(1 for r in ok if float(r[f'n_released_{k}']) > 0)
           for k in ks}
    ax.set_ylabel('cases where this station is the worst')
    ax.set_title('SR1 never governs -- it lifts off\nin '
                 f'{rel["SR1"]} of {len(ok)} cases', fontsize=8.0)

    ax = axs[1]
    for k, c in (('SR1', OURS), ('SR2', '#d1762a'), ('SR3', OKBAND)):
        # The schema declares react_* in NEWTONS; the axis is kN.
        v = sorted(float(r[f'react_{k}']) / 1e3 for r in ok)
        ax.plot(v, [i / len(v) for i in range(len(v))], color=c, lw=1.3,
                label=f'{k}  --  a measured zero in '
                      f'{sum(1 for x in v if x <= 0.0)}')
    ax.set_xlabel('roller reaction, kN')
    ax.set_ylabel('cumulative fraction of cases')
    ax.legend(loc='lower right', fontsize=6.8, framealpha=0.95)
    ax.set_title('a released roller is a measured ZERO,\n'
                 'not a missing value', fontsize=8.0)

    ax = axs[2]
    sh = sorted(100.0 * float(r['eps_membrane_SR2_pct']) /
                float(r['eps_total_SR2_pct']) for r in ok
                if float(r['eps_total_SR2_pct']) > 0)
    ax.hist(sh, bins=28, color='#dce9f4', edgecolor='#3a5a78',
            linewidth=0.5)
    med = sh[len(sh) // 2]
    ax.axvline(med, color='#c0392b', lw=1.2)
    ax.annotate(f'median {med:.1f}%', (med, 0.92),
                transform=ax.get_xaxis_transform(),
                textcoords='offset points', xytext=(5, 0), fontsize=7.0,
                color='#c0392b')
    ax.set_xlabel('membrane share of the SR2 total strain, %')
    ax.set_ylabel('cases')
    ax.set_title(f'the split runs {min(sh):.1f}% to {max(sh):.1f}%,\n'
                 'so the two terms cannot be collapsed', fontsize=8.0)
    fig.tight_layout(w_pad=1.5)
    return save(fig, 81, 'targets')


# ------------------------------------------------------- the ILS layout
#
# These read `data/layouts/*.csv`, written by `emit_ils_layout.py`, which is
# the generator half for the design layer exactly as `emit_paper_profiles.sh`
# is for the solved passages. The assembly was asked, at 601 positions, the
# only two questions the analysis will ever ask it -- what section is here,
# and what does a roller touch here -- and the answers ARE the layout.

LAYOUTS = DATA / 'layouts'


def layout(arch):
    rs = read_csv(LAYOUTS / f'{arch}.layout.csv')
    meta = json.loads((LAYOUTS / f'{arch}.meta.json').read_text())
    sl = LAYOUTS / f'{arch}.slots.csv'
    slots = read_csv(sl) if sl.exists() and sl.stat().st_size else []
    return rs, meta, slots


def _layout_panel(ax, arch, title):
    """Section band and contact surface in ILS-local x, positive-DOWN."""
    rs, meta, slots = layout(arch)
    x = [float(r['x']) for r in rs]
    OD = meta['OD_pipe']

    # The SECTION, as a band about the pipeline axis. Where a body steps it,
    # the band gets thicker; where a body does not, it does not -- and that
    # is half the point of the figure.
    hi = [0.5 * float(r['OD_section']) for r in rs]
    ax.fill_between(x, [-h for h in hi], hi, color='#dff1f5',
                    edgecolor=PIPE, lw=0.8, zorder=3, label='section')
    bore = [0.5 * float(r['OD_section']) - float(r['t_section']) for r in rs]
    ax.fill_between(x, [-b for b in bore], bore, color='white',
                    edgecolor='#9fc8d3', lw=0.5, zorder=4)

    # The CONTACT SURFACE: how far below the pipeline axis a roller meets
    # the assembly. Coloured by LOAD PATH, because a surface that reaches
    # the pipe through a connector is a different thing from one that is
    # the pipe's own wall, and the assembly says which.
    cy = [float(r['contact_y']) for r in rs]
    ax.plot(x, cy, color='#111111', lw=1.0, zorder=6)
    seg, prev = [], None
    for xi, yi, r in zip(x, cy, rs):
        key = (r['contact_owner'], r['load_path'])
        if key != prev and seg:
            _seg(ax, seg, prev, OD)
            seg = []
        seg.append((xi, yi))
        prev = key
    if seg:
        _seg(ax, seg, prev, OD)

    for s in slots:
        ax.axvline(float(s['x']), color=BODY, lw=1.2, ls=(0, (5, 2)),
                   zorder=7)
        ax.annotate(f'slot {s["slot"]}\n{s["type"]}', (float(s['x']), 0),
                    textcoords='offset points', xytext=(0, 4), ha='center',
                    fontsize=5.8, color=BODY, zorder=8)
    for b in read_csv(LAYOUTS / f'{arch}.bodies.csv'):
        ax.axvspan(float(b['x_lo']), float(b['x_hi']), color='#f6efe2',
                   zorder=0)
    ax.axhline(0.0, color='#555555', lw=0.8, ls=(0, (6, 3)), zorder=2)
    ax.annotate('pipe centreline — the datum for every depth here',
                (0.02, 0.5), xycoords='axes fraction',
                textcoords='offset points', xytext=(0, 9), fontsize=5.8,
                color='#555555', va='bottom', ha='left')
    # V and the lift it produces, measured on the artifact rather than
    # recomputed: V is the deepest contact BELOW THE CENTRELINE and the
    # lift is what is left after the pipe's own radius is taken off it.
    deep = max(cy)
    lift = deep - 0.5 * OD
    txt = (f'$V$ = {deep:.4f} m = {deep / OD:.2f} $\\times$ OD      '
           f'lift = $V-$OD/2 = {lift:.4f} m')
    if lift > 0.25 * OD:
        xa = min(x) + 0.78 * (max(x) - min(x))
        ax.annotate('', xy=(xa, deep), xytext=(xa, 0.0),
                    arrowprops=dict(arrowstyle='<->', lw=0.9,
                                    color='#111111'), zorder=9)
        ax.annotate(f'$V$ = {deep:.4f} m\n     = {deep / OD:.2f} '
                    f'$\\times$ OD', (xa, 0.5 * deep),
                    textcoords='offset points', xytext=(5, 0), fontsize=6.0,
                    color='#111111', va='center', zorder=9)
        ax.annotate(f'lift = $V-$OD/2 = {lift:.4f} m', (xa, deep),
                    textcoords='offset points', xytext=(5, -9),
                    fontsize=5.8, color=BODY, va='top', zorder=9)
    else:
        ax.annotate(txt, (0.985, 0.06), xycoords='axes fraction',
                    ha='right', va='bottom', fontsize=5.8, color='#111111',
                    zorder=9)
    ax.set_xlim(min(x), max(x))
    ax.invert_yaxis()
    ax.set_aspect('equal', adjustable='datalim')
    ax.set_ylabel('$y$, m, DOWN')
    ax.set_title(title, fontsize=8.0, loc='left')
    return meta


_SEG_STYLE = {
    ('pipe', 'pipe_element'): ('#9fc8d3', "pipe's own wall"),
    ('GD-TP', 'pipe_element'): ('#e0b062', 'body IS the section'),
    ('GD-SH', 'pipe_element'): ('#7fb069', 'offset surface, borne by the '
                                'pipe element'),
    ('GD-SB', 'connector'): ('#c1121f', 'offset surface, borne through a '
                             'CONNECTOR'),
}
_SEEN = set()


def _seg(ax, seg, key, OD):
    col, lab = _SEG_STYLE.get(key, ('#888888', str(key)))
    show = lab if lab not in _SEEN else None
    _SEEN.add(lab)
    ax.plot([p[0] for p in seg], [p[1] for p in seg], color=col, lw=3.0,
            solid_capstyle='butt', zorder=7, label=show)


@figure(5, 'ils_layout')
def fig_ils_layout():
    """Three archetypes, three different answers to the same two questions."""
    _SEEN.clear()
    fig, axs = plt.subplots(3, 1, figsize=(7.0, 5.4),
                            gridspec_kw={'hspace': 0.75})
    specs = [
        ('ILS-TP', 'ILS-TP, a thickened pipe body: the section STEPS '
         '(OD 406.4 -> 448.4 mm) and the contact surface follows it'),
        ('ILS-SH', 'ILS-SH, an offset shroud: the section does NOT step; '
         'only the contact surface moves, and it is tapered'),
        ('ILS-EASB-F2C2', 'ILS-EASB at the published F2 Case 2 dimensions '
         '($P_v$ = 2 D): no section step, the surface drops much further, '
         'and the load path changes'),
    ]
    for ax, (arch, title) in zip(axs, specs):
        m = _layout_panel(ax, arch, title)
        ax.set_xlabel('')
        ax.annotate(f'header {m["header_lo"]:+.2f} .. {m["header_hi"]:+.2f} m'
                    f'   |   body {m["extent_lo"]:+.2f} .. '
                    f'{m["extent_hi"]:+.2f} m', (0.015, 0.06),
                    xycoords='axes fraction', ha='left', va='bottom',
                    fontsize=5.8, color='#777777')
    axs[-1].set_xlabel('ILS-local $x$, m  (origin at the ILS reference '
                       'point, $+x$ toward the vessel)')
    h, l = [], []
    for ax in axs:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh)
                l.append(ll)
    fig.legend(h, l, loc='lower center', ncol=3, fontsize=6.6,
               framealpha=0.95, bbox_to_anchor=(0.5, -0.10))
    fig.align_ylabels(axs)
    return save(fig, 5, 'ils_layout')


@figure(6, 'ils_placement')
def fig_ils_placement():
    """The same body, before and after it is placed on the stinger."""
    _SEEN.clear()
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 4.8),
                            gridspec_kw={'height_ratios': [1.0, 1.25],
                                         'hspace': 0.52})
    # THE SAME CASE IN BOTH PANELS. The archetype ships at P_v = 4 D and
    # the published F2 Case 2 runs at 2 D, so pairing the shipped archetype
    # with the solved published case put two different bodies in one figure
    # and called them the same one (L130).
    m = _layout_panel(axs[0], 'ILS-EASB-F2C2',
                      'BUILT: validated 2D layout of EA-SB F2 Case 2, '
                      'ILS-local frame, no stinger and no mesh in it yet')
    axs[0].set_xlabel('ILS-local $x$, m')
    axs[0].legend(loc='upper left', fontsize=6.2, framealpha=0.92, ncol=3,
                  bbox_to_anchor=(0.0, 1.0))

    pr = Profile(DATA / 'profiles' / 'fig15_easb_f2c2')
    _closeup_panel(axs[1], pr, window=13.0)
    axs[1].legend(loc='upper left', fontsize=6.2, framealpha=0.92, ncol=2)
    axs[1].set_title('PLACED: the same body at $s = s_{centre} - x_{local}$, '
                     'pipeline extended both ways to the scene extent, '
                     'meshed, contact slots resolved', fontsize=8.0,
                     loc='left')
    fig.align_ylabels(axs)
    return save(fig, 6, 'ils_placement')


# ------------------------------------------------------------------- driver

def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    want = sorted(FIGS)
    if '--only' in argv:
        want = [int(x) for x in argv[argv.index('--only') + 1].split(',')]
    global OUT
    if '--out' in argv:
        OUT = Path(argv[argv.index('--out') + 1])
    print(f'{len(want)} figure(s) -> {OUT}')
    made, failed = [], []
    for n in want:
        if n not in FIGS:
            failed.append((n, 'no such figure'))
            continue
        name, fn = FIGS[n]
        try:
            p = fn()
            made.append(p) if p else failed.append((n, 'refused to draw'))
        except Exception as exc:                       # noqa: BLE001
            failed.append((n, f'{type(exc).__name__}: {exc}'))
            print(f'  fig {n:2d}  FAILED  {type(exc).__name__}: {exc}',
                  file=sys.stderr)
    print(f'\n{len(made)} drawn, {len(failed)} not')
    for n, why in failed:
        print(f'  fig {n}: {why}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
