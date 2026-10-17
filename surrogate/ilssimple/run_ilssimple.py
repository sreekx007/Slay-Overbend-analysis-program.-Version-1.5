#!/usr/bin/env python3
"""run_ilssimple.py -- solve ILS-SIMPLE cases and write one row each.

    python3 surrogate/ilssimple/run_ilssimple.py --trial 20
    python3 surrogate/ilssimple/run_ilssimple.py --shard 0/3
    python3 surrogate/ilssimple/run_ilssimple.py --only-set S1 --budget 60

Reads the design from `propose_cases.py` -- never its own copy of it -- and
appends JSONL to `ilssimple_runs.jsonl`. Resumable: a case already in the
output, or in a sibling shard's output, is skipped.

NEVER RAISES ON A CASE. A failure is a ROW, carrying `status`, `error` and a
trimmed traceback, because a dataset whose failures are missing rows cannot
say where its valid domain ends. That is the plain campaign's rule
(`make_plain_dataset_v4.run_case`) and it is why its 29 refusals are kept.

ONE SOLVE PER CASE, AND IT IS NOT THIS FILE'S. The passage is posed by
`tools/study_simple._sweep`, which is also what the EA-SB comparison study
uses, so a row in this dataset and a line in that study describe the same
model. Reactions, contact state and the equilibrium residual come off the
SAME solve -- `_sweep` returns it -- rather than from a second one that
could quietly differ.

THE ROW IS CHECKED AGAINST THE PUBLISHED FEATURE LIST, at startup and on
every row. `FEATURES_ilssimple.csv` is the contract a reviewer reads; a
runner that emits a column the list does not mention, or omits one it
promises, is a dataset nobody can check. Both directions are a refusal, not
a warning.

WHAT THE TARGETS ARE (item 31): peak strain and peak moment on the component
body and on the pipeline, owner-filtered, each with its LOCATION as a signed
offset in diameters from the component centre -- positive toward the vessel.
Every one is an envelope over the whole passage. The moment peak is its own
maximum, not the moment at the strain peak.

THE MESH WINDOW (item 30) is what makes the location mean anything. At the
ruled 2 x OD density a body of any length to 10 D gets TWO elements, so a
located peak has two places it can be; `min(2 x OD, L_body / 8)` gives
eight. Measured on a solved case: the located peak moved 0.46 D between the
two meshes. The window is applied by default and `--no-window` turns it off,
for measuring that difference rather than for production.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
for _p in (REPO / 'rebuild', REPO, REPO / 'tools', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import config                                                  # noqa: E402
import propose_cases as design                                 # noqa: E402
import study_simple as ss                                      # noqa: E402
from slay.define import simple as sp                            # noqa: E402
from slay.report import passage as rp                           # noqa: E402

SCHEMA = '1.0.0'
OUT = HERE / 'ilssimple_runs.jsonl'
FEATURES = HERE / 'FEATURES_ilssimple.csv'

# The same three constants the plain campaign's `features` uses, read the
# same way, so a GD-Simple row and a plain-pipe row are not computed off
# different steel.
E_STEEL = config.STEEL_E
SIGMA_Y0 = config.MATERIAL_J2_TABLE[0][0]
RHO_STEEL = config.RHO_STEEL
G = 9.81
TON = 9.80665e3

# The station the component is swept over, as the earlier studies did.
STATION = 'SR2'

# MEASURE EVERY POSITION, EXCLUDE NONE -- YET. `math.inf` is deliberate.
#
# Position 0 at shift 0 re-poses to a residual of 14.7% (8 in), 13.9%
# (16 in) and 41.1% (24 in) while every later position of the same passage
# sits between 1e-7 and 1e-4, and four rows of the 20-case trial took their
# pipeline peak from it. That looked like grounds to disqualify it. Two
# measurements then undercut the reading:
#
#   * Its equal reactions are RIGHT, not degenerate. SR3 = SR4 = SR5 =
#     102.2 kN against T.dtheta = 981 kN x (9/85) = 103.8 kN -- a pipe
#     fully conformed to the arc, each roller carrying the textbook
#     tension-turn reaction. The cleanest state in the passage, not an
#     unresolved one.
#   * The plain campaign measures AT shift 0 on 1118 of its 1518 rows
#     (`equil_at_shift` = 0.0) with a median residual of 9.24e-4. Shift 0
#     is not inherently unbalanced in this program.
#
# What differs is how the pair is formed. The plain runner takes
# `problems[gov.index]` -- the problem the solve USED. The GD-Simple path
# has no per-position problems (`sweep.run` returns `Position` objects
# without them), so `_sweep` re-poses at that shift and pairs the re-pose
# with the solve's result. `seeded` being False does not clear the re-pose:
# it says the position was not reached by staged seeding, not that a fresh
# `build_problem` reproduces it.
#
# BOTH TURNED OUT TO BE TRUE, in different cases, and the exclusion is now
# switched on because the measurement behind it is sound.
#
#   * The re-pose WAS unreliable: on F05313 it put position 0 at 1.47e-01
#     where the same result against its own problem balances to 4.25e-05.
#     `sweep.run` now carries `Position.problem`, so nothing re-poses to
#     check itself.
#   * AND position 0 IS sometimes a genuinely unrelaxed state. On the
#     control, paired correctly, its rollers carry 2064.4 kN against an
#     applied load of 410.2 kN -- five times the pipe's weight -- and one
#     step later 289.6 kN, balancing to 1.09e-03. The pipe is hard against
#     every roller before it has relaxed onto them.
#
# 1e-2 is not tuned. On the control it disqualifies exactly one position of
# 44; the worst survivor is 4.88e-03, so the cut sits a factor of two clear
# of the data on both sides, and it is also comfortably inside the plain
# campaign's own observed range (median 9.24e-4, max 2.27e-2 over 1489
# rows). `n_unbalanced` goes on every row, so a case that loses more than
# the start state says so rather than looking like the others.
EQUIL_TOL = 1.0e-2
# THE OVER-2% STOP (item 37), ruled 16 Oct 2026: "When strains are over
# 2.0%, stop the runs and record as overstrained (>2%) cases." It applies
# to the PIPE, inside the same window the P_ columns use, at any CONVERGED
# position. The row's status becomes OVERSTRAINED and its peak is then a
# LOWER BOUND on the passage, not its maximum -- the sweep stopped looking.
STRAIN_STOP = 0.02
OVERSTRAINED = 'Overstrained, >2%'


# ---------------------------------------------------------------------------
# the column contract
# ---------------------------------------------------------------------------

def feature_names() -> list:
    """The published column list, in order. Read, not duplicated."""
    with open(FEATURES) as fh:
        rows = [r for r in csv.DictReader(
            l for l in fh if not l.startswith('#'))]
    return [r['name'] for r in rows]


def check_row(row: dict, names: list) -> None:
    """A row must be exactly the published columns. Both ways."""
    missing = [n for n in names if n not in row]
    extra = [k for k in row if k not in names]
    if missing or extra:
        raise SystemExit(
            f'row does not match {FEATURES.name}:\n'
            f'  missing {len(missing)}: {missing[:12]}\n'
            f'  extra   {len(extra)}: {extra[:12]}\n'
            'The feature list is the contract a reviewer reads. Fix one or '
            'the other -- do not write a row the list cannot describe.')


# ---------------------------------------------------------------------------
# derived features
# ---------------------------------------------------------------------------

def features(c: dict) -> dict:
    """The dimensionless groups, from the case alone. No solve.

    Formulas are the plain campaign's (`make_plain_dataset_v4.features`) so
    a GD-Simple row and a plain-pipe row can be compared on the same
    quantities; the names carry `_pct` where the feature list says so.
    """
    OD, t, R, spc = c['OD'], c['t_wall'], c['R'], c['spacing']
    ID = OD - 2.0 * t
    I = math.pi * (OD ** 4 - ID ** 4) / 64.0
    A = math.pi * (OD ** 2 - ID ** 2) / 4.0
    EI = E_STEEL * I
    w = RHO_STEEL * A * G
    sigma_axial = c['tension_mt'] * TON / A
    eps_yield = SIGMA_Y0 / E_STEEL
    eps_bend = OD / (2.0 * R)
    n_sr = 4                      # `sweep.scene_for`'s own station count
    foot = c['footprint_OD']
    sag = w * spc ** 4 / (384.0 * EI * OD)
    return dict(
        D_over_t=OD / t,
        curvature=1.0 / R,
        # THE RATIO, not the pipe's absolute stiffness. Ruled 16 Oct 2026.
        # EI_comp/EI_pipe is exactly `EI_ratio`, because the body carries
        # the pipeline's own section and only its modulus is changed -- so
        # the two columns were the same number twice, and the one that read
        # as a ratio was the one the user wanted. A shroud-only baseline has
        # no body and so no ratio.
        EI_comp_by_EI_pipe=(c['EI_ratio'] if c['EI_ratio'] != '' else None),
        eps_yield_pct=100.0 * eps_yield,
        bend_over_yield=eps_bend / eps_yield,
        axial_over_yield=sigma_axial / SIGMA_Y0,
    )
    # DROPPED 16 Oct 2026 (item 36), all derivable from columns that remain
    # and so not worth a column each: eps_pure_bend_pct = OD/(2R),
    # pitch_angle = spacing/R, theta_stinger = 4 x spacing/R,
    # sag_over_OD = w.spacing^4/(384.EI.OD), lift_over_sag = lift/sag,
    # span_over_footprint = L_body/footprint, and body_covers_shroud. The
    # formulas live in the legend so dropping the columns does not drop the
    # knowledge. `sag` and `foot` are kept above because the formulas in the
    # legend are checked against them.


# ---------------------------------------------------------------------------
# one case
# ---------------------------------------------------------------------------

def _elem_over_OD(model, OD) -> float:
    """Median pipeline element length in diameters. The mesh, as one number."""
    at = {n.index: n for n in model.nodes}
    lens = sorted(abs(at[e.n2].s - at[e.n1].s) for e in model.elements
                  if getattr(e, 'connector', None) is None
                  and getattr(e, 'line_id', '') == 'pipeline')
    return (lens[len(lens) // 2] / OD) if lens else None


def run_case(c: dict, sha: str, window=True, step_scale=1.0) -> dict:
    """One passage, reduced to one row. Never raises: a failure is a row.

    THE ROW IS COMPLETE BY CONSTRUCTION, every published column present and
    None until filled. Without that, a case that raises before the solve
    returns a row missing its 34 solve-derived columns, `check_row` refuses
    it, and the contract check -- whose job is to protect the dataset --
    becomes the thing that turns a RECORDED FAILURE into a CRASH. A runner
    that cannot write down its own failures is the one thing this file
    promises not to be.
    """
    OD = c['OD']
    row = {n: None for n in feature_names()}
    row.update(
        schema_version=SCHEMA, case_id=c['case_id'], family='ILS-SIMPLE',
        block=c['block'], set=c['set'], set_name=c['set_name'],
        design='three given factorial sets, 15 Oct 2026', git_sha=sha,
        produced_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        NPS=c['NPS'], OD=OD, t_wall=c['t_wall'], D_over_t=c['D_over_t'],
        R=c['R'], tension_mt=c['tension_mt'], spacing=c['spacing'],
        # `EI_comp_by_EI_pipe` is set by `features()`, not here, so the
        # ratio has ONE source. A baseline has no body and so no modulus.
        E_body=(c['E_body_GPa'] * 1.0e9 if c['E_body_GPa'] != '' else None),
        L_body_OD=c['L_body_OD'], L_body=c['L_body'],
        L1_OD=c['L1_OD'] or None, L1=c['L1'] or None,
        L1_excess_OD=c['L1_excess_OD'] if c['L1_excess_OD'] != '' else None,
        overhang_OD=c['overhang_OD'] if c['overhang_OD'] != '' else None,
        lift_OD=c['lift_OD'], V=c['V'] or None,
        V_OD=c['V_OD'] or None, L2_OD=c['L2_OD'] or None,
        L2_over_V=c['L2_over_V'] if c['L2_over_V'] != '' else None,
        has_shroud=c['has_shroud'], footprint_OD=c['footprint_OD'],
        step_OD=c['step_OD'] * step_scale,
        target_len_m=c['target_len_m'],
        target_len_comp_m=c['target_len_comp_m'] if window else None,
        mesh_rule=('component min(2 x OD, L_body/2), 2 x OD elsewhere'
                   if window else '2 x OD, uniform (--no-window)'),
        material='j2', error=None)
    # `travel_OD` is the sweep's own clearance, not a case axis here: the
    # component is swept over SR2 the way the earlier studies swept it.
    row['travel_OD'] = None
    # HOW FAR FROM THE COMPONENT `P` LOOKS: the component's own footprint
    # plus one roller bay either side. Without a bound `P` is the whole
    # pipeline run, and the first trial row proved that is not a component
    # measurement -- its pipeline peak landed 239 D, 52 m, out in the
    # vessel-side sag, while the pipe beside the component read a third of
    # it. One bay is chosen because the span between two rollers is the
    # length over which a component's presence is felt; it is recorded per
    # row rather than assumed, in metres and in diameters.
    # SIZED OFF THE COMPONENT, not the roller footprint. Ruled 16 Oct 2026
    # (item 35): "P_window shall be component length + 1 x roller spacing on
    # both sides of the component", confirmed as a half-width of
    # L_body/2 + spacing. The footprint varies with radius and section
    # INDEPENDENTLY of the component, so sizing the window off it made two
    # cases with the same component at different radii use different search
    # boxes -- a stinger effect inside a component target.
    #
    # The over-2% stop reads this same window (item 37), so the criterion
    # and the P_ columns cannot disagree about what region they mean.
    x_window = 0.5 * c['L_body'] + c['spacing']
    row['P_window_m'] = x_window
    row['P_window_OD'] = x_window / OD
    row.update(features({**c, 'lift_OD': c['lift_OD']}))

    t0 = time.time()
    try:
        # BLOCK B IS SHROUD-ONLY: L_body = 0 and no modulus, because there
        # is no body to give one to (item 42). `build` REFUSES an E here
        # rather than ignoring it, so this cannot be papered over by
        # passing the pipeline's own value.
        kw = dict(L_body=c['L_body'], OD=OD, t_wall=c['t_wall'])
        if c['EI_ratio'] != '':
            kw['E'] = c['EI_ratio'] * E_STEEL
        if c['has_shroud']:
            kw.update(V=c['V'], L1=c['L1'], L2=c['L2'])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            sm = sp.build(**kw)
            r = ss._sweep(sm, R=c['R'], spacing=c['spacing'],
                          tension_mt=c['tension_mt'],
                          step_OD=c['step_OD'] * step_scale,
                          # 2 x OD OF THIS PIPE, passed explicitly. Left
                          # unset, the mesher takes
                          # `config.OD_MULTIPLE * config.OD_PIPE_DEF` --
                          # 2 x 406.4 mm, the FIXTURE's diameter -- which on
                          # an 8 in pipe is 3.71 x OD. The first trial row
                          # was meshed that way and `elem_over_OD` is what
                          # said so, which is the column's whole purpose.
                          mesh_OD=2.0,
                          # NONE ON A BASELINE, which has no body span to
                          # refine: `mesh_comp_OD` is '' there, and '' is
                          # not None, so the plain `if window` test sent an
                          # empty string into the window branch and asked a
                          # bodyless component for its extent.
                          mesh_comp_OD=(c['mesh_comp_OD']
                                        if window and c['mesh_comp_OD'] != ''
                                        else None),
                          x_window=x_window, OD=OD,
                          equil_tol=EQUIL_TOL,
                          strain_stop=STRAIN_STOP)
        pos, recs, sc = r['positions'], r['recs'], r['scene']
        ok = [p for p in pos if p.converged]
        row.update(n_positions=r['n'], n_converged=r['n_ok'],
                   complete=bool(r['done'].complete),
                   elem_over_OD=_elem_over_OD(r['model'], OD))
        if not ok:
            row.update(status='failed', error='no position converged')
        elif r['overstrained']:
            # ITS OWN STATUS, not `failed`, ruled by the user on 16 Oct
            # 2026 after I proposed overloading `failed` with a reason
            # string. `failed` keeps ONE meaning -- the program could not
            # solve this case, which is a defect to investigate -- and this
            # means the opposite: it solved far enough to know the answer is
            # out of range, which is a RESULT. S1's 96 refusals were read as
            # defects for weeks when part of the explanation was this.
            #
            # The passage is INCOMPLETE by construction here, so this branch
            # must come before the `partial` test or every overstrained row
            # would read `partial` instead.
            row.update(status=OVERSTRAINED,
                       error=f'pipe strain over '
                             f'{100 * STRAIN_STOP:g}% in the window at '
                             f'position {r["n"] - 1}; the recorded peak is a '
                             f'LOWER BOUND, the sweep stopped there')
        elif r['n_ok'] < r['n'] or not r['done'].complete:
            row['status'] = f'partial {r["n_ok"]}/{r["n"]}'
        else:
            row['status'] = 'ok'

        if ok:
            row.update(_targets(r, OD))
            p0 = r['p0']
            worst = next(p for p in pos if p.index == r['env'].index)
            # Taken from the solve, not recomputed: `_sweep` already
            # measured the residual at every position in order to decide
            # which ones could enter the envelope at all.
            row['equil_resid_frac'] = r['equil_resid']
            row['equil_resid_max'] = r['equil_resid_max']
            row['n_unbalanced'] = r['n_unbalanced']
            row['equil_tol'] = r['equil_tol']
            react = {n: f for (n, f, _a) in worst.result.reactions}
            row[f'react_{STATION}_kN'] = (
                react[STATION] / 1.0e3 if STATION in react else None)
            # `active_SR2` and `n_active` dropped 16 Oct 2026 (item 36):
            # which rollers carry load is stinger housekeeping, and
            # `react_SR2_kN` already says whether SR2 is one of them.
            # STRUCTURE-OWNED TARGETS ONLY. `ContactTarget.lift` is a
            # signed geometric offset in the y-down frame, not "the lift":
            # on plain pipe every target reads -0.09365 m on an 8 in
            # section, so a max over all targets reports the pipe's own
            # wall and a zero-lift case looks lifted. What the feature list
            # means is how far a STRUCTURE holds the pipe off the roller
            # arc, which is the targets the shroud owns.
            row['contact_lift_max'] = max(
                (t.lift for t in p0.contacts
                 if t.surface_owner not in ('pipe', '')), default=0.0)
    except KeyboardInterrupt:
        raise                               # the operator meant it
    except BaseException as ex:             # noqa: BLE001 -- a row, not a crash
        # BaseException, NOT Exception, and the difference cost a batch.
        # `study_simple._sweep` raised SystemExit on two DATA conditions --
        # a case whose every position is out of equilibrium, and an
        # assembly `simple_geometry` does not recognise. SystemExit is not
        # an Exception, so this handler never saw it: the worker died, the
        # row was never written, and `done_ids` therefore did not know to
        # skip it, so the next batch hit the same case and died again.
        # Three of four S3 shards sat in that loop on 17 Oct 2026, exiting
        # 0 and making no progress.
        #
        # The raises are now ValueErrors, which is the real fix. This is
        # the second line of defence: NO single case may kill a shard,
        # whatever it raises, because the cost is never one row -- it is
        # the rest of the batch plus every batch after it.
        row.update(status='failed', error=f'{type(ex).__name__}: {ex}',
                   trace=traceback.format_exc()[-800:])
    row['seconds'] = round(time.time() - t0, 2)
    row.setdefault('trace', None)
    return row


def _targets(r: dict, OD: float) -> dict:
    """The located peaks on the component and on the pipeline, plus the
    overall peak and which of the two it sits on.

    ONE PIPELINE WINDOW, not two. Until 16 Oct 2026 this returned a second
    set over a window fixed at 10 D, because the first was fixed in METRES
    (one roller bay) and so spanned 41.6 D at 8 in against 15.0 D at 24 in
    -- the same column meaning two different physical things by section,
    which a surrogate would read as the section mattering. Both were
    carried because choosing between them would have been a guess and the
    located peaks cost no extra solving.

    The guess is no longer needed: item 35 sizes the one window off the
    COMPONENT (L_body/2 + one roller spacing each side), so it no longer
    varies with the stinger, and item 36 drops the second.
    """
    lo = dict(r['located'])
    out = {}
    # PLAIN NAMES, ruled 16 Oct 2026 (item 34). The user asked for
    # `comp_peak_strain_pct` and the rest by name, could not find them, and
    # ruled the rename when told they existed as `C_strain_pct` -- a name
    # that says neither "peak" nor "component" nor "position".
    #
    # THE SECOND PIPELINE WINDOW IS GONE (item 36). `Pn_*` held the same
    # peaks over a window fixed at 10 D, carried because choosing one
    # window would have been a guess. The choice is now made: item 35 sizes
    # the single window off the COMPONENT, so it no longer varies with the
    # stinger, and `located_near` is not read.
    for key, tag in (('C', 'comp'), ('P', 'pipe')):
        d = lo[key]
        m = d['measured']
        out.update({
            f'{tag}_peak_strain_pct': 100.0 * d['peak_strain'] if m else None,
            f'{tag}_peak_strain_x_OD': d['strain_x_OD'] if m else None,
            f'{tag}_peak_moment_kNm': d['peak_moment'] / 1.0e3 if m else None,
            f'{tag}_peak_moment_x_OD': d['moment_x_OD'] if m else None,
            f'{tag}_strain_moment_gap_OD': (d['strain_moment_gap_OD']
                                            if m else None),
        })
    # KEPT ALONE out of the component's housekeeping columns (item 36): it
    # is how many elements the body was cut into, and so the direct check
    # that the item 33 mesh ruling came out as ruled rather than as
    # intended. Zero on a shroud-only baseline, which has no body.
    out['comp_n_elems'] = lo['C']['n_elements']

    # THE OVERALL PEAK IS TAKEN FROM THE TWO REGIONS, not from the passage
    # envelope, so it cannot disagree with the columns beside it. An
    # unmeasured region is not a zero and must not win by default.
    cand = [(out[f'{t}_peak_strain_pct'], t) for t in ('comp', 'pipe')
            if out[f'{t}_peak_strain_pct'] is not None]
    if cand:
        best = max(cand)
        out['peak_strain_pct'], out['peak_strain_on'] = best[0], best[1]
    else:
        out['peak_strain_pct'], out['peak_strain_on'] = None, None
    return out


# ---------------------------------------------------------------------------
# selection, resume, sharding
# ---------------------------------------------------------------------------

def trial_pick(cases: list, n: int) -> list:
    """`n` cases STRATIFIED over block, set and section, not the first `n`.

    The case list is ordered controls-first then component-major, so the
    first rows are all block B and one section -- a trial on them would
    exercise one corner and report it as a pass. This walks the three sets
    and the three sections round-robin, keeping one control, and takes the
    extremes of L_body and EI_ratio within each set first so a short trial
    still spans the design rather than its middle.
    """
    picked, seen = [], set()
    # BLOCK B, THE SHROUD-ONLY BASELINE, not block A -- the controls were
    # dropped on 16 Oct 2026 (item 39) and the baseline replaced them
    # (item 42). One is taken into every trial because it is the ONLY case
    # with no body, and so the only one that exercises the bodyless build,
    # the empty elastic span and the unmeasured C region. A trial without
    # one cannot see that path break.
    ctrl = [c for c in cases if c['block'] == 'B']
    if ctrl and n > 0:
        picked.append(ctrl[0])
        seen.add(ctrl[0]['case_id'])
    train = [c for c in cases if c['block'] == 'F']
    buckets = {}
    for c in train:
        buckets.setdefault((c['set'], c['NPS']), []).append(c)
    for key in buckets:
        buckets[key].sort(key=lambda c: (-c['L_body_OD'], -c['EI_ratio']))
    order = sorted(buckets)
    i = 0
    while len(picked) < n and any(buckets[k] for k in order):
        k = order[i % len(order)]
        i += 1
        while buckets[k]:
            c = buckets[k].pop(0)
            if c['case_id'] not in seen:
                picked.append(c)
                seen.add(c['case_id'])
                break
    return picked[:n]


def git_sha() -> str:
    try:
        return subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO,
                              capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:                                       # noqa: BLE001
        return ''


def shard_of(spec):
    """`'I/N'` -> `(I, N)`. A shard cannot change a result: every case
    builds its own scene, mesh and state and carries nothing to the next.
    `index % n` strides so the expensive cases, which cluster in
    consecutive indices, spread across workers."""
    if spec is None:
        return None
    i, n = (int(x) for x in str(spec).split('/'))
    if not (0 <= i < n) or n < 1:
        raise SystemExit(f'--shard {spec}: need 0 <= I < N and N >= 1')
    return i, n


def _siblings(mine: Path):
    """The ONLY files a worker treats as already run. A CLOSED list, not a
    glob: `ilssimple_runs*.jsonl` would also match a trial or an archive,
    and a run that reads one of those reports "all done" and does nothing
    (the plain campaign's L127-class mistake)."""
    me = Path(mine).resolve()
    cand = [HERE / 'ilssimple_runs.jsonl']
    cand += sorted(HERE.glob('ilssimple_runs.shard[0-9].jsonl'))
    return [p for p in cand if p.resolve() != me and p.exists()]


def done_ids(path: Path) -> set:
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text().splitlines():
        if line.strip():
            try:
                out.add(json.loads(line)['case_id'])
            except Exception:                               # noqa: BLE001
                pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--trial', type=int, default=None, metavar='N',
                    help='solve N cases stratified over set and section')
    # REPEATABLE. It was a single value, and `--only-set S1 --only-set S2`
    # then silently ran S2 ALONE -- a batch that looks like it is running
    # 4140 cases and is running 2592. Caught by reading the shard sizes,
    # not by any message, which is the whole reason it is `append` now.
    ap.add_argument('--only-set', default=None, action='append',
                    choices=('S1', 'S2', 'S3'))
    ap.add_argument('--only-nps', type=int, default=None)
    ap.add_argument('--shard', default=None, metavar='I/N')
    ap.add_argument('--budget', type=float, default=None, metavar='MIN',
                    help='stop cleanly after this many minutes')
    ap.add_argument('--no-window', action='store_true',
                    help='mesh uniformly at 2 x OD; for measuring what the '
                         'component window buys, not for production')
    ap.add_argument('--step-scale', type=float, default=1.0,
                    help='multiply the designed sweep step; >1 is coarser '
                         'and is recorded in the row')
    a = ap.parse_args()

    names = feature_names()
    cases, _comps, _spec = design.cases()
    # The case list is numbered over the WHOLE design and only then
    # filtered -- never the other way (L134). A filter that renumbered would
    # write one section's rows under another's ids and pass every merge check.
    if a.only_set:
        want = set(a.only_set)
        cases = [c for c in cases if c['set'] in want]
    if a.only_nps:
        cases = [c for c in cases if c['NPS'] == a.only_nps]
    if a.trial:
        cases = trial_pick(cases, a.trial)

    out = a.out or OUT
    sh = shard_of(a.shard)
    if sh:
        i, n = sh
        cases = [c for k, c in enumerate(cases) if k % n == i]
        if a.out is None:
            out = HERE / f'ilssimple_runs.shard{i}.jsonl'

    already = done_ids(out)
    for p in _siblings(out):
        already |= done_ids(p)
    todo = [c for c in cases if c['case_id'] not in already]

    sha = git_sha()
    print(f'{out.name}: {len(cases)} selected, {len(already)} already done, '
          f'{len(todo)} to run'
          + (f'  [shard {sh[0]}/{sh[1]}]' if sh else ''))
    if a.no_window:
        print('  *** --no-window: uniform 2 x OD. The located peaks will be '
              'mesh-limited (two elements over a body to 10 D).')
    if not todo:
        return 0

    t_start = time.time()
    n_ok = n_fail = 0
    with open(out, 'a') as fh:
        for k, c in enumerate(todo, 1):
            row = run_case(c, sha, window=not a.no_window,
                           step_scale=a.step_scale)
            check_row({x: y for x, y in row.items() if x != 'trace'}, names)
            fh.write(json.dumps(row) + '\n')
            fh.flush()
            ok = row['status'] == 'ok'
            n_ok += ok
            n_fail += not ok
            # A BASELINE HAS NO EI AND NO COMPONENT PEAK, so neither can
            # be formatted as a number. They print as `--`, which is what
            # the row itself says.
            ei = c['EI_ratio']
            ei_s = f'{ei:>4g}' if ei != '' else '  --'
            cs, cx = row.get('comp_peak_strain_pct'), row.get(
                'comp_peak_strain_x_OD')
            ps, px = row.get('pipe_peak_strain_pct'), row.get(
                'pipe_peak_strain_x_OD')
            comp_s = (f'comp {cs:.4f}% @ {cx:+.2f}D  ' if cs is not None
                      else 'comp      --         ')
            pipe_s = (f'pipe {ps:.4f}% @ {px:+.2f}D  ' if ps is not None
                      else f'{row["error"]}  ')
            print(f'  [{k}/{len(todo)}] {row["case_id"]} {c["set"]} '
                  f'NPS{c["NPS"]:>3} L_body {c["L_body_OD"]:>4g}D '
                  f'EI {ei_s} -> {row["status"]:<18s} '
                  + comp_s + pipe_s
                  + f'{row["seconds"]:.1f}s', flush=True)
            if a.budget and (time.time() - t_start) / 60.0 >= a.budget:
                print(f'  budget {a.budget:g} min reached after {k} cases')
                break
    mins = (time.time() - t_start) / 60.0
    print(f'{n_ok} ok, {n_fail} not ok, {mins:.1f} min '
          f'({60 * mins / max(n_ok + n_fail, 1):.1f} s a case)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
