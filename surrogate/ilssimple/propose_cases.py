#!/usr/bin/env python3
"""propose_cases.py -- the ILS-SIMPLE training design, enumerated.

    python3 surrogate/ilssimple/propose_cases.py [--out CASES.txt]

Writes the case list the proposed dataset would run, so the DESIGN can be
reviewed before any of it is solved. It solves nothing and imports no
solver.

THE FOUR COMPONENT AXES are what GD-Simple can express and nothing else:

    EI_ratio   the body's bending stiffness over the pipe's
    L_body     how long that stiffened span is
    lift       how far the shroud holds the pipe off the roller arc
    L1         how long the lifted footprint is

They are sampled as a LATIN HYPERCUBE rather than gridded, because a
surrogate is fitted over the interior and a 4-level grid puts every point on
a face. The 16 corners are forced in on top of it so the hull is covered,
and the controls are forced in so the file carries its own gate.

LIFT, NOT DEPTH, IS THE AXIS. `V` is measured to the pipe CENTRELINE, so a
shroud at V = OD/2 lifts nothing at all and the first half-diameter of V is
spent reaching the pipe's own wall. Sampling V uniformly would spend a
fifth of the design on shrouds that are barely there; sampling lift makes
`lift = 0` the control it should be.

EI_RATIO IS SAMPLED IN LOG. Stiffness spans decades -- the measured
reductions sit at 1.5 to 12 -- and a surrogate asked about a ratio of 2 and
a ratio of 16 should see them equally resolved.

NOTHING IS RUN AND NOTHING IS GUESSED ABOUT COST. The per-case time in the
README was measured on this build: 37.7 s at a 2 x OD sweep step, whose
envelope differs from a 1 x OD step by 0.0006 strain points.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent

# -- the lay block, a full factorial ----------------------------------------
SECTIONS = ((10, 0.2731, 0.01270), (16, 0.4064, 0.01270), (24, 0.6096, 0.02461))
R_VALUES = (85.0, 115.0, 145.0)
TENSION_VALUES = (60.0, 180.0)

# -- the component block, sampled -------------------------------------------
EI_RATIO = (1.0, 16.0)        # log-uniform
L_BODY_OD = (2.5, 20.0)       # D
LIFT_OD = (0.0, 2.0)          # D;  V/D = lift/D + 0.5
L1_OD = (5.0, 20.0)           # D
N_LHS = 160
SEED = 20261015
L2_OD = 2.5                   # held: the taper is not an axis of this study

# A GD-Simple at EI_ratio 1.0 and lift 0 differs from plain pipe in exactly
# one way -- it cannot yield -- so where nothing yields it must be
# indistinguishable. That is only a CONTROL at a radius which does not yield;
# at R = 85 the same case is a result, not a control (results v4 section 6).
CONTROLS = ((1.0, 10.0, 0.0, 10.0), (1.0, 2.5, 0.0, 5.0),
            (1.0, 20.0, 0.0, 20.0))
CONTROL_R = 250.0


def lhs(n, seed):
    """One stratified sample per axis, shuffled independently."""
    rng = random.Random(seed)
    cols = []
    for _ in range(4):
        u = [(i + rng.random()) / n for i in range(n)]
        rng.shuffle(u)
        cols.append(u)
    return list(zip(*cols))


def component_points():
    """(EI_ratio, L_body_OD, lift_OD, L1_OD), sampled then cornered."""
    pts = []
    for u in lhs(N_LHS, SEED):
        ei = math.exp(math.log(EI_RATIO[0])
                      + u[0] * (math.log(EI_RATIO[1]) - math.log(EI_RATIO[0])))
        pts.append((round(ei, 4),
                    round(L_BODY_OD[0] + u[1] * (L_BODY_OD[1] - L_BODY_OD[0]), 4),
                    round(LIFT_OD[0] + u[2] * (LIFT_OD[1] - LIFT_OD[0]), 4),
                    round(L1_OD[0] + u[3] * (L1_OD[1] - L1_OD[0]), 4)))
    for a in EI_RATIO:
        for b in L_BODY_OD:
            for c in LIFT_OD:
                for d in L1_OD:
                    pts.append((a, b, c, d))
    return pts


def cases():
    out = []
    for ei, lb, lift, l1 in CONTROLS:
        for nps, OD, t in SECTIONS:
            out.append(dict(block='A', design='control', NPS=nps, OD=OD,
                            t_wall=t, R=CONTROL_R, tension_mt=120.0,
                            EI_ratio=ei, L_body_OD=lb, lift_OD=lift,
                            L1_OD=l1, L2_OD=L2_OD))
    for ei, lb, lift, l1 in component_points():
        for nps, OD, t in SECTIONS:
            for R in R_VALUES:
                for T in TENSION_VALUES:
                    out.append(dict(block='F', design='lhs+corners', NPS=nps,
                                    OD=OD, t_wall=t, R=R, tension_mt=T,
                                    EI_ratio=ei, L_body_OD=lb, lift_OD=lift,
                                    L1_OD=l1, L2_OD=L2_OD))
    for i, c in enumerate(out):
        c['case_id'] = f'{c["block"]}{i:05d}'
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path,
                    default=HERE / 'CASES_ilssimple_proposed.txt')
    a = ap.parse_args()
    cs = cases()
    sec = 37.7
    hdr = [f'# ILS-SIMPLE proposed training design -- {len(cs)} cases',
           f'# {len(SECTIONS)} pipe sizes x {len(R_VALUES)} radii x '
           f'{len(TENSION_VALUES)} tensions = '
           f'{len(SECTIONS) * len(R_VALUES) * len(TENSION_VALUES)} lay '
           f'configurations',
           f'# {N_LHS} Latin-hypercube points + 16 corners over '
           f'(EI_ratio, L_body, lift, L1); seed {SEED}',
           f'# block A = {sum(1 for c in cs if c["block"] == "A")} controls '
           f'at R = {CONTROL_R:.0f} m, where nothing yields',
           f'# measured {sec:.1f} s a case at a 2 x OD sweep step -> '
           f'{len(cs) * sec / 3600:.0f} core-hours, '
           f'{len(cs) * sec / 3600 / 3:.0f} h on three workers',
           '#',
           '# '.join(['']) + 'case_id block design NPS OD t_wall R '
           'tension_mt EI_ratio L_body_OD lift_OD L1_OD L2_OD']
    lines = [' '.join(str(c[k]) for k in
                      ('case_id', 'block', 'design', 'NPS', 'OD', 't_wall',
                       'R', 'tension_mt', 'EI_ratio', 'L_body_OD', 'lift_OD',
                       'L1_OD', 'L2_OD')) for c in cs]
    a.out.write_text('\n'.join(hdr + lines) + '\n')
    print(f'{a.out.name}: {len(cs)} cases '
          f'({sum(1 for c in cs if c["block"] == "A")} control, '
          f'{sum(1 for c in cs if c["block"] == "F")} factorial)')
    print(f'  {len(cs) * sec / 3600:.1f} core-hours at {sec:.1f} s a case, '
          f'{len(cs) * sec / 3600 / 3:.1f} h wall on three workers')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
