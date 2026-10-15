#!/usr/bin/env python3
"""propose_cases.py -- the ILS-SIMPLE training design, enumerated.

    python3 surrogate/ilssimple/propose_cases.py

Writes the case list the dataset will run, so the DESIGN can be reviewed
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

FOUR RULINGS, 15 Oct 2026, and each one is implemented here rather than
noted:

  1. `L_body = L1`. The stiffened body is the shroud's bottom FLAT and
     nothing more -- the tapers are plain pipe. The proposal's reading was
     `L_body = L1 + 2 L2`; it is withdrawn.
  2. `V = 0.5 D` lifts nothing, so those rows carry NO SHROUD at all.
  3. The mesh is reduced ON THE COMPONENT, with a floor of one element over
     the component length. Local, not global.
  4. A control block at R = 250 m.

RULINGS 1 AND 2 TOGETHER COLLAPSE 31 ROWS, which is worth stating because
neither one does it alone. A zero-lift component has no shroud, so `L2`
describes nothing; under the old reading it still set `L_body`, so the two
`L2` levels stayed distinct. Under `L_body = L1` they are the SAME
COMPONENT, specified twice. 212 specified -> 181 distinct: Set 1 loses 15
of 60, Set 3 loses 16 of 128, Set 2 loses none because it has no zero-lift
level. They are dropped rather than run, and `n_specified` in the header
records that they were asked for.

WHAT THE GIVEN NAMES MEAN HERE, written down because two of them are not
the repo's and a silent reinterpretation is the expensive kind of mistake:

    "EI ratio"  -> `EI_ratio`. The body carries the PIPELINE section, so I
                   is the pipe's and the ratio is carried entirely by E:
                   E_body = EI_ratio x 210 GPa. These are stand-in moduli,
                   not steels.
    "L1"        -> `L1`, the shroud's bottom FLAT, and `L_body = L1`
                   (ruling 1).
    "Depth"     -> `V`, pipe CENTRELINE down to the shroud bottom flat,
                   which is how GD-SH and the fixture define it. So
                   `lift = V - OD/2`, and V = 0.5 D lifts NOTHING.
    "L2"        -> `L2`, the taper each side. Swept as a multiple of V.

THE MESH RULE (ruling 3). Measured on this build: at the ruled 2 x OD
density the pipeline mesh puts TWO elements over the shortest Set 1 body --
and under ruling 1 that body is now 1 D, 0.219 m at 8 in, SHORTER than one
ruled element. A neutral GD-TP's own mesh advice is `min_elements = 1,
target_elem_len = None`, so the body takes the global density and nothing
refines it. So the component span gets its own element length:

    target_len_comp = min(2 x OD, L_body)        >= 1 element per body
    target_len      = 2 x OD                      everywhere else

Local, so the rest of the model is untouched -- which is the whole saving.
The proposal's global `min(2, total/8) x OD` took the 8 in model from 238
elements to 1876 and cost 150 of its 243 core-hours; this costs a handful
of elements per case.

    *** THIS NEEDS A BUILD CHANGE BEFORE IT RUNS. `build_model` takes one
    `target_len` for the whole model, and per-segment element lengths reach
    the mesher only from a component's own `mesh_advice` -- which lives in
    `component_spec.py` and is MIRRORED, so G7 forbids editing it. The way
    in is an `extra_segments` argument on `build_model` (`assemble.py` is
    ours), merged into the pipeline line's segment list, where
    `_claiming_segment` already resolves overlaps by smallest
    `target_elem_len`. Until that exists, `target_len_comp_m` in this case
    list is a column no runner reads. ***

THE SWEEP STEP is capped at a quarter of the CONTACT FOOTPRINT -- the flat
plus both tapers where there is a shroud, the body alone where there is
not. A 2 D feature advancing 2 D a step is stepped over, and no mesh
refinement recovers a peak the sweep never visited. This is now the whole
cost driver: positions go as 1/step.

COST IS CALIBRATED ON TWO MEASURED POINTS, 37.7 s a case at a 2 x OD step
and 52.7 s at 1 x OD, giving `t = 22.7 + 15.0 x (2/step_mult)`. The mesh
term is gone from the estimate because the refinement is local now.
"""

from __future__ import annotations

import csv
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent

# -- the three component sets, verbatim -------------------------------------
SETS = {
    'S1': dict(name='short thick', EI=(1.0, 2.0, 3.0, 4.0, 6.0),
               L1=(1.0, 2.5, 5.0), V=(0.5, 0.75)),
    'S2': dict(name='short large-OD', EI=(5.0, 10.0, 20.0),
               L1=(2.0, 4.0), V=(1.5, 3.0)),
    'S3': dict(name='long simplified', EI=(1.0, 2.0, 4.0, 8.0),
               L1=(10.0, 20.0, 30.0, 40.0), V=(0.5, 1.0, 2.0, 2.5)),
}
L2_OVER_V = (1.0, 2.0)
V_FLUSH = 0.5                 # D; the depth at which the shroud lifts nothing

# -- the lay block, a full factorial ----------------------------------------
SECTIONS = ((8, 0.2191), (16, 0.4064), (24, 0.6096))
D_OVER_T = (15.0, 20.0, 25.0)
R_VALUES = (85.0, 115.0, 140.0)
TENSION_VALUES = (100.0, 200.0)

# -- the control block (ruling 4) -------------------------------------------
# At EI_ratio = 1 with no lift the body differs from plain pipe in exactly
# one way: it cannot yield. So WHERE NOTHING YIELDS it must read identically
# inside and outside the body, and that one figure verifies the modulus
# override, the elastic law and the Xb/Xe boundary at once. None of the
# three design radii qualifies -- all of them yield -- which is why this
# block exists at a radius the design does not otherwise use.
CONTROL_R = 250.0
CONTROL_DT = 20.0             # the middle wall; the control is about the
CONTROL_TENSION = 100.0       # body, not the section or the tension

SPACING = 9.0                 # m, held: the EA-SB study's roller spacing
E_STEEL_GPA = 210.0
MIN_ELEMS_PER_BODY = 1        # ruling 3
MIN_STATIONS_PER_FOOTPRINT = 4

T_FIXED, T_PER_POS = 22.7, 15.0       # measured on this build


def _round_half_up(x: float) -> int:
    """Python rounds halves to even; an element count must not."""
    return int(x + 0.5)


def mesh_comp_mult(L_body_OD: float) -> float:
    """Element length ON THE COMPONENT, in D. Ruling 3."""
    return min(2.0, L_body_OD / MIN_ELEMS_PER_BODY)


def step_mult(footprint_OD: float) -> float:
    """Sweep advance, in D."""
    return min(2.0, footprint_OD / MIN_STATIONS_PER_FOOTPRINT)


def seconds(footprint_OD: float) -> float:
    """Estimated seconds a case. Calibrated on two measured points."""
    return T_FIXED + T_PER_POS * (2.0 / step_mult(footprint_OD))


def _component(tag, name, ei, l1, v, k):
    """One component record. `L_body = L1` (ruling 1)."""
    shroud = v > V_FLUSH
    l2 = k * v
    # WHAT THE ROLLER SEES, which is what the sweep step is sized against:
    # flat plus both tapers with a shroud, the bare body without one.
    footprint = l1 + 2.0 * l2 if shroud else l1
    mc = mesh_comp_mult(l1)
    return dict(
        set=tag, set_name=name, EI_ratio=ei,
        E_body_GPa=round(ei * E_STEEL_GPA, 1),
        L1_OD=l1, L_body_OD=l1,
        L2_over_V=k if shroud else '', L2_OD=round(l2, 4) if shroud else '',
        V_OD=v if shroud else '', lift_OD=round(v - 0.5, 4) if shroud else 0.0,
        has_shroud=int(shroud), footprint_OD=round(footprint, 4),
        mesh_comp_OD=round(mc, 4), step_OD=round(step_mult(footprint), 4),
        n_elem_body=max(1, _round_half_up(l1 / mc)),
        sec_est=round(seconds(footprint), 1))


def components():
    """(distinct components, how many were specified).

    Deduplicated on the IDENTITY of the built component, not on the levels
    that were asked for: under rulings 1 and 2 a zero-lift row is a body
    alone, so its L2 level names nothing and the two levels are one case.
    """
    out, seen, n_spec = [], set(), 0
    for tag, s in SETS.items():
        for ei, l1, v, k in itertools.product(s['EI'], s['L1'], s['V'],
                                              L2_OVER_V):
            n_spec += 1
            c = _component(tag, s['name'], ei, l1, v, k)
            key = (tag, c['EI_ratio'], c['L_body_OD'], c['V_OD'],
                   c['L2_OD'], c['has_shroud'])
            if key in seen:
                continue
            seen.add(key)
            out.append(c)
    return out, n_spec


def lay():
    """The 54 lay configurations, a full factorial."""
    return [dict(NPS=nps, OD=OD, D_over_t=dt, t_wall=round(OD / dt, 6),
                 R=R, tension_mt=T, spacing=SPACING)
            for (nps, OD), dt, R, T in itertools.product(
                SECTIONS, D_OVER_T, R_VALUES, TENSION_VALUES)]


def _resolve(c, g, block):
    """One case: a component in D, resolved to metres on one section."""
    r = dict(c)
    r.update(g)
    r['block'] = block
    OD = g['OD']
    r['L_body'] = round(c['L_body_OD'] * OD, 6)
    r['L1'] = round(c['L1_OD'] * OD, 6)
    r['L2'] = round(c['L2_OD'] * OD, 6) if c['has_shroud'] else ''
    r['V'] = round(c['V_OD'] * OD, 6) if c['has_shroud'] else ''
    r['target_len_m'] = round(2.0 * OD, 6)
    r['target_len_comp_m'] = round(c['mesh_comp_OD'] * OD, 6)
    r['step_m'] = round(c['step_OD'] * OD, 6)
    return r


def cases():
    """The cross, controls first. `case_id` is numbered over the WHOLE
    design and only then filtered -- never the other way (L134)."""
    comps, n_spec = components()
    out = []
    for c in comps:
        if c['EI_ratio'] == 1.0 and not c['has_shroud']:
            for nps, OD in SECTIONS:
                out.append(_resolve(c, dict(
                    NPS=nps, OD=OD, D_over_t=CONTROL_DT,
                    t_wall=round(OD / CONTROL_DT, 6), R=CONTROL_R,
                    tension_mt=CONTROL_TENSION, spacing=SPACING), 'A'))
    for c in comps:
        for g in lay():
            out.append(_resolve(c, g, 'F'))
    for i, r in enumerate(out):
        r['case_id'] = f'{r["block"]}{i:05d}'
    return out, comps, n_spec


COMP_COLS = ('set', 'set_name', 'EI_ratio', 'E_body_GPa', 'L1_OD', 'L_body_OD',
             'L2_over_V', 'L2_OD', 'V_OD', 'lift_OD', 'has_shroud',
             'footprint_OD', 'mesh_comp_OD', 'n_elem_body', 'step_OD',
             'sec_est')
CASE_COLS = ('case_id', 'block', 'set', 'NPS', 'OD', 'D_over_t', 't_wall',
             'R', 'tension_mt', 'spacing', 'EI_ratio', 'E_body_GPa',
             'L_body_OD', 'L_body', 'V_OD', 'V', 'lift_OD', 'L1_OD', 'L1',
             'L2_OD', 'L2', 'has_shroud', 'footprint_OD', 'target_len_m',
             'target_len_comp_m', 'step_m')


def main() -> int:
    cs, comps, n_spec = cases()
    lays = lay()
    n_a = sum(1 for r in cs if r['block'] == 'A')

    with open(HERE / 'COMPONENTS_ilssimple.csv', 'w', newline='') as fh:
        fh.write(f'# ILS-SIMPLE component configurations -- {len(comps)} '
                 f'distinct of {n_spec} specified, FOR REVIEW, nothing run.\n')
        fh.write('# L_body = L1 (ruling 1). V is pipe centreline to shroud '
                 'bottom flat, so lift = V - 0.5 D and V = 0.5 D lifts '
                 'nothing: those rows carry no shroud (ruling 2), which is '
                 'what makes their two L2 levels one component.\n')
        fh.write(f'# Each is crossed with {len(lays)} lay configurations; '
                 f'{n_a} control cases run at R = {CONTROL_R:.0f} m on top '
                 f'(ruling 4). Total {len(cs)} cases.\n')
        w = csv.DictWriter(fh, fieldnames=COMP_COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(comps)

    with open(HERE / 'CASES_ilssimple_proposed.csv', 'w', newline='') as fh:
        fh.write(f'# ILS-SIMPLE training design -- {len(cs)} cases, '
                 f'FOR REVIEW, nothing run.\n')
        fh.write(f'# block A = {n_a} controls at R = {CONTROL_R:.0f} m, '
                 f'D/t {CONTROL_DT:.0f}, {CONTROL_TENSION:.0f} MT, where '
                 f'nothing yields; block F = {len(cs) - n_a} training.\n')
        fh.write(f'# {len(comps)} distinct components ({n_spec} specified, '
                 f'{n_spec - len(comps)} duplicated by rulings 1+2) x '
                 f'{len(lays)} lay configurations. case_id numbered over the '
                 f'whole design (L134).\n')
        w = csv.DictWriter(fh, fieldnames=CASE_COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(cs)

    print(f'{len(comps)} distinct components of {n_spec} specified '
          f'({n_spec - len(comps)} collapsed by rulings 1+2)')
    print(f'x {len(lays)} lay configurations + {n_a} controls '
          f'= {len(cs)} cases\n')
    print(f'{"set":4s}{"name":17s}{"spec":>6s}{"dist":>6s}{"cases":>7s}'
          f'{"L_body D":>11s}{"mesh/D":>9s}{"el/body":>9s}{"step/D":>10s}'
          f'{"core-h":>9s}')
    tot = 0.0
    for tag, s in SETS.items():
        rows = [c for c in comps if c['set'] == tag]
        spec = (len(s['EI']) * len(s['L1']) * len(s['V']) * len(L2_OVER_V))
        h = sum(c['sec_est'] for c in rows) * len(lays) / 3600.0
        tot += h
        f = lambda key: sorted({c[key] for c in rows})          # noqa: E731
        lb, mc, nb, st = f('L_body_OD'), f('mesh_comp_OD'), \
            f('n_elem_body'), f('step_OD')
        print(f'{tag:4s}{s["name"]:17s}{spec:6d}{len(rows):6d}'
              f'{len(rows) * len(lays):7d}{f"{lb[0]:g}-{lb[-1]:g}":>11s}'
              f'{f"{mc[0]:g}-{mc[-1]:g}":>9s}{f"{nb[0]}-{nb[-1]}":>9s}'
              f'{f"{st[0]:g}-{st[-1]:g}":>10s}{h:9.1f}')
    h_a = sum(c['sec_est'] for c in comps
              if c['EI_ratio'] == 1.0 and not c['has_shroud']) \
        * len(SECTIONS) / 3600.0
    tot += h_a
    print(f'{"A":4s}{"controls R=250":17s}{"":6s}{n_a // len(SECTIONS):6d}'
          f'{n_a:7d}{"":39s}{h_a:9.2f}')
    print(f'{"":21s}{"":6s}{len(comps):6d}{len(cs):7d}{"":39s}{tot:9.1f}')
    print(f'  {tot / 3:.0f} h wall on three workers ({tot / 3 / 24:.1f} '
          f'days). The sweep STEP is the whole cost now; the mesh '
          f'refinement is local.')
    print(f'  {sum(1 for c in comps if not c["has_shroud"])} of '
          f'{len(comps)} components are zero-lift and carry no shroud')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
