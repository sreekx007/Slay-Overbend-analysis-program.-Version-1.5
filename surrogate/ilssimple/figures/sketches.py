"""Dimensioned sketches of the ILS-SIMPLE dataset models.

Four figures, written beside this script:

  sk1_layout.png   the roller layout every case runs on (true scale, R = 85 m)
  sk2_sweep.png    where a passage starts and finishes, the travel, the step
                   and the pipeline window
  sk3_types.png    the three model types in the dataset, with their dimensions
  sk4_sets.png     the shortest and longest component of each set, to scale on
                   16 in pipe, against one 9 m roller bay

Roller positions come from the program itself (`sweep.scene_for`), not from
hand-entered numbers, so the layout figure follows the scene if it changes.
Component lengths follow `simple.build`: the shroud spans L1 + 2 x L2, the
component length L_comp is the longer of body and shroud, and the travel is
L_comp + 1 m + 1 m (`sweep.sweep_length`).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'rebuild'), REPO]
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from slay.study import sweep

INK = '#222222'; GREY = '#8a8a8a'; BLUE = '#2f6fd1'; RED = '#c0392b'
FILLP = '#d9d9d9'; FILLB = '#9fbcea'; FILLS = '#e9eef7'; WIN = '#fdebd0'
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans'})
SP = 9.0                       # roller spacing, m, every case
CLR = sweep.CLEAR_BEFORE       # 1.0 m each side


def dim(ax, x0, x1, y, text, color=BLUE, above=True, fs=8.5, off=None):
    ax.annotate('', xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle='<->', color=color, lw=0.9,
                                shrinkA=0, shrinkB=0))
    o = off if off is not None else 0.0
    ax.text((x0 + x1) / 2, y + o, text, ha='center',
            va='bottom' if above else 'top', color=color, fontsize=fs,
            bbox=dict(fc='white', ec='none', pad=0.2))


def vdim(ax, x, y0, y1, text, side='right', color=BLUE, fs=8.5, pad=0.25):
    ax.annotate('', xy=(x, y0), xytext=(x, y1),
                arrowprops=dict(arrowstyle='<->', color=color, lw=0.9,
                                shrinkA=0, shrinkB=0))
    ax.text(x + (pad if side == 'right' else -pad), (y0 + y1) / 2, text,
            ha='left' if side == 'right' else 'right', va='center',
            color=color, fontsize=fs, bbox=dict(fc='white', ec='none', pad=0.2))


def tidy(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=7.5, colors='#555555')


# ---------------------------------------------------------------- figure 1
def fig_layout():
    import math
    R = 85.0
    sc = sweep.scene_for(R=R, spacing=SP, L_comp=5.0, OD=0.4064)
    xb = sc.extent[0]                       # vessel-side end of the model, s < 0
    fig, ax = plt.subplots(figsize=(11, 5.0))

    def at(s):                              # plotted point for arc length s
        if s <= 0:
            return s, 0.0, 0.0
        th = s / R
        return R * math.sin(th), -R * (1 - math.cos(th)), th
    ss = [xb + (54.0 - xb) * i / 400 for i in range(401)]
    pts = [at(v) for v in ss]
    ax.plot([p_[0] for p_ in pts], [p_[1] for p_ in pts], color=INK, lw=2.2, zorder=3)
    ax.plot([xb, -45.0], [0, 0], color='#bbbbbb', lw=6, zorder=2, solid_capstyle='butt')
    for st in sc.stations:
        x, y, th = at(st.s_arc)
        nx, ny = math.sin(th), -math.cos(th)            # below the pipe
        cx, cy = x + 0.75 * nx, y + 0.75 * ny
        ax.add_patch(plt.Circle((cx, cy), 0.6, fc=INK if st.name == 'VR5' else 'white',
                                ec=RED if st.name == 'SR2' else INK, lw=1.0, zorder=4))
        ax.text(x + 2.4 * nx, y + 2.4 * ny, st.name, ha='center', va='center', fontsize=8,
                color=RED if st.name == 'SR2' else INK,
                fontweight='bold' if st.name == 'SR2' else None)
    for s0 in (-27, -9):
        dim(ax, s0, s0 + 9, 1.4, '9 m', off=0.1)
    ax.text((xb - 45) / 2, 1.4, 'feed buffer\ntravel + 1 m', ha='center', va='bottom',
            fontsize=7.5, color='#555555')
    ax.text(-45, -4.2, 'VR5 = anchor\n(fixed end)', ha='center', va='top', fontsize=7.5)
    ax.text(-22.5, 5.6, 'vessel rollers VR1-VR5, level, 9 m apart', ha='center', fontsize=8,
            color='#444444')
    ax.annotate('', xy=(-2, 3.8), xytext=(-10, 3.8),
                arrowprops=dict(arrowstyle='->', color='#444444', lw=0.9))
    ax.text(-10.5, 3.8, 'pipe travels', ha='right', va='center', fontsize=7.5, color='#444444')
    ax.annotate('SR1: stinger hinge, s = 0', xy=(0, -3.1), xytext=(-14, -10),
                fontsize=8, arrowprops=dict(arrowstyle='-', color=GREY, lw=0.6))
    x2, y2, _ = at(9.0)
    ax.annotate('SR2, s = 9 m: every passage\nstarts and ends here', xy=(x2, y2 + 0.2),
                xytext=(2, 5.0), fontsize=8, color=RED,
                arrowprops=dict(arrowstyle='-', color=RED, lw=0.7))
    ax.text(20, 3.2, 'stinger rollers SR1-SR7, 9 m apart on an arc of\n'
            'radius R = 85, 115 or 140 m (drawn at 85 m, true scale)', fontsize=8,
            color='#444444', va='bottom')
    x7, y7, th7 = at(54.0)
    ax.annotate('', xy=(x7 + 6 * math.cos(th7), y7 - 6 * math.sin(th7)), xytext=(x7, y7),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.8))
    ax.text(x7 + 6.5, y7 - 4.0, 'lay tension T\n100 or 200 MT', fontsize=8, color=BLUE,
            ha='left', va='top')
    ax.set_aspect('equal'); ax.set_xlim(xb - 2, 74); ax.set_ylim(-25, 8)
    ax.set_xlabel('horizontal distance from SR1, m', fontsize=8, color='#444444')
    ax.set_ylabel('height, m', fontsize=8, color='#444444')
    ax.set_title('Figure 1. The roller layout every case runs on', loc='left',
                 fontsize=10, fontweight='bold')
    tidy(ax); fig.tight_layout(); fig.savefig(os.path.join(HERE, 'sk1_layout.png'), dpi=170)
    plt.close(fig)


# ---------------------------------------------------------------- figure 2
def roller_line(ax, y, s_lo, s_hi, names=True):
    ax.plot([s_lo, s_hi], [y, y], color=GREY, lw=0.6, zorder=1)
    for s, n in ((-9, 'VR1'), (0, 'SR1'), (9, 'SR2'), (18, 'SR3'), (27, 'SR4')):
        if s_lo <= s <= s_hi:
            ax.add_patch(Polygon([(s, y - 0.05), (s - 0.45, y - 0.75), (s + 0.45, y - 0.75)],
                                 closed=True, fc='white', ec=RED if n == 'SR2' else INK,
                                 lw=1.0 if n == 'SR2' else 0.7, zorder=3))
            if names:
                ax.text(s, y - 1.2, n, ha='center', va='top', fontsize=7.5,
                        color=RED if n == 'SR2' else INK,
                        fontweight='bold' if n == 'SR2' else None)


def component(ax, y, c, L_body, L1, L2, h=0.45, label=None):
    """Body (blue) and shroud (pale) drawn along s, centred at c."""
    if L1:
        a = c - L1 / 2 - L2; b = c + L1 / 2 + L2
        ax.add_patch(Polygon([(a, y), (c - L1 / 2, y - h), (c + L1 / 2, y - h), (b, y)],
                             closed=True, fc=FILLS, ec=BLUE, lw=0.9, zorder=4))
    if L_body:
        ax.add_patch(Rectangle((c - L_body / 2, y - 0.02), L_body, h, fc=FILLB,
                               ec=BLUE, lw=0.9, zorder=5))
    if label:
        ax.text(c, y + h + 0.15, label, ha='center', va='bottom', fontsize=7.5, color='#0b2a5c')


def fig_sweep():
    # an S3-like component on 16 in pipe: body 10 D, L1 = body + 8 D, V = L2 = 1 D
    OD = 0.4064; Lb = 10 * OD; L1 = 18 * OD; L2 = 1 * OD
    Lc = max(Lb, L1 + 2 * L2); T = sweep.sweep_length(Lc)
    c0 = 9 - CLR - Lc / 2; c1 = c0 + T
    W = Lb / 2 + SP
    fig, axs = plt.subplots(2, 1, figsize=(11, 5.6), sharex=True)
    s_lo, s_hi = -16, 30
    for ax, c, title in ((axs[0], c0, 'START  (shift 0): the leading edge is 1 m short of SR2'),
                         (axs[1], c1, 'FINISH (shift = travel): the trailing edge is 1 m past SR2')):
        ax.add_patch(Rectangle((c - W, -0.95), 2 * W, 2.25, fc=WIN, ec='none', zorder=0))
        ax.text(c - W + 0.2, 1.15, 'pipeline window', fontsize=7.5, color='#9a5b00', va='top')
        roller_line(ax, 0, s_lo, s_hi)
        ax.plot([s_lo, s_hi], [0.0, 0.0], color=INK, lw=2.0, zorder=2)
        component(ax, 0.0, c, Lb, L1, L2, label='component')
        ax.plot([c, c], [-0.6, 0.9], color=GREY, lw=0.6, ls=':', zorder=1)
        dim(ax, c - W, c, 1.75, 'L_body/2 + 9 m', color='#9a5b00', off=0.08, fs=8)
        dim(ax, c, c + W, 1.75, 'L_body/2 + 9 m', color='#9a5b00', off=0.08, fs=8)
        ax.set_title(title, loc='left', fontsize=9, fontweight='bold')
        ax.set_ylim(-2.4, 2.8); ax.set_yticks([]); tidy(ax); ax.spines['left'].set_visible(False)
    # start dims
    a0 = axs[0]
    lead0 = c0 + Lc / 2
    dim(a0, lead0, 9, -1.95, '', above=False, fs=8)
    a0.text(9.3, -1.95, '1 m', fontsize=8, color=BLUE, va='center')
    dim(a0, c0 - Lc / 2, lead0, -1.95, f'L_comp = {Lc:.2f} m', above=False, off=-0.05, fs=8)
    a1 = axs[1]
    trail1 = c1 - Lc / 2
    dim(a1, 9, trail1, -1.95, '', above=False, fs=8)
    a1.text(trail1 + 0.3, -1.95, '1 m', fontsize=8, color=BLUE, va='center')
    # travel: centre start to centre finish
    a1.plot([c0, c0], [-0.6, 2.4], color=GREY, lw=0.6, ls=':')
    dim(a1, c0, c1, 2.35, f'travel = L_comp + 2 m = {T:.2f} m', off=0.06, fs=8)
    a1.text(c1 + 0.6, 2.35, f'solved every 1 x OD ({OD:.3f} m),\nplus where an edge crosses a roller',
            fontsize=7.5, color=BLUE, va='center')
    a1.set_xlim(s_lo, s_hi)
    a1.set_xlabel('distance along the pipe from SR1, s, m  (pipe moves left to right, '
                  'vessel on the left, stinger tip on the right)', fontsize=8, color='#444444')
    fig.suptitle(f'Figure 2. One passage: body 10 D, shroud L1 = 18 D, L2 = V = 1 D, on 16 in pipe',
                 x=0.01, ha='left', fontsize=10, fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'sk2_sweep.png'), dpi=170); plt.close(fig)


# ---------------------------------------------------------------- figure 3
def elevation(ax, L_body, L1, L2, V, title, notes, l1_label='L1 = L_body + 0, 4 or 8 D'):
    """Side view in pipe diameters, x from the component centre."""
    span = max(L_body, (L1 + 2 * L2) if L1 else 0)
    xl = (-span / 2 - 3, span / 2 + 3)
    ax.fill_between(xl, [-0.5, -0.5], [0.5, 0.5], color=FILLP, lw=0, zorder=1)
    ax.plot(xl, [0.5, 0.5], color=INK, lw=0.8); ax.plot(xl, [-0.5, -0.5], color=INK, lw=0.8)
    ax.plot(xl, [0, 0], color=GREY, lw=0.5, ls=(0, (6, 3)))
    ax.text(xl[0] + 0.2, 0, 'pipe', va='center', fontsize=7.5, color='#444444')
    if L_body:
        hb = L_body / 2
        ax.add_patch(Rectangle((-hb, -0.5), L_body, 1.0, fc=FILLB, ec=BLUE, lw=0.9, zorder=3))
        ax.text(0, 0, 'body\npipe section, elastic, E free', ha='center', va='center',
                fontsize=7, color='#0b2a5c', zorder=4, linespacing=1.1)
        dim(ax, -hb, hb, 0.85, f'L_body', off=0.05)
    if L1:
        h1 = L1 / 2
        ax.add_patch(Polygon([(-h1 - L2, -0.5), (-h1, -V), (h1, -V), (h1 + L2, -0.5)],
                             closed=True, fc=FILLS, ec=BLUE, lw=1.2, zorder=2))
        ax.text(0, -(0.5 + V) / 2 - 0.05, 'shroud (takes the roller contact)', ha='center',
                va='center', fontsize=7.5, color=BLUE, zorder=4)
        dim(ax, -h1, h1, -V - 1.0, l1_label, above=False, off=-0.05)
        dim(ax, h1, h1 + L2, -V - 1.0, 'L2 = V', above=False, off=-0.05)
        xv = h1 + L2 + 1.0
        ax.plot([h1, xv + 0.3], [-V, -V], color=BLUE, lw=0.5, ls=':')
        vdim(ax, xv, 0, -V, 'V (from centreline)')
        vdim(ax, -h1 - L2 - 1.0, -0.5, -V, 'lift = V - D/2', side='left')
        # roller under the flat
        ax.add_patch(Polygon([(0, -V - 0.02), (-0.35, -V - 0.6), (0.35, -V - 0.6)],
                             closed=True, fc='white', ec=INK, lw=0.7, zorder=3))
        ax.text(0.5, -V - 0.35, 'roller', fontsize=7, color='#444444', va='center')
    else:
        ax.add_patch(Polygon([(0, -0.52), (-0.5, -1.25), (0.5, -1.25)],
                             closed=True, fc='white', ec=INK, lw=0.7, zorder=3))
        ax.text(0.65, -0.95, 'roller bears on the body directly (V = 0.5 D, no shroud)',
                fontsize=7.5, color='#444444', va='center')
    vdim(ax, xl[1] - 0.6, -0.5, 0.5, 'D', side='left', color=GREY, fs=8)
    dim(ax, -span / 2, span / 2, 1.75 if L_body else 0.95, 'L_comp = longer of L_body and L1 + 2 L2',
        color=INK, off=0.05, fs=8)
    ax.set_xlim(*xl); ax.set_ylim(-max(V, 0.5) - 2.3, 2.5); ax.set_aspect('equal')
    ax.set_title(title, loc='left', fontsize=9.5, fontweight='bold')
    ax.text(xl[1], 2.45, notes, ha='right', va='top', fontsize=7.5, color='#444444')
    ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]


def fig_types():
    fig, axs = plt.subplots(3, 1, figsize=(10, 9.2),
                            gridspec_kw=dict(height_ratios=[5.6, 5.6, 3.6]))
    elevation(axs[0], 6, 10, 1.5, 1.5, 'A. Body + shroud   (block F, V above 0.5 D)',
              'S1, S2, S3: 5,508 rows')
    elevation(axs[1], 0, 6, 1.5, 1.5, 'B. Shroud only   (block B baseline, no body)',
              'S1, S3: 1,116 rows', l1_label='L1 = a set body length + 0, 4 or 8 D')
    elevation(axs[2], 6, 0, 0, 0.5, 'C. Body only   (block F, V = 0.5 D)',
              'S1, S3: 648 rows')
    fig.suptitle('Figure 3. The three model types in the dataset (schematic, in pipe diameters D)',
                 x=0.01, ha='left', fontsize=10, fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'sk3_types.png'), dpi=170); plt.close(fig)


# ---------------------------------------------------------------- figure 4
def fig_sets():
    OD = 0.4064
    rows = [  # set, label, L_body, L1, L2 (all in D)
        ('S1', 'shortest: body 1 D, no shroud', 1, 0, 0),
        ('S1', 'longest: body 5 D, L1 13 D, L2 0.75 D', 5, 13, 0.75),
        ('S2', 'shortest: body 2 D, L1 2 D, L2 1.5 D', 2, 2, 1.5),
        ('S2', 'longest: body 4 D, L1 12 D, L2 4 D', 4, 12, 4),
        ('S3', 'shortest: body 10 D, no shroud', 10, 0, 0),
        ('S3', 'longest: body 30 D (12.19 m cap), L1 38 D, L2 2 D', 30, 38, 2),
        ('S3 B', 'longest baseline: no body, L1 48 D, L2 2 D', 0, 48, 2),
    ]
    fig, ax = plt.subplots(figsize=(11, 6.2))
    y = 0.0
    for k, (st, lab, Lb, L1, L2) in enumerate(rows):
        y = -k * 2.0
        Lc = max(Lb, (L1 + 2 * L2) if L1 else 0) * OD
        T = sweep.sweep_length(Lc)
        c0 = 9 - CLR - Lc / 2
        roller_line(ax, y, -14, 34, names=(k == len(rows) - 1))
        ax.plot([-14, 34], [y, y], color=INK, lw=1.4, zorder=2)
        component(ax, y, c0, Lb * OD, L1 * OD, L2 * OD, h=0.38)
        ax.add_patch(Rectangle((c0, y + 0.55), T, 0.14, fc=BLUE, ec='none', alpha=0.35, zorder=1))
        ax.text(c0 + T + 0.4, y + 0.62, f'centre travels {T:.1f} m', fontsize=7.5,
                color=BLUE, va='center')
        ax.text(-14.5, y + 0.15, f'{st}  {lab}\nL_comp {Lc:.2f} m', ha='right', va='center',
                fontsize=7.5, color=INK)
    ax.set_xlim(-38, 40); ax.set_ylim(y - 2.2, 1.6)
    ax.set_yticks([]); tidy(ax); ax.spines['left'].set_visible(False)
    ax.set_xlabel('distance along the pipe from SR1, m  (16 in pipe; each component drawn '
                  'at its start position, leading edge 1 m short of SR2)', fontsize=8, color='#444444')
    ax.set_title('Figure 4. Shortest and longest component of each set, to scale on 16 in pipe',
                 loc='left', fontsize=10, fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'sk4_sets.png'), dpi=170); plt.close(fig)


if __name__ == '__main__':
    fig_layout(); fig_sweep(); fig_types(); fig_sets()
    print('written to', HERE)
