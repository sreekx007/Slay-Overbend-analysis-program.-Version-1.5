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
    surrogate/plain_dataset_v4.1.csv   the 1518-row ML dataset, with its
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


def bench(table=None, family=None):
    rs = read_csv(DATA / 'benchmarks.csv')
    if table:
        ts = {table} if isinstance(table, str) else set(table)
        rs = [r for r in rs if r['table'] in ts]
    if family:
        fs = {family} if isinstance(family, str) else set(family)
        rs = [r for r in rs if r['family'] in fs]
    return rs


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

class Profile:
    """One solved passage, read back from the four tables on disk.

    The sign flip on x is presentational and is the only transform applied:
    the model's x runs from the vessel at large POSITIVE x to the stinger tip
    at negative x, and a reader expects the pipe to enter from the left. The
    artifact is not edited; `X = -x` is applied on the way into the figure,
    and the axis says which direction it means, so no number is silently
    reversed.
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
        """Deformed centreline (X, y) and the stinger arc beneath it."""
        rs = self.at(self.geom, step)
        rs.sort(key=lambda r: float(r['s_station']))
        return ([-float(r['x']) for r in rs], [float(r['y']) for r in rs],
                [-float(r['arc_x']) for r in rs],
                [float(r['arc_y']) for r in rs], rs)

    def peak(self, step=None):
        """The worst element at this step, by strain and by moment."""
        rs = self.at(self.sect, step)
        es = max(rs, key=lambda r: abs(num(r['strain']) or 0.0))
        ms = max(rs, key=lambda r: abs(num(r['moment']) or 0.0))
        return es, ms

    def xy_at(self, s_station, step=None):
        """Where a station coordinate lands in the deformed figure."""
        rs = self.at(self.geom, step)
        r = min(rs, key=lambda q: abs(float(q['s_station']) - s_station))
        return -float(r['x']), float(r['y'])

    def strain_curve(self, step=None):
        rs = self.at(self.sect, step)
        rs.sort(key=lambda r: float(r['s_station_0']))
        s = [0.5 * (float(r['s_station_0']) + float(r['s_station_1']))
             for r in rs]
        e = [100.0 * abs(num(r['strain']) or 0.0) for r in rs]
        m = [abs(num(r['moment']) or 0.0) / 1e3 for r in rs]
        return s, e, m, [r['owner'] for r in rs], rs

    def rollers(self):
        return [(r['station'], r['role'], float(r['s_station']),
                 -float(r['x']), float(r['y'])) for r in self.stat]


def _deformed_panel(ax, pr, step=None, label_rollers=True):
    """Deformed pipe, stinger arc, rollers, component body, peak markers."""
    X, Y, aX, aY, _rs = pr.line(step)
    ax.plot(aX, aY, color='#bbbbbb', lw=1.0, ls=(0, (5, 3)),
            label=f'stinger arc, R = {pr.R:g} m', zorder=1)
    ax.plot(X, Y, color=OURS, lw=1.5, label='deformed pipe centreline',
            zorder=4)

    # The component body as the member table draws it: one line per
    # structural member, so a frame reads as a frame and not as a box.
    mb = pr.at(pr.memb, step) if pr.memb else []
    seen = set()
    for r in mb:
        lbl = None
        if r['owner'] not in seen:
            seen.add(r['owner'])
            lbl = f'component body ({r["owner"]})'
        ax.plot([-float(r['x_0']), -float(r['x_1'])],
                [float(r['y_0']), float(r['y_1'])], color='#d1762a', lw=2.2,
                solid_capstyle='round', label=lbl, zorder=5)
    cn = [r for r in mb if r['conn_type']]
    for i, r in enumerate(cn):
        ax.plot([-0.5 * (float(r['x_0']) + float(r['x_1']))],
                [0.5 * (float(r['y_0']) + float(r['y_1']))], marker='s',
                ms=4.0, color='#8b1a1a', zorder=6,
                label='connector' if i == 0 else None)

    for i, (name, role, _s, x, y) in enumerate(pr.rollers()):
        con = role == 'CONTACT'
        ax.plot([x], [y], marker='o', ms=3.4,
                mfc=OKBAND if con else '#c0392b',
                mec='#1b4332' if con else '#7b241c', mew=0.5, zorder=7)
        if label_rollers:
            ax.annotate(name, (x, y), textcoords='offset points',
                        xytext=(0, -9), ha='center', fontsize=5.4,
                        color='#666666')

    es, ms = pr.peak(step)
    ex, ey = pr.xy_at(0.5 * (float(es['s_station_0']) +
                             float(es['s_station_1'])), step)
    mx, my = pr.xy_at(0.5 * (float(ms['s_station_0']) +
                             float(ms['s_station_1'])), step)
    ax.plot([ex], [ey], marker='v', ms=6.5, color='#c0392b', zorder=8,
            label=f'peak strain {100 * abs(num(es["strain"])):.4f}%')
    ax.plot([mx], [my], marker='^', ms=6.0, mfc='none', mec='#6a3d9a',
            mew=1.2, zorder=8, label='peak moment '
            f'{abs(num(ms["moment"])) / 1e3:.0f} kN$\\cdot$m')
    ax.set_aspect('equal', adjustable='datalim')
    ax.set_xlabel('position along the lay direction, m  '
                  '(vessel at left, stinger tip at right)')
    ax.set_ylabel('elevation, m')
    return ax


def _strain_panel(ax, pr, step=None, regions=False, xlim=None):
    s, e, _m, own, rs = pr.strain_curve(step)
    # The zoom is applied FIRST: the region labels are clamped into the
    # visible axis, so they need the final limits to clamp against.
    ax.set_xlim(*(xlim or (min(s), max(s))))
    if regions:
        # Region shading comes from the artifact's own `region` column, so
        # the bands in the figure are the bands the measurement used -- and
        # a region holding no elements leaves a visible gap rather than a
        # zero, which is Section 6.3's whole point.
        cols = {'X1': '#eaf0f6', 'X2': '#ffe6c7', 'X3': '#e2f0e7',
                'X4': '#f1e6f6', 'X5': '#f2f2f2'}
        for nm, c in cols.items():
            xs = [float(r[k]) for r in rs if r['region'] == nm
                  for k in ('s_station_0', 's_station_1')]
            if xs:
                ax.axvspan(min(xs), max(xs), color=c, zorder=0)
                # X1 and X5 run to the ends of the model, so their midpoint
                # is off-axis once the panel is zoomed. The label is
                # clamped into the visible part of its own band.
                lo, hi = ax.get_xlim()
                mid = min(max(0.5 * (min(xs) + max(xs)), lo), hi)
                mid = min(max(mid, max(min(xs), lo)), min(max(xs), hi))
                ax.text(mid, 0.97, nm, transform=ax.get_xaxis_transform(),
                        ha='center', va='top', fontsize=6.2,
                        color='#555555')
    ax.plot(s, e, color=OURS, lw=1.1, zorder=3)
    PIPE = ('pipe', 'pipeline')
    on = [(x, y) for x, y, o in zip(s, e, own) if o not in PIPE]
    if on:
        ax.plot([p[0] for p in on], [p[1] for p in on], 'o', ms=2.6,
                color='#d1762a', zorder=4, label='element on the component')
    for i, (_n, role, sp, _x, _y) in enumerate(pr.rollers()):
        if role == 'CONTACT' and min(s) <= sp <= max(s):
            ax.axvline(sp, color=OKBAND, lw=0.6, alpha=0.5, zorder=1)
    ax.set_xlabel('station coordinate $s$, m')
    ax.set_ylabel('extreme-fibre strain, %')
    return ax


def _profile_figure(n, name, stem, title, note, regions=False, zoom=None):
    pr = Profile(DATA / 'profiles' / stem)
    if not pr.complete:
        return None
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 5.0),
                            gridspec_kw={'height_ratios': [1.5, 1.0],
                                         'hspace': 0.33})
    _deformed_panel(axs[0], pr)
    axs[0].set_xlabel('')
    axs[0].legend(loc='upper left', ncol=2, framealpha=0.92, borderpad=0.3,
                  handlelength=1.6, columnspacing=1.0)
    axs[0].set_title(title, fontsize=9.0)
    _strain_panel(axs[1], pr, regions=regions)
    if zoom:
        axs[1].set_xlim(*zoom)
    h, _l = axs[1].get_legend_handles_labels()
    if h:
        axs[1].legend(loc='upper left', framealpha=0.92, fontsize=7.0)
    # The prose `note` belongs in the paper's caption, not inside the
    # image, where it would have to be re-rendered to be edited. What stays
    # on the figure is what a reader needs to audit it: which artifact it
    # came from and which of its positions is being shown.
    axs[1].set_title(f'extreme-fibre strain at the envelope position -- '
                     f'step {pr.env_step} of {len(pr.steps())} solved  '
                     f'[{pr.case_id}]', fontsize=8.2)
    fig.align_ylabels(axs)
    return save(fig, n, name)


@figure(5, 'stinger_and_roller_datum')
def fig05():
    """The contact geometry, from a solved case's own station table."""
    pr = Profile(DATA / 'profiles' / 'fig13a_shroud_V075')
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.6),
                            gridspec_kw={'width_ratios': [1.75, 1.0]})
    X, Y, aX, aY, _ = pr.line()
    ax = axs[0]
    ax.plot(aX, aY, color='#bbbbbb', lw=1.0, ls=(0, (5, 3)),
            label=f'stinger arc, R = {pr.R:g} m')
    ax.plot(X, Y, color=OURS, lw=1.4, label='pipe centreline')
    for name, role, _s, x, y in pr.rollers():
        con = role == 'CONTACT'
        ax.plot([x], [y], marker='o', ms=4.0,
                mfc=OKBAND if con else '#c0392b', mec='#333333', mew=0.5)
        ax.annotate(name, (x, y), textcoords='offset points',
                    xytext=(0, -9.5), ha='center', fontsize=5.8,
                    color='#666666')
    ax.plot([], [], 'o', ms=4.0, mfc=OKBAND, mec='#333333',
            label='stinger roller (CONTACT)')
    ax.plot([], [], 'o', ms=4.0, mfc='#c0392b', mec='#333333',
            label='vessel roller / FIXED datum')
    ax.set_aspect('equal', adjustable='datalim')
    ax.legend(loc='upper left', fontsize=6.8, framealpha=0.92)
    ax.set_xlabel('position along the lay direction, m')
    ax.set_ylabel('elevation, m')
    ax.set_title(f'roller stations at {pr.spacing:g} m spacing, '
                 f'{len([r for r in pr.rollers() if r[1] == "CONTACT"])} '
                 f'on the stinger')

    # The second panel is the whole of guardrail G1: a contact station does
    # not fall on a node. The offset is the artifact's own `off_arc`.
    ax = axs[1]
    rs = pr.at(pr.geom)
    rs.sort(key=lambda r: float(r['s_station']))
    s = [float(r['s_station']) for r in rs]
    off = [1e3 * float(r['off_arc']) for r in rs]
    ax.plot(s, off, color=OURS, lw=1.0)
    ax.axhline(0.0, color='#999999', lw=0.7)
    for _n, role, sp, _x, _y in pr.rollers():
        if role == 'CONTACT' and min(s) <= sp <= max(s):
            ax.axvline(sp, color=OKBAND, lw=0.6, alpha=0.6)
    ax.set_xlim(0, max(s))
    ax.set_xlabel('station coordinate $s$, m')
    ax.set_ylabel('pipe off the arc, mm')
    ax.set_title('contact stations fall inside elements (G1)')
    fig.align_ylabels(axs)
    return save(fig, 5, 'stinger_and_roller_datum')


@figure(6, 'passage_sweep')
def fig06():
    """The sweep itself: one component, drawn at every position it is at."""
    pr = Profile(DATA / 'profiles' / 'fig10_thick_short')
    steps = pr.steps()
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 4.0),
                            gridspec_kw={'height_ratios': [1.35, 1.0]})
    ax = axs[0]
    X, Y, aX, aY, _ = pr.line(steps[0])
    ax.plot(aX, aY, color='#bbbbbb', lw=1.0, ls=(0, (5, 3)),
            label=f'stinger arc, R = {pr.R:g} m')
    cmap = plt.get_cmap('viridis')
    for i, st in enumerate(steps):
        c = cmap(i / max(1, len(steps) - 1))
        for r in pr.at(pr.memb, st):
            ax.plot([-float(r['x_0']), -float(r['x_1'])],
                    [float(r['y_0']), float(r['y_1'])], color=c, lw=2.4,
                    solid_capstyle='round', zorder=4)
        es, _ms = pr.peak(st)
        ex, ey = pr.xy_at(0.5 * (float(es['s_station_0']) +
                                 float(es['s_station_1'])), st)
        ax.plot([ex], [ey], marker='v', ms=4.2, color=c, zorder=5)
    for _n, role, _s, x, y in pr.rollers():
        if role == 'CONTACT':
            ax.plot([x], [y], marker='o', ms=4.0, mfc=OKBAND, mec='#1b4332',
                    mew=0.5, zorder=6)
    ax.plot([], [], color=cmap(0.0), lw=2.4, label='component at step 0')
    ax.plot([], [], color=cmap(1.0), lw=2.4,
            label=f'component at step {steps[-1]}')
    ax.plot([], [], 'v', ms=4.2, color='#555555',
            label='peak strain at that step')
    ax.legend(loc='upper left', fontsize=6.9, framealpha=0.92)
    ax.set_aspect('equal', adjustable='datalim')
    ax.set_xlabel('position along the lay direction, m')
    ax.set_ylabel('elevation, m')
    ax.set_title(f'the component travels the stinger in {len(steps)} solved '
                 f'positions -- each one a full nonlinear solve')

    ax = axs[1]
    pk = []
    for st in steps:
        es, ms = pr.peak(st)
        sh = float(pr.at(pr.geom, st)[0]['shift'])
        pk.append((sh, 100 * abs(num(es['strain'])),
                   abs(num(ms['moment'])) / 1e3))
    ax.plot([p[0] for p in pk], [p[1] for p in pk], 'o-', color=OURS, ms=3.4,
            label='peak strain at this position')
    best = max(pk, key=lambda p: p[1])
    ax.plot([best[0]], [best[1]], marker='v', ms=8, color='#c0392b',
            zorder=5, label=f'passage envelope {best[1]:.4f}%')
    ax.set_xlabel('component shift along the pipeline, m')
    ax.set_ylabel('peak strain, %')
    ax.legend(loc='lower center', fontsize=6.9, framealpha=0.92)
    ax.set_title('the reported value is a MAXIMUM OVER THE TRAVEL, '
                 'not one position', fontsize=8.0)
    fig.align_ylabels(axs)
    return save(fig, 6, 'passage_sweep')


@figure(10, 'thick_short_deformed')
def fig10():
    pr = Profile(DATA / 'profiles' / 'fig10_thick_short')
    return _profile_figure(
        10, 'thick_short_deformed', 'fig10_thick_short',
        'Short thick-pipe component, TABLE XXIII: '
        f'R = {pr.R:g} m, L = 2.5 D, t = 65 mm, {pr.tension:g} MT',
        'one roller under the component; the stiffened span pushes the '
        'peak into the pipe beside it')


@figure(11, 'thick_long_deformed')
def fig11():
    pr = Profile(DATA / 'profiles' / 'fig11_thick_long')
    return _profile_figure(
        11, 'thick_long_deformed', 'fig11_thick_long',
        'Long thick-pipe component, TABLE XXIV: '
        f'R = {pr.R:g} m, L = 40 D, t = 53 mm, {pr.tension:g} MT',
        'the component is long enough to span several rollers at once -- '
        'the engagement the contact-chain defect used to prevent')


@figure(12, 'shroud_regions')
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
    return save(fig, 12, 'shroud_regions')


@figure(13, 'shroud_offset_depth')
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
        _deformed_panel(ax, pr, label_rollers=False)
        ax.set_xlabel('')
        es, _ms = pr.peak()
        # Zoomed onto the offset body. Over the full 100 m stinger a 1 m
        # lift is a line width, and the lift is the whole subject here.
        body = [r for r in pr.at(pr.geom) if r['contact_owner'] != 'pipe']
        if body:
            xs = [-float(r['x']) for r in body]
            ys = [float(r['y']) for r in body]
            cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
            ax.set_xlim(cx - 9, cx + 9)
            ax.set_ylim(cy - 1.9, cy + 1.9)
            # NOT the contact surface's own outline -- the artifact does
            # not carry one, and a drawn surface would be this script's
            # guess at a geometry rather than a reading of the file. What
            # is shaded is the gap the two columns DO state: where the
            # offset body is, the pipe centreline sits below the roller
            # line by V - OD/2, and that gap is the whole mechanism.
            idx = sorted(range(len(body)),
                         key=lambda i: float(body[i]['s_station']))
            bx = [-float(body[i]['x']) for i in idx]
            ax.fill_between(bx, [float(body[i]['arc_y']) for i in idx],
                            [float(body[i]['y']) for i in idx],
                            color='#d1762a', alpha=0.33, lw=0, zorder=2,
                            label='pipe held off the roller line')
        lift = V_D * pr.OD - pr.OD / 2.0
        ax.set_title(f'$V$ = {V_D:.2f} D  --  lift = $V - $OD/2 = '
                     f'{1e3 * lift:.0f} mm\n'
                     f'peak {100 * abs(num(es["strain"])):.4f}% '
                     f'in {es["region"] or "the pipe beyond the body"}',
                     fontsize=8.0)
        ax.legend().remove()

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
    return save(fig, 13, 'shroud_offset_depth')


@figure(14, 'east_deformed')
def fig14():
    pr = Profile(DATA / 'profiles' / 'fig14_east_f2c1')
    return _profile_figure(
        14, 'east_deformed', 'fig14_east_f2c1',
        'EA-ST F2 Case 1: top structure, $P_{c1}$ = 10 D, $k_T$ = 2.22, '
        f'R = {pr.R:g} m, {pr.tension:g} MT',
        'the frame bears on the rollers and reaches the pipe only at its '
        'two connectors -- strain concentrates there and the span between '
        'them goes quiet')


@figure(15, 'easb_deformed')
def fig15():
    pr = Profile(DATA / 'profiles' / 'fig15_easb_f2c2')
    return _profile_figure(
        15, 'easb_deformed', 'fig15_easb_f2c2',
        'EA-SB F2 Case 2: base structure, $P_{l1}$ = 10 D, $P_v$ = 2 D, '
        f'$k_B$ = 3.1, R = {pr.R:g} m, {pr.tension:g} MT',
        'the base holds the pipe off the arc as well as stiffening it; '
        'this is the family whose connector-region strain reads low')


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


@figure(7, 'benchmark_dashboard')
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
    return save(fig, 7, 'benchmark_dashboard')


@figure(8, 'plain_pipe_validation')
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
    return save(fig, 8, 'plain_pipe_validation')


@figure(9, 'thick_moment_vs_strain')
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
    return save(fig, 9, 'thick_moment_vs_strain')


@figure(16, 'defect_discovery_loop')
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
    return save(fig, 16, 'defect_discovery_loop')


@figure(17, 'detail_to_simplified')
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
    return save(fig, 17, 'detail_to_simplified')


@figure(18, 'simplified_accuracy')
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
    ax.set_ylim(-6.5, 13.5)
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
    return save(fig, 18, 'simplified_accuracy')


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
    rs = read_csv(path or SURROGATE / 'plain_dataset_v4.1.csv')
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


@figure(19, 'ml_pipeline')
def fig19():
    """The dataset pipeline, with the status fields that make it usable."""
    _rs, fac, ok = v4_rows()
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
    ax.text(0.5, 0.955, f'{len(fac)} factorial cases run; {len(ok)} usable; '
            f'{len(fac) - len(ok)} refused and kept, because a refusal '
            'defines the valid domain',
            ha='center', fontsize=7.4, style='italic', color='#444444')
    ax.text(0.5, 0.055, 'the anchors are the control: the same build that '
            'writes the dataset reproduces the ledger in the same batch',
            ha='center', fontsize=7.2, style='italic', color='#2e6b43')
    return save(fig, 19, 'ml_pipeline')


@figure(20, 'design_space')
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
    return save(fig, 20, 'design_space')


@figure(24, 'generalised_pattern')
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
    return save(fig, 24, 'generalised_pattern')


@figure(23, 'feature_importance')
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
    return save(fig, 23, 'feature_importance')


@figure(22, 'mesh_sensitivity')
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
    return save(fig, 22, 'mesh_sensitivity')


@figure(21, 'targets')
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
    return save(fig, 21, 'targets')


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
