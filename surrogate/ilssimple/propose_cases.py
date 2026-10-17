#!/usr/bin/env python3
"""propose_cases.py -- the ILS-SIMPLE training design, enumerated.

    python3 surrogate/ilssimple/propose_cases.py

Writes the case list the dataset will run, so the DESIGN can be reviewed
before any of it is solved. It solves nothing and imports no solver.

THE DESIGN IS GIVEN, NOT SAMPLED. An earlier version of this file drew a
Latin hypercube over four continuous axes; it was replaced on 15 Oct 2026
by three explicit factorial SETS, specified level by level, because the
levels carry engineering intent a space-filling sample cannot: Set 1 is
short and stiff, Set 2 is short and deep, Set 3 is long and moderate. The
sets are kept separate -- and carried in a `set` column -- so a surrogate
can be fitted per set or pooled, and so a result can be read back against
the intent that produced it.

    Set 1  short thick comps    EI 1,2,3,4,6     L_body 1, 2.5, 5 D   V 0.5, 0.75 D
    Set 2  short large-OD comps EI 5,10,20       L_body 2, 4 D        V 1.5, 3 D
    Set 3  long simplified      EI 1,2,4,8       L_body 10,20,30,40 D V 0.5,1,2,2.5 D

    every set:  L2 = V and L2 = 2 V          (the taper scales with the depth)
                L1 = L_body, L_body + 4 D, L_body + 8 D

L1 AND L_BODY ARE INDEPENDENT, and that correction is the reason this file
was rewritten a second time. `L_body` is the COMPONENT -- the stiffened
span, the thing with a modulus. `L1` is the SHROUD's bottom flat -- the
thing a roller bears on. An earlier reading tied them together (first as
L_body = L1 + 2 L2, then as L_body = L1); both are withdrawn. They are
swept as a body length and an EXCESS over it, so the three L1 levels mean
"the flat ends with the body", "the flat runs 2 D past each body end" and
"4 D past each body end" -- the shroud is centred on the body, because
`simple.spec` gives both halves one `centre_x` by construction.

That excess is the point of the axis: the pipeline just outboard of the
body is then LIFTED but not stiffened, which is a different thing from
pipeline that is neither.

THE RULINGS, 15 Oct 2026, each implemented here rather than noted:

  1. V = 0.5 D lifts nothing, so those rows carry NO SHROUD at all.
  2. The mesh is reduced ON THE COMPONENT, floor one element over the body.
     Local, not global.
  3. A control block at R = 250 m.

V = 0.5 D COLLAPSES 155 OF THE 636 SPECIFIED ROWS. With no shroud there is
no flat and no taper, so L1 and L2 both describe nothing and the component
is just (EI_ratio, L_body): the three L1 levels and the two L2 levels are
one component specified six times. Set 1 keeps 105 of 180, Set 3 keeps 304
of 384, Set 2 keeps all 72 because it has no zero-lift level. 481 distinct
remain. They are DROPPED rather than run, and `n_specified` in both file
headers records that they were asked for.

WHAT THE GIVEN NAMES MEAN HERE, written down because two of them are not
the repo's and a silent reinterpretation is the expensive kind of mistake:

    "EI ratio"  -> `EI_ratio`. The body carries the PIPELINE section, so I
                   is the pipe's and the ratio is carried entirely by E:
                   E_body = EI_ratio x 210 GPa. These are stand-in moduli,
                   not steels.
    "L_body"    -> `L_body`, the component: the stiffened span.
    "L1"        -> `L1`, the shroud's bottom flat, >= L_body and centred on
                   it.
    "Depth"     -> `V`, pipe CENTRELINE down to the shroud bottom flat,
                   which is how GD-SH and the fixture define it. So
                   `lift = V - OD/2`, and V = 0.5 D lifts NOTHING.
    "L2"        -> `L2`, the taper each side. Swept as a multiple of V.

THE MESH RULE (ruling 2), and the ruling's own floor turned out to be met
already. MEASURED on this build, with the `MeshWindow` of item 30 now in
place: at the ruled 2 x OD density the body gets TWO elements -- not one --
at every length from 1 D to 10 D, because the body span is bounded by
mandatory stations and grading splits it once. So

    target_len_comp = min(2 x OD, L_body)         <- A NO-OP. Withdrawn.

changes nothing below 10 D: it satisfies "at least one element" and reduces
nothing, which is half the instruction unimplemented. Two elements is
enough for a peak MAGNITUDE and not for a located one -- a located peak
over two elements has two places it can be -- and the targets of item 31
are located. So the rule is the resolution target, applied LOCALLY:

    target_len_comp = min(2 x OD, L_body / 2)     >= 2 elements per body
    target_len      = 2 x OD                       everywhere else

RULED 16 Oct 2026, replacing an L_body / 8 target. That one gave eight
elements at every length -- and 0.125 x OD, 27.4 mm, on a 1 D body. The
S1 run measured what that costs: the equilibrium residual DEGRADED 176x as
the mesh refined (median 1.59e-05 at 0.625 x OD, 1.06e-04 at 0.313,
2.80e-03 at 0.125) and 74 of 96 refusals landed on the 1 D bodies against
ZERO on the 5 D ones. Transverse stiffness goes as EI/L^3, so a 16x shorter
element is some 4000x stiffer in bending than its neighbours; item 23
records the same failure at 0.45 x OD. Tracker item 33.

Two elements is the floor because a peak must have somewhere to be, and the
cap at 2 x OD keeps the window from ever COARSENING the ruled density. A
one-diameter beam body cannot carry a resolved internal strain
distribution, so the location it reports is good to about a quarter
diameter and the dataset should not imply better.

The same resolution target applied GLOBALLY is what cost 150 of the first
design's 243 core-hours: it took the 8 in model from 238 elements to 1876.
Locally it costs 7%. That is the whole content of item 30.

THE SWEEP STEP is capped at a quarter of the CONTACT FOOTPRINT -- the flat
plus both tapers where there is a shroud, the bare body where there is not.
A 2 D feature advancing 2 D a step is stepped over, and no mesh refinement
recovers a peak the sweep never visited. With the mesh local, this is the
whole cost driver: positions go as 1/step. Decoupling L1 made most of the
design CHEAPER, because a flat 4 or 8 D longer than the body is a longer
footprint to step across.

COST IS CALIBRATED ON TWO MEASURED POINTS, 37.7 s a case at a 2 x OD step
and 52.7 s at 1 x OD, giving `t = 22.7 + 15.0 x (2/step_mult)`.
"""

from __future__ import annotations

import csv
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent

# -- the three component sets, verbatim -------------------------------------
SETS = {
    # S1's EI ladder lost BOTH 3.0 and 1.0 on 16 Oct 2026 (items 41, 42).
    #
    # 3.0 went on interpolation: measured on S1's own 3533 good rows it
    # reconstructs from 2 and 4 within 1.7% at the median and 14.6% at the
    # 90th percentile, so it buys resolution the surrogate can recover.
    #
    # 1.0 went because it was never the baseline it looked like. At EI = 1
    # the body carries the pipe's diameter, wall and modulus -- but it is
    # ELASTIC BY CONSTRUCTION, and all 106 such rows in S1 ran past yield
    # (peak 0.207 to 1.694% against a yield strain of 0.171%). So it was a
    # patch that cannot yield inside pipe that has, which is why its LENGTH
    # still moved the answer 33.7% at the median. It is replaced by the
    # genuine baseline the design never had: `baselines()` below.
    'S1': dict(name='short thick', EI=(2.0, 4.0, 6.0),
               L_body=(1.0, 2.5, 5.0), V=(0.5, 0.75), L2=(1.0,),
               baseline=True),
    # S2's deep level was V = 3.0 D and is CAPPED AT 2.0 D, ruled 16 Oct
    # 2026 by the user: "I think 3D cases are too much. Cap it at 2D."
    #
    # V is pipe CENTRELINE to shroud bottom flat, so the lift is V - 0.5 D
    # and V = 3.0 D meant 2.5 D of clearance: 0.55 m under an 8 in pipe,
    # 1.02 m under 16 in and 1.52 m under 24 in. A metre and a half of air
    # under a 24 in line is a structure outside what this study is for. The
    # cap puts the deepest case at 1.5 D of lift, which is 0.91 m at 24 in.
    #
    # IT DOES NOT REDUCE THE CASE COUNT -- still two levels -- but it
    # shortens every taper (L2 = k x V) and so every footprint, which is
    # what the sweep step and the cost are sized against.
    'S2': dict(name='short large-OD', EI=(5.0, 10.0, 20.0),
               L_body=(2.0, 4.0), V=(1.5, 2.0), L2=(1.0, 2.0)),
    # S3's EI ladder lost 1.0 on 16 Oct 2026, for the reason it lost it in
    # S1 (item 42, L139): the body at EI = 1 carries the pipe's section and
    # the pipe's modulus but is ELASTIC BY CONSTRUCTION, so it was never the
    # neutral reference it read as. S3 gets the shroud-only baseline in its
    # place, like S1.
    #
    # S3's V = 2.5 D level is DROPPED by the same cap, ruled 16 Oct 2026:
    # 2.5 D is 2 D of lift, 0.44 m under an 8 in pipe and 1.22 m under
    # 24 in. Unlike the S2 cap, which only moved a level, this one REMOVES
    # one -- four lift levels become three -- so it takes a quarter of the
    # set's components with it.
    # S3 KEEPS ONE TAPER, L2 = V, ruled 17 Oct 2026 -- and unlike S1's drop
    # this one rests on measurements from BOTH completed sets rather than
    # from S1 alone.
    #
    # Measured on each target separately (which S1's original analysis did
    # not do -- it ranked axes on the overall peak, and the overall peak is
    # the PIPELINE peak on 92% of rows):
    #
    #   S1 old data   taper moves the component peak 0.5%, the pipeline 2.8%
    #   S2 run        0.38% component, 5.59% pipeline
    #
    # Weak on both, in both sets. And S3 is where the case is strongest:
    # the taper is a SMALLER share of what the roller touches there than
    # anywhere else -- a median of 0.12 of the footprint against 0.19 in S1
    # and 0.43 in S2 -- so the axis that was already weak where it was
    # largest is weakest here.
    #
    # L2 = V is kept rather than 2V because it is the level S1 and S2
    # already share, so the three sets agree on the one taper they carry.
    'S3': dict(name='long simplified', EI=(2.0, 4.0, 8.0),
               L_body=(10.0, 20.0, 30.0, 40.0), V=(0.5, 1.0, 2.0),
               L2=(1.0,), baseline=True),
}
# THE TAPER AXIS IS NOW PER-SET, and only S1 has been thinned.
#
# Ruled 16 Oct 2026 (item 41) on S1's evidence and S1's alone. Measured
# over S1's 3533 good rows with every other axis held, L2 = V against
# L2 = 2V moved the peak strain 1.8% at the median and 0.53% on the
# component peak itself, against 51% for the stinger radius and 41% for the
# section -- the weakest axis in the set by an order of magnitude. It is not
# uniformly negligible: in 40 of 2116 comparisons it moved the answer more
# than 20%, all on the PIPELINE peak, none at a window edge, concentrated on
# short bodies and large pipe. So dropping it costs real information in
# about 2% of configurations and buys back 43% of the set.
#
# S2 AND S3 KEEP BOTH LEVELS. The measurement is S1's, and S1 is the set of
# short thick bodies at V = 0.5-0.75 D. S2 lifts to 1.5-3 D and S3 runs
# bodies to 40 D, so the taper is a different fraction of a different
# footprint in both, and nothing here licenses carrying an S1 result into
# them. They are thinned when they are reviewed, on their own evidence.
#
# `L2_OVER_V` is kept as the default for any caller that does not state a
# set, and `SETS[tag]['L2']` overrides it.
L2_OVER_V = (1.0, 2.0)
L1_EXCESS = (0.0, 4.0, 8.0)   # D; L1 = L_body + excess, shroud centred
V_FLUSH = 0.5                 # D; the depth at which the shroud lifts nothing

# -- the lay block, a full factorial ----------------------------------------
SECTIONS = ((8, 0.2191), (16, 0.4064), (24, 0.6096))
# TWO WALLS, THE EXTREMES, ruled 15 Oct 2026. The design asked for three
# (15, 20, 25) and the middle one is dropped on cost: measured, the campaign
# runs 448 core-hours at three walls against 298 at two, which on the four
# cores available is 112 h of wall clock against 75 -- 56 two-hour batches
# against 37.
#
# IT IS THE CHEAPEST AXIS TO THIN AND THE ONLY ONE WHERE THINNING IS SAFE.
# Cost is uniform across walls (33.3% each) and sections (33.3% each),
# because the sweep step dominates and does not scale with diameter, so
# there is no concentrated saving anywhere else -- 83.6% of the bill sits in
# ordinary 2 x OD-step rows. Dropping a LEVEL of D/t leaves a surrogate
# interpolating between 15 and 25, one monotone dimension of nine; dropping
# a set or a radius would leave it extrapolating into a regime it never saw.
D_OVER_T = (15.0, 25.0)
R_VALUES = (85.0, 115.0, 140.0)
TENSION_VALUES = (100.0, 200.0)

# -- the control block (ruling 3) -------------------------------------------
# At EI_ratio = 1 with no lift the body differs from plain pipe in exactly
# one way: it cannot yield. So WHERE NOTHING YIELDS the component body and
# the pipeline must read the SAME peak strain, which is the check that the
# modulus override and the elastic law are both wired up. The peak
# LOCATIONS are not controlled by it -- the curvature field is uniform over
# the roller, so the located peak lands wherever the mesh puts it, and a
# control on that would be a control on the mesh.
CONTROL_R = 250.0
CONTROL_DT = 25.0             # the thinner of the two walls now run
CONTROL_TENSION = 100.0

SPACING = 9.0                 # m, held: the EA-SB study's roller spacing
E_STEEL_GPA = 210.0
# RULED 16 Oct 2026: minimum TWO elements on the body, maximum element
# 2 x OD. The earlier L_body/8 target is withdrawn -- it put 0.125 x OD
# (27.4 mm) on a 1 D body, which is a sliver: S1 measured the equilibrium
# residual DEGRADING 176x as the mesh refined (1.59e-05 at 0.625 x OD to
# 2.80e-03 at 0.125) and 74 of its 96 refusals landed on the 1 D bodies
# against zero on the 5 D ones. Tracker item 33.
# A PHYSICAL CAP ON THE COMPONENT, ruled 16 Oct 2026: "L_body to have a cap
# at 12m". It is in METRES and every other length in this design is in
# diameters, which is the point -- a 40 D body is 8.8 m of steel on an 8 in
# line and 24.4 m on a 24 in one, and only one of those is a component
# somebody would build. So the cap bites per SECTION and the L_body levels
# become section-dependent: the design is still specified in D and then
# filtered in metres.
# 12.2, NOT 12.0, ruled 16 Oct 2026. The user set the cap at 12 m; two
# cases miss that by 19 CENTIMETRES -- 30 D at 16 in and 20 D at 24 in are
# both 12.192 m -- and losing them left NPS 24 with a single body length,
# so nothing in the set varied length on the largest pipe and a surrogate
# would have had to carry that behaviour over from the 8 in cases. 0.2% on
# the cap decides whether the dataset can see length on large pipe at all.
L_BODY_MAX_M = 12.2
STEP_OD = 1.0                 # D; the ruled sweep advance (item 40)
MIN_ELEMS_PER_BODY = 2
MIN_STATIONS_PER_FOOTPRINT = 4

# Cost. T_FIXED and T_PER_POS are calibrated on two measured points: 37.7 s
# a case at a 2 x OD step and 52.7 s at 1 x OD. MESH_FACTOR is measured
# separately -- elements with the window over elements without, per set, at
# all three sections -- and multiplies the PER-POSITION term only, the fixed
# term being build and mesh rather than solve.
T_FIXED, T_PER_POS = 22.7, 15.0
# UPPER BOUND, not a current measurement: these were measured under the
# withdrawn L_body/8 window (16 Oct 2026, tracker item 33). The ruled
# min(2 x OD, L_body/2) window adds FEWER elements at every length -- two
# where the old rule put eight -- so the real factor is at or below these
# and the core-hour estimate they feed is conservative.
MESH_FACTOR = {'S1': 1.067, 'S2': 1.069, 'S3': 1.017}


def _round_half_up(x: float) -> int:
    """Python rounds halves to even; an element count must not."""
    return int(x + 0.5)


def mesh_comp_mult(L_body_OD: float) -> float:
    """Element length ON THE COMPONENT, in D.

    `min(2 x OD, L_body / 2)`: never coarser than the ruled density, never
    finer than two elements across the body. The floor is what matters --
    a 1 D body now gets 0.5 x OD rather than 0.125 x OD, which keeps the
    element inside the slenderness a beam formulation assumes.
    """
    return min(2.0, L_body_OD / MIN_ELEMS_PER_BODY)


def step_mult(footprint_OD: float) -> float:
    """Sweep advance, in D. A FLAT `STEP_OD` -- the argument is ignored.

    RULED 16 Oct 2026 (item 40): "Step size = 1 x OD of Pipeline." The old
    rule was `min(2, footprint/4)`, which sized the advance off what the
    ROLLER touches and so ranged from 0.25 x OD to 2 x OD across the design.
    Sizing the schedule off the stinger rather than off the pipe made two
    cases with the same component and different radii sample differently,
    and the shortest components paid four positions per diameter for it.

    THE ARGUMENT IS KEPT so every caller and every stored column keeps
    working while the rule is flat, and so the cost model can still be
    expressed per footprint. Deleting the parameter would touch a dozen
    call sites to express the same constant.

    ON ACCURACY: `sweep.critical_shifts` measures a step of ONE WHOLE
    ELEMENT missing the envelope by 16%, and HALF an element landing within
    3% of the quarter-element answer. At the ruled mesh an element away from
    the component is 2 x OD, so 1 x OD is half an element -- the within-3%
    point. The edge crossings are solved exactly whatever the step, and that
    is where the peak sharpens, so the step only sets the sampling between
    them.
    """
    return STEP_OD


def seconds(footprint_OD: float, tag: str) -> float:
    """Estimated seconds a case. Calibrated on measured points."""
    return T_FIXED + (T_PER_POS * (2.0 / step_mult(footprint_OD))
                      * MESH_FACTOR[tag])


def _component(tag, name, ei, lb, v, k, excess):
    """One component record. `L1` and `L_body` are independent."""
    shroud = v > V_FLUSH
    l1 = lb + excess
    l2 = k * v
    # WHAT THE ROLLER SEES, which is what the sweep step is sized against:
    # flat plus both tapers with a shroud, the bare body without one.
    footprint = l1 + 2.0 * l2 if shroud else lb
    mc = mesh_comp_mult(lb)
    return dict(
        set=tag, set_name=name, EI_ratio=ei,
        E_body_GPa=round(ei * E_STEEL_GPA, 1),
        L_body_OD=lb,
        L1_OD=round(l1, 4) if shroud else '',
        L1_excess_OD=excess if shroud else '',
        L2_over_V=k if shroud else '', L2_OD=round(l2, 4) if shroud else '',
        V_OD=v if shroud else '', lift_OD=round(v - 0.5, 4) if shroud else 0.0,
        has_shroud=int(shroud), footprint_OD=round(footprint, 4),
        # how far the lifted flat runs past each body end: 0 where the flat
        # ends with the body, and the whole point of the L1 axis where not
        overhang_OD=round(0.5 * excess, 4) if shroud else '',
        mesh_comp_OD=round(mc, 4), step_OD=round(step_mult(footprint), 4),
        n_elem_body=max(1, _round_half_up(lb / mc)),
        sec_est=round(seconds(footprint, tag), 1))


def baselines():
    """SHROUD-ONLY components: the lift with no stiffening (item 42).

    RULED 16 Oct 2026 by the user, in place of EI = 1: "no component, just
    shroud". An ILS does two things at once -- it holds the pipe off the
    roller and it stiffens it -- and every other row in this design delivers
    both together, so nothing in it attributes an effect to one or the
    other. A shroud with no body holds the lift and removes the stiffening,
    and the pipe under it is ordinary J2 line pipe from end to end.

    ONE PER DISTINCT SHROUD GEOMETRY, not one per component. The body is
    gone, so EI and L_body name nothing; what remains is (V, L1, L2), and
    two components that differ only in their bodies share a baseline. L1 is
    still `L_body + excess`, so the L_body levels survive here as the SET of
    flat lengths the design uses rather than as an axis of their own.

    Zero-lift components contribute NOTHING here. At V = 0.5 D the shroud
    lifts nothing and is not built at all, so its baseline would be plain
    pipe -- which is a different thing, is not an ILS, and is not reached by
    removing a body from a component that never had a shroud.
    """
    out, seen = [], set()
    for tag, s in SETS.items():
        # ONE SET AT A TIME. S1 is the only set reviewed so far, and the
        # baseline count scales with how many shroud geometries a set has:
        # switching it on everywhere gives S1 seven, S2 twenty-four and S3
        # seventy-two, which is 2592 extra cases in S3 alone -- a quarter of
        # that set, spent on a baseline nobody has asked for yet. S2 and S3
        # get theirs when they are reviewed, sized then.
        if not s.get('baseline'):
            continue
        for lb, v, k, ex in itertools.product(
                s['L_body'], s['V'], s.get('L2', L2_OVER_V), L1_EXCESS):
            if v <= V_FLUSH:                 # no shroud to keep
                continue
            l1, l2 = lb + ex, k * v
            key = (tag, round(v, 6), round(l1, 6), round(l2, 6))
            if key in seen:
                continue
            seen.add(key)
            footprint = l1 + 2.0 * l2
            out.append(dict(
                set=tag, set_name=s['name'],
                EI_ratio='', E_body_GPa='',   # no body, so no modulus
                L_body_OD=0.0,                # THE marker of a baseline
                L1_OD=round(l1, 4), L1_excess_OD=ex,
                L2_over_V=k, L2_OD=round(l2, 4),
                V_OD=v, lift_OD=round(v - 0.5, 4),
                has_shroud=1, footprint_OD=round(footprint, 4),
                overhang_OD=round(0.5 * ex, 4),
                mesh_comp_OD='',              # no body span to refine
                step_OD=round(STEP_OD, 4),
                n_elem_body=0,
                sec_est=round(seconds(footprint, tag), 1)))
    return out


def components():
    """(distinct components, how many were specified).

    Deduplicated on the IDENTITY of the built component, not on the levels
    that were asked for: a zero-lift row is a body alone, so its L1 and L2
    levels name nothing and the six combinations are one case.
    """
    out, seen, n_spec = [], set(), 0
    for tag, s in SETS.items():
        for ei, lb, v, k, ex in itertools.product(
                s['EI'], s['L_body'], s['V'],
                s.get('L2', L2_OVER_V), L1_EXCESS):
            n_spec += 1
            c = _component(tag, s['name'], ei, lb, v, k, ex)
            key = (tag, c['EI_ratio'], c['L_body_OD'], c['V_OD'], c['L2_OD'],
                   c['L1_OD'], c['has_shroud'])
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
    m = lambda key: round(c[key] * OD, 6) if c[key] != '' else ''  # noqa: E731
    r['L_body'] = round(c['L_body_OD'] * OD, 6)
    r['L1'], r['L2'], r['V'] = m('L1_OD'), m('L2_OD'), m('V_OD')
    r['target_len_m'] = round(2.0 * OD, 6)
    # BLANK ON A BASELINE, which carries no body to refine. The window is
    # what refines the component span, and with no component there is no
    # window -- the whole model meshes at the ruled 2 x OD density.
    r['target_len_comp_m'] = m('mesh_comp_OD')
    r['step_m'] = round(c['step_OD'] * OD, 6)
    return r


def cases():
    """The cross, BASELINES FIRST. `case_id` is numbered over the WHOLE
    design and only then filtered -- never the other way (L134).

    BLOCK A IS GONE, ruled 16 Oct 2026 (item 39): "controls are not
    required here. We already benchmark tested the program against various
    cases." It could not have worked anyway -- it compared the largest
    strain over the COMPONENT against the largest over the WINDOW, and
    since strain varies along the pipe the longer stretch wins whatever the
    component does, so the control could never pass and would have read as
    a defect in the program.

    BLOCK B REPLACES IT, and it is not a control: `baselines()` is the
    shroud with no body, carried across the same lay block as every
    training case, so it trains as well as calibrates.
    """
    comps, n_spec = components()
    base = baselines()
    out = []
    for c in base:
        for g in lay():
            r = _resolve(c, g, 'B')
            if r['L_body'] <= L_BODY_MAX_M:
                out.append(r)
    for c in comps:
        for g in lay():
            r = _resolve(c, g, 'F')
            # THE CAP IS APPLIED HERE, after resolving to metres, because
            # that is the only place a length in diameters becomes a length.
            # It removes CASES, not components: the same 30 D component is
            # legal on an 8 in line (6.6 m) and not on a 24 in one (18.3 m).
            if r['L_body'] <= L_BODY_MAX_M:
                out.append(r)
    for i, r in enumerate(out):
        r['case_id'] = f'{r["block"]}{i:05d}'
    return out, comps + base, n_spec + len(base)


COMP_COLS = ('set', 'set_name', 'EI_ratio', 'E_body_GPa', 'L_body_OD',
             'L1_OD', 'L1_excess_OD', 'overhang_OD', 'L2_over_V', 'L2_OD',
             'V_OD', 'lift_OD', 'has_shroud', 'footprint_OD', 'mesh_comp_OD',
             'n_elem_body', 'step_OD', 'sec_est')
CASE_COLS = ('case_id', 'block', 'set', 'NPS', 'OD', 'D_over_t', 't_wall',
             'R', 'tension_mt', 'spacing', 'EI_ratio', 'E_body_GPa',
             'L_body_OD', 'L_body', 'L1_OD', 'L1', 'L1_excess_OD',
             'overhang_OD', 'V_OD', 'V', 'lift_OD', 'L2_OD', 'L2',
             'has_shroud', 'footprint_OD', 'target_len_m',
             'target_len_comp_m', 'step_m')


def main() -> int:
    cs, comps, n_spec = cases()
    lays = lay()
    n_a = sum(1 for r in cs if r['block'] == 'A')
    n_b = sum(1 for r in cs if r['block'] == 'B')

    with open(HERE / 'COMPONENTS_ilssimple.csv', 'w', newline='') as fh:
        fh.write(f'# ILS-SIMPLE component configurations -- {len(comps)} '
                 f'distinct of {n_spec} specified, FOR REVIEW, nothing run.\n')
        fh.write('# L1 (shroud flat) and L_body (component) are INDEPENDENT: '
                 'L1 = L_body + 0, 4 or 8 D, centred on the body, so the '
                 'flat runs overhang_OD past each body end.\n')
        fh.write('# V is pipe centreline to shroud bottom flat, so lift = '
                 'V - 0.5 D and V = 0.5 D lifts nothing: those rows carry no '
                 'shroud, which is what collapses their L1 and L2 levels.\n')
        fh.write(f'# Each is crossed with {len(lays)} lay configurations; '
                 f'{n_a} control cases run at R = {CONTROL_R:.0f} m on top. '
                 f'Total {len(cs)} cases.\n')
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
                 f'{n_spec - len(comps)} of them duplicates once V = 0.5 D '
                 f'drops the shroud) x {len(lays)} lay configurations. '
                 f'case_id numbered over the whole design (L134).\n')
        w = csv.DictWriter(fh, fieldnames=CASE_COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(cs)

    print(f'{len(comps)} distinct components of {n_spec} specified '
          f'({n_spec - len(comps)} collapsed where V = 0.5 D)')
    print(f'x {len(lays)} lay configurations + {n_a} controls '
          f'= {len(cs)} cases\n')
    print(f'{"set":4s}{"name":17s}{"spec":>6s}{"dist":>6s}{"cases":>7s}'
          f'{"L_body D":>10s}{"L1 D":>9s}{"footprnt":>10s}{"step/D":>9s}'
          f'{"el/body":>9s}{"core-h":>9s}')
    tot = 0.0
    for tag, s in SETS.items():
        rows = [c for c in comps if c['set'] == tag]
        spec = (len(s['EI']) * len(s['L_body']) * len(s['V'])
                * len(L2_OVER_V) * len(L1_EXCESS))
        h = sum(c['sec_est'] for c in rows) * len(lays) / 3600.0
        tot += h
        def rng(key, rows=rows):
            v = sorted({c[key] for c in rows if c[key] != ''})
            return f'{v[0]:g}-{v[-1]:g}' if v else '-'
        print(f'{tag:4s}{s["name"]:17s}{spec:6d}{len(rows):6d}'
              f'{len(rows) * len(lays):7d}{rng("L_body_OD"):>10s}'
              f'{rng("L1_OD"):>9s}{rng("footprint_OD"):>10s}'
              f'{rng("step_OD"):>9s}{rng("n_elem_body"):>9s}{h:9.1f}')
    h_a = sum(c['sec_est'] for c in comps
              if c['EI_ratio'] == 1.0 and not c['has_shroud']) \
        * len(SECTIONS) / 3600.0
    tot += h_a
    print(f'{"A":4s}{"controls R=250":17s}{"":6s}{n_a // len(SECTIONS):6d}'
          f'{n_a:7d}{"":47s}{h_a:9.2f}')
    print(f'{"":21s}{"":6s}{len(comps):6d}{len(cs):7d}{"":47s}{tot:9.1f}')
    print(f'  {tot / 3:.0f} h wall on three workers ({tot / 3 / 24:.1f} '
          f'days), {tot / 6:.0f} h on six ({tot / 6 / 24:.1f} days)')
    print(f'  {sum(1 for c in comps if not c["has_shroud"])} of '
          f'{len(comps)} components are zero-lift and carry no shroud')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
