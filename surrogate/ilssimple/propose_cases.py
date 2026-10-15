#!/usr/bin/env python3
"""propose_cases.py -- the ILS-SIMPLE training design, enumerated.

    python3 surrogate/ilssimple/propose_cases.py

Writes the case list the dataset would run, so the DESIGN can be reviewed
before any of it is solved. It solves nothing and imports no solver.

THE DESIGN IS GIVEN, NOT SAMPLED. An earlier version of this file drew a
Latin hypercube over four continuous axes. It was replaced on 15 Oct 2026
by three explicit factorial SETS, specified level by level, because the
levels carry engineering intent a space-filling sample cannot: Set 1 is
short and stiff, Set 2 is short and deep, Set 3 is long and moderate. The
sets are kept separate -- and carried in a `set` column -- so a surrogate
can be fitted per set or pooled, and so a result can be read back against
the intent that produced it.

    Set 1  short thick comps    EI 1,2,3,4,6     L1 1, 2.5, 5 D    V 0.5, 0.75 D
    Set 2  short large-OD comps EI 5,10,20       L1 2, 4 D         V 1.5, 3 D
    Set 3  long simplified      EI 1,2,4,8       L1 10,20,30,40 D  V 0.5,1,2,2.5 D

    every set:  L2 = V and L2 = 2 V        (the taper scales with the depth)

WHAT THE USER'S NAMES MEAN HERE, written down because two of them are not
the repo's and a silent reinterpretation is the expensive kind of mistake:

    "EI ratio"  -> `EI_ratio`. The body carries the PIPELINE section, so I
                   is the pipe's and the ratio is carried entirely by E:
                   E_body = EI_ratio x 210 GPa. These are stand-in moduli,
                   not steels.
    "L1"        -> `L1`, the shroud's bottom FLAT, and with it the body:
                   `L_body = L1 + 2 L2`, so the stiffened span covers the
                   whole component footprint rather than part of it.
                   THIS IS THE ONE INFERENCE IN THE FILE -- the alternative
                   reading is L_body = L1, with the tapers unstiffened.
    "Depth"     -> `V`, pipe CENTRELINE down to the shroud bottom flat,
                   which is how GD-SH and the fixture define it. So
                   `lift = V - OD/2`, and V = 0.5 D lifts NOTHING.
    "L2"        -> `L2`, the taper each side. Swept as a multiple of V.

V = 0.5 D IS A ZERO-LIFT ROW and there are 62 of them. They are emitted
with `has_shroud = 0` -- a body alone, no GD-SH -- for the reason
`simple.spec` gives in its own comment: a shroud at V = OD/2 is "a
component doing nothing while still owning contact", and since item 29 /
L135 owning contact is no longer cosmetic, it decides whether the roller
load enters through the structure's nodes or the pipe's. A flush shroud
would route the load through a structure that lifts nothing. They remain
distinct rows because L1 and L2 still set `L_body`.

THE MESH AND THE SWEEP STEP ARE NOT CONSTANT ACROSS THE SETS, and this is
the one place the given design forces a change to the campaign's ruled
settings. Measured on this build, at the 2 x OD default, the pipeline
mesh puts TWO elements over Set 1's shortest body (L1 = 1 D, L2 = 0.5 D,
0.438 m at 8 in) -- a neutral GD-TP's own mesh advice is
`min_elements = 1, target_elem_len = None`, so the body gets the global
density and nothing refines it. Two elements cannot carry the curvature
this study exists to measure. So:

    target_len = min(2, (L1 + 2 L2) / 8) x OD     >= 8 elements per body
    step       = min(2, (L1 + 2 L2) / 4) x OD     >= 4 stations per body

Both reduce to the ruled 2 x OD for every Set 3 row and most of Set 2, and
bite only where the component is short. Note the multiplier is in D and
(L1 + 2 L2) is in D, so NEITHER RULE DEPENDS ON THE PIPE SIZE.

COST IS EXTRAPOLATED AND SAID SO. Two points were measured on this build:
37.7 s a case at a 2 x OD step and 52.7 s at 1 x OD, which calibrate
`t = 22.7 + 15.0 x (2/step_mult)`. The mesh term is NOT measured -- it is
assumed to scale the per-position cost linearly with element count, which
for a banded solve is the optimistic end. Treat the Set 1 and Set 2 totals
as a floor.
"""

from __future__ import annotations

import csv
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent

# -- the three component sets, verbatim -------------------------------------
# (EI_ratio levels, L1 levels in D, V levels in D). L2 is V and 2 V in all
# three, so it is not repeated per set.
SETS = {
    'S1': dict(name='short thick', EI=(1.0, 2.0, 3.0, 4.0, 6.0),
               L1=(1.0, 2.5, 5.0), V=(0.5, 0.75)),
    'S2': dict(name='short large-OD', EI=(5.0, 10.0, 20.0),
               L1=(2.0, 4.0), V=(1.5, 3.0)),
    'S3': dict(name='long simplified', EI=(1.0, 2.0, 4.0, 8.0),
               L1=(10.0, 20.0, 30.0, 40.0), V=(0.5, 1.0, 2.0, 2.5)),
}
L2_OVER_V = (1.0, 2.0)

# -- the lay block, a full factorial ----------------------------------------
# NPS -> OD in metres. 8 in is 219.1 mm; the other two are the sizes the
# plain campaign and every validated case already run on.
SECTIONS = ((8, 0.2191), (16, 0.4064), (24, 0.6096))
D_OVER_T = (15.0, 20.0, 25.0)
R_VALUES = (85.0, 115.0, 140.0)
TENSION_VALUES = (100.0, 200.0)

SPACING = 9.0            # m, held: the EA-SB study's roller spacing
E_STEEL_GPA = 210.0
MIN_ELEMS_PER_BODY = 8
MIN_STATIONS_PER_BODY = 4

# cost calibration, measured on this build
T_FIXED, T_PER_POS = 22.7, 15.0


def mesh_mult(total_OD: float) -> float:
    """Element length in D. See the module docstring."""
    return min(2.0, total_OD / MIN_ELEMS_PER_BODY)


def step_mult(total_OD: float) -> float:
    """Sweep advance in D."""
    return min(2.0, total_OD / MIN_STATIONS_PER_BODY)


def seconds(total_OD: float) -> float:
    """Estimated seconds a case. Extrapolated; see the module docstring."""
    return T_FIXED + T_PER_POS * (2.0 / step_mult(total_OD)) \
        * (2.0 / mesh_mult(total_OD))


def components() -> list:
    """The 212 component configurations, in set order."""
    out = []
    for tag, s in SETS.items():
        for ei, l1, v, k in itertools.product(s['EI'], s['L1'], s['V'],
                                              L2_OVER_V):
            l2 = k * v
            total = l1 + 2.0 * l2
            out.append(dict(
                set=tag, set_name=s['name'], EI_ratio=ei,
                E_body_GPa=round(ei * E_STEEL_GPA, 1),
                L1_OD=l1, L2_over_V=k, L2_OD=round(l2, 4), V_OD=v,
                lift_OD=round(v - 0.5, 4), L_body_OD=round(total, 4),
                total_OD=round(total, 4), has_shroud=int(v > 0.5),
                mesh_OD=round(mesh_mult(total), 4),
                step_OD=round(step_mult(total), 4),
                n_elem_body=int(round(total / mesh_mult(total))),
                sec_est=round(seconds(total), 1)))
    return out


def lay() -> list:
    """The 54 lay configurations, a full factorial."""
    out = []
    for (nps, OD), dt, R, T in itertools.product(SECTIONS, D_OVER_T,
                                                 R_VALUES, TENSION_VALUES):
        out.append(dict(NPS=nps, OD=OD, D_over_t=dt,
                        t_wall=round(OD / dt, 6), R=R, tension_mt=T,
                        spacing=SPACING))
    return out


def cases() -> list:
    """The cross. `case_id` is numbered over the WHOLE design (L134)."""
    out = []
    for c in components():
        for g in lay():
            r = dict(c)
            r.update(g)
            # the two rules are in D; resolve them to metres per row
            r['target_len_m'] = round(r['mesh_OD'] * g['OD'], 6)
            r['step_m'] = round(r['step_OD'] * g['OD'], 6)
            r['L_body'] = round(r['L_body_OD'] * g['OD'], 6)
            r['L1'] = round(r['L1_OD'] * g['OD'], 6)
            r['L2'] = round(r['L2_OD'] * g['OD'], 6)
            r['V'] = round(r['V_OD'] * g['OD'], 6) if r['has_shroud'] else ''
            out.append(r)
    for i, r in enumerate(out):
        r['case_id'] = f'{r["set"]}{i:05d}'
    return out


COMP_COLS = ('set', 'set_name', 'EI_ratio', 'E_body_GPa', 'L1_OD', 'L2_over_V',
             'L2_OD', 'V_OD', 'lift_OD', 'L_body_OD', 'has_shroud', 'mesh_OD',
             'step_OD', 'n_elem_body', 'sec_est')
CASE_COLS = ('case_id', 'set', 'NPS', 'OD', 'D_over_t', 't_wall', 'R',
             'tension_mt', 'spacing', 'EI_ratio', 'E_body_GPa', 'L_body_OD',
             'L_body', 'V_OD', 'V', 'lift_OD', 'L1_OD', 'L1', 'L2_OD', 'L2',
             'has_shroud', 'target_len_m', 'step_m')


def main() -> int:
    comps, lays, cs = components(), lay(), cases()
    n_lay = len(lays)

    with open(HERE / 'COMPONENTS_ilssimple.csv', 'w', newline='') as fh:
        fh.write(f'# PROPOSED ILS-SIMPLE component configurations -- '
                 f'{len(comps)} rows, FOR REVIEW, nothing run.\n')
        fh.write(f'# Each is crossed with {n_lay} lay configurations '
                 f'({len(SECTIONS)} OD x {len(D_OVER_T)} D/t x '
                 f'{len(R_VALUES)} R x {len(TENSION_VALUES)} tension) '
                 f'= {len(cs)} cases.\n')
        fh.write('# L_body = L1 + 2 L2. V is pipe centreline to shroud '
                 'bottom flat, so lift = V - 0.5 D and V = 0.5 D lifts '
                 'nothing (has_shroud = 0).\n')
        w = csv.DictWriter(fh, fieldnames=COMP_COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(comps)

    with open(HERE / 'CASES_ilssimple_proposed.csv', 'w', newline='') as fh:
        fh.write(f'# PROPOSED ILS-SIMPLE training design -- {len(cs)} cases, '
                 f'FOR REVIEW, nothing run.\n')
        fh.write(f'# {len(comps)} components x {n_lay} lay configurations. '
                 f'case_id numbered over the whole design (L134).\n')
        w = csv.DictWriter(fh, fieldnames=CASE_COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(cs)

    print(f'{len(comps)} components x {n_lay} lay configurations '
          f'= {len(cs)} cases')
    print(f'{"set":4s}{"name":17s}{"comps":>7s}{"cases":>8s}'
          f'{"mesh/D":>9s}{"step/D":>9s}{"n_el body":>11s}{"core-h":>9s}')
    tot_h = 0.0
    for tag, s in SETS.items():
        rows = [c for c in comps if c['set'] == tag]
        h = sum(c['sec_est'] for c in rows) * n_lay / 3600.0
        tot_h += h
        ms = sorted({c['mesh_OD'] for c in rows})
        ss = sorted({c['step_OD'] for c in rows})
        ns = sorted({c['n_elem_body'] for c in rows})
        print(f'{tag:4s}{s["name"]:17s}{len(rows):7d}{len(rows) * n_lay:8d}'
              f'{f"{ms[0]:g}-{ms[-1]:g}":>9s}{f"{ss[0]:g}-{ss[-1]:g}":>9s}'
              f'{f"{ns[0]}-{ns[-1]}":>11s}{h:9.1f}')
    print(f'{"":21s}{len(comps):7d}{len(cs):8d}{"":29s}{tot_h:9.1f}')
    print(f'  {tot_h / 3:.0f} h wall on three workers '
          f'({tot_h / 3 / 24:.1f} days). Cost is EXTRAPOLATED in the mesh '
          f'term -- see the module docstring.')
    print(f'  {sum(1 for c in comps if not c["has_shroud"])} of {len(comps)} '
          f'components are zero-lift (V = 0.5 D) and carry no shroud')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
