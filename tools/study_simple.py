#!/usr/bin/env python3
"""study_simple.py -- GD-Simple: an elastic pipe body over an offset shroud.

    python3 tools/study_simple.py [--R 85] [--spacing 9] [--tension 100]
                                  [--E 210] [--L-body 10] [--V 1.5]
                                  [--L1 10] [--L2 2.5] [--step 2]
                                  [--E-sweep 50,100,210,400]

Every length flag is in PIPE DIAMETERS; `--E` and `--E-sweep` are in GPa.
`--tension` is in MT. The conversions happen once, here, because
`slay.define.simple` works in metres and pascals and does not know what a
diameter is.

WHAT IT REPORTS. Two regions, per `slay.report.regions`:

    Xb   inside the body of the component
    Xe   outside it, the pipeline either side -- TWO spans, not one

and `Xb/Xe` as the ratio, which is the question the scheme is drawn to
answer: does the component carry more strain than the pipe it displaces, or
less.

NO PUBLISHED COUNTERPART. Neither paper defines a GD-Simple, so nothing
here is validation and no column is a delta against a reference. The
comparison that means something is INTERNAL -- one modulus against another,
or Xb against Xe at the same modulus -- which is also why `--E-sweep`
exists.

THE CONTROL CASE IS `--E 210 --R 250`, and it is worth running first. At
the pipeline's own modulus the body differs from plain pipe in exactly one
way -- it cannot yield -- so where nothing yields anyway it must be
indistinguishable from pipe. Measured 8 Oct 2026: Xb 0.2031% against Xe
0.2031%, ratio **1.000**. That is the whole chain verified at once: the
modulus override landed, the elastic law landed, and the region boundary is
where the body is.

`--E 210` AT A LAY RADIUS THAT YIELDS IS NOT A CONTROL, and reading it as
one would be a mistake worth naming. At R = 85 the same case gives Xb
0.3161% against Xe 1.1110%, a ratio of 0.285 -- and that is a RESULT, not a
defect. The pipe either side is plastic at 1.1%, where its tangent modulus
has collapsed to E*H/(E+H); the body cannot yield, so it stays on the full
210 GPa, becomes by far the stiffer member, and sheds curvature into its
softer neighbours while taking more moment (1451 against 1361 kN.m). The
effect is large: a bare shroud of the same V, L1 and L2 peaks at 0.8223%,
so inserting a non-yielding body of its own pipeline section makes the
adjacent pipe **35% worse**.

That asymmetry is the component's actual mechanism and the reason to run it.
It also means Xb < Xe is the NORMAL reading once the line is plastic, and
Xb/Xe is a measure of how much strain the body is pushing outboard rather
than a measure of how hard the body is working.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from slay.data.materials import material                    # noqa: E402
from slay.define import simple as sp                        # noqa: E402
import json                                                 # noqa: E402
from slay.model.assemble import MeshWindow, build_model      # noqa: E402
from slay.physics.problem import build_problem              # noqa: E402
from slay.report import passage as rp                       # noqa: E402
from slay.report import regions as rg                       # noqa: E402
from slay.study import sweep                                # noqa: E402

D = 0.4064
TON = 9.80665e3

# The narrow P window, in DIAMETERS, scale-consistent across sections. Ten
# because a component's influence on the pipe beside it decays over a few
# diameters: at 24 in that is 6.1 m, inside one 9 m roller bay, so the
# window reports the pipe ADJACENT to the component rather than whichever
# roller happens to fall in it.
X_NEAR_OD = 10.0


def run_reduction(rec, spacing, step_OD, mesh_OD=None):
    """Sweep one ILS-SIMPLE built from a reduction artifact.

    THE SOLVED CASE IS THE ONE THAT WAS WRITTEN DOWN AND DRAWN. The five
    parameters come out of `ils_simple_studies/2026-10_reduction_checks/<case>.json` verbatim rather than
    being recomputed here, so the figure, the artifact and this result
    cannot describe three slightly different components.
    """
    s_, e_ = rec['simple'], rec['equivalent']
    sm = sp.build(E=s_['E'], L_body=s_['L_body'], V=s_['V'], L1=s_['L1'],
                  L2=s_['L2'], centre_x=s_['centre_x'])
    return (_sweep(sm, rec['R'], spacing, rec['tension_mt'], step_OD,
                   mesh_OD), sm, e_)


def _equil_resid(problem, result, scene) -> float:
    """|residual| / |applied|, vertical, over the slots AND the anchor.

    The anchor is not a slot, so a sum over slots alone does not balance and
    a check that forgot it would fail by whatever the anchor carries.
    """
    applied = sum(l.fy for l in problem.loads)
    slots = sum(f * scene.by_name(n).normal[1]
                for (n, f, _a) in result.reactions)
    anchor = sum(f for d, f in result.anchor_reactions if d % 3 == 1)
    if abs(applied) < 1.0:
        return float('nan')
    return abs(slots + anchor + applied) / abs(applied)


def _sweep(sm, R, spacing, tension_mt, step_OD, mesh_OD=None,
           mesh_comp_OD=None, OD=None, x_window=None, equil_tol=None,
           strain_stop=None):
    """Solve the passage and measure it. Pure; prints nothing.

    `mesh_OD` is the ELEMENT LENGTH in diameters, not the sweep advance.
    The two are independent and are easy to confuse: `step_OD` is how far
    the pipe moves between positions, `mesh_OD` is how finely it is cut up.
    None leaves the mesher on its ruled density (G10, 2 x OD).

    `mesh_comp_OD` refines the BODY SPAN ALONE, through a `MeshWindow`
    (item 30). It is the lever the ILS-SIMPLE design needs and `mesh_OD` is
    not: a global 0.25 x OD takes the 8 in model from 238 elements to 1876
    to fix a 0.44 m component, where the window costs a handful. Measured at
    the ruled density, a 1 D body gets TWO elements -- enough for a peak
    magnitude, not enough for a located one.

    `OD` is the pipe's own diameter, for the diameter-keyed arguments. It
    defaults to the fixture's 406.4 mm, which is what every earlier caller
    assumed; a GD-Simple built on another section must pass its own or the
    windows and the step would be sized in the wrong diameter.
    """
    OD = D if OD is None else OD
    L = sm.extent[1] - sm.extent[0]
    scene = sweep.scene_for(R=R, spacing=spacing, L_comp=L)
    s_centre = sweep.start_centre(scene, L)
    pkw = dict(elastic_spans=sm.elastic_spans(s_centre),
               E_by_owner=sm.E_by_owner())
    mkw = {} if mesh_OD is None else dict(target_len=mesh_OD * OD)
    if mesh_comp_OD is not None:
        # A WINDOW OVER A BODY THAT DOES NOT EXIST is a caller error, not
        # something to quietly skip: the caller believes it is refining the
        # component mesh and would read the result as if it had.
        if not sm.has_body:
            raise ValueError(
                'mesh_comp_OD refines the BODY span and this GD-Simple is '
                'shroud-only (L_body = 0), so there is no body to refine. '
                'Pass mesh_comp_OD=None for a baseline.')
        lo, hi = sm.body_span(s_centre)
        # The SAME window to the solve and to the re-pose. `passage_model`
        # exists so a re-posed position agrees with the solved one; a window
        # given to one and not the other re-indexes every element and the
        # sections table would carry strains against the wrong ones.
        mkw['extra_segments'] = (MeshWindow(
            s_lo=lo, s_hi=hi, target_elem_len=mesh_comp_OD * OD),)
    # THE OVER-2% STOP (tracker item 37, ruled 16 Oct 2026). The sweep is
    # abandoned at the first CONVERGED position whose PIPE strain, inside
    # the same window the P columns use, goes over `strain_stop`.
    #
    # `zone` takes only the scene, so the reporting band is known BEFORE
    # the passage runs -- which is the only reason the criterion can be
    # applied while it is still running rather than afterwards.
    #
    # The body is excluded from the measurement: see `window_peak_strain`.
    # A shroud-only baseline has no body to exclude and passes None.
    body_owner = sp.BODY_ID if sm.has_body else None
    stop = None
    if strain_stop is not None:
        zone_s_max, _lab = rp.zone(scene, rp.DROP_AT_TIP)

        def stop(p_):
            return rg.window_peak_strain(
                p_, p_.problem, s_centre=s_centre, centre_x=sm.centre_x,
                x_window=x_window, zone_s_max=zone_s_max,
                body_owner=body_owner) > strain_stop

    positions = sweep.run(scene, sm.ils, L_comp=L, step=step_OD * OD,
                          tension=tension_mt * TON, material=material('j2'),
                          stop_when=stop, **pkw, **mkw)
    # WHETHER IT FIRED, decided on the LAST position rather than tracked
    # through the loop: `sweep.run` breaks immediately after the position
    # that trips it, so the last one solved is the one that did -- unless
    # the passage simply ran out of travel, which `completion` reports
    # separately below.
    overstrained = bool(positions and stop is not None and stop(positions[-1]))
    recs = rp.measure(positions, scene, L_comp=L)
    positions_all, recs_all = list(positions), list(recs)
    model = sweep.passage_model(scene, sm.ils, s_centre=s_centre, **mkw)

    # EQUILIBRIUM BEFORE ENVELOPE. `result.converged` is the solver's own
    # verdict and it is not the same thing as a balanced state: measured on
    # this build, POSITION 0 AT SHIFT 0 reports converged while its vertical
    # reactions miss the applied load by 14.7% (8 in), 13.9% (16 in) and
    # 41.1% (24 in), against 1e-7 to 1e-4 at every later position of the
    # same passages. `seeded` is False there, so it is not an artefact of
    # pairing a staged solve with a direct re-pose -- and the reactions give
    # it away directly: SR3 = SR4 = SR5 = 102.2 kN on the 8 in case, SR4 =
    # SR5 = 0.0 with SR7 = -SR6 exactly on the 24 in one. Equal reactions at
    # unequal stations on a curved stinger is an unresolved contact set, not
    # a solved equilibrium. It is the UNRELAXED START STATE.
    #
    # It mattered because it reached the targets: four rows of the 20-case
    # trial carried a pipeline peak taken from shift 0, `rp.envelope` having
    # trusted `converged`.
    #
    # EXCLUDED BY MEASUREMENT, NOT BY INDEX. A rule that dropped position 0
    # would be right for the wrong reason: it would keep a later unbalanced
    # position and discard a good first one. The margin is wide enough that
    # the tolerance is not a tuned number -- the excluded position is some
    # 4000x the worst position kept.
    equil = {}
    if equil_tol is not None:
        for p_ in positions:
            # EACH RESULT AGAINST ITS OWN PROBLEM, which `sweep.run` now
            # carries. The re-pose this used to do is not equivalent: it
            # gave residuals up to 4.32 on a passage whose solved pairs
            # balance to 1e-5, which is what sent item 32 looking for a
            # defect in the structure that was never there.
            if not p_.converged or p_.problem is None:
                continue
            equil[p_.index] = _equil_resid(p_.problem, p_.result, scene)
        # `equil_tol = inf` measures every position and excludes none,
        # which is what a caller wants while the residual itself is still
        # being argued about: the evidence lands on the row, the reported
        # numbers do not move.
        # `d > tol`, not `not (d < tol)`. NaN fails both comparisons, and
        # the two spellings differ on exactly that: the second EXCLUDES an
        # unmeasurable position, which under `tol = inf` -- measure
        # everything, exclude nothing -- would be the one thing it must not
        # do. A residual is NaN when the applied load is below 1 N, i.e.
        # when there was nothing to balance.
        bad = {i for i, d in equil.items() if d > equil_tol}
        kept = [r for r in recs if r.index not in bad]
        if not kept:
            # ValueError, NOT SystemExit. This is a property of the CASE
            # -- every position it reached is out of balance -- so it is a
            # row the caller should record and move past, exactly like a
            # divergence. SystemExit derives from BaseException, so the
            # runner's `except Exception` could not catch it: it killed the
            # worker instead, the row was never written, and the shard hit
            # the same case again on restart. Three of four S3 shards sat
            # in that loop on 17 Oct 2026 making no progress at all.
            raise ValueError(
                f'every converged position is out of equilibrium beyond '
                f'{equil_tol:g}: ' + ', '.join(f'{i}:{equil[i]:.2e}'
                                               for i in sorted(equil)))
        recs = kept
        # COMPLETION IS JUDGED ON THE WHOLE PASSAGE, not on the survivors.
        # `sweep.completion` asks whether the component travelled from clear
        # of the station to clear of it again; drop the earliest position and
        # a complete passage reports itself incomplete. So the filtered list
        # drives the ENVELOPE and the located peaks, and `positions_all`
        # drives completion and the position counts.
        positions = [p_ for p_ in positions if p_.index not in bad]
    env = rp.envelope(recs)
    # BY `.index`, NOT BY LIST POSITION. `env.index` is a POSITION's own
    # index and `positions` is now a FILTERED list, so `positions[env.index]`
    # indexes one thing by the other's numbering. The two coincided for as
    # long as nothing was ever dropped, and the equilibrium exclusion broke
    # that on its first production case: every control after the first came
    # back `IndexError: list index out of range`.
    _worst = next(p_ for p_ in positions if p_.index == env.index)
    p0 = sweep.repose(model, scene, shift=_worst.shift,
                      s_centre=s_centre, problem_kw=pkw, ils=sm.ils,
                      tension=tension_mt * TON, material=material('j2'))
    geom = rg.simple_geometry(sm.ils, s_centre)
    # A SHROUD-ONLY GD-Simple HAS NO BODY GEOMETRY, and `simple_geometry`
    # returning None for it is correct rather than a failure. The Xb/Xe
    # scheme keys on a neutral body owning a span; with no body there is no
    # span to own and no C region to report. So the baseline skips both and
    # reports the PIPELINE alone, which is the entire point of it: the lift
    # with no stiffening. Anything else with no geometry is still a defect.
    if geom is None and sm.has_body:
        # Also a ValueError, and for the same reason: whatever it says
        # about the assembly, it must reach the caller as a row rather than
        # as the end of the process.
        raise ValueError('simple_geometry did not recognise this assembly')
    return dict(geom=geom,
                peaks=(rg.region_peaks(positions, p0, geom, env.zone_s_max)
                       if geom is not None else None),
                # The ILS-SIMPLE targets (item 31): peak strain and peak
                # moment on the body and on the pipeline, each located from
                # the component centre. Reported alongside the Xb/Xe band
                # peaks rather than instead of them, so the one study that
                # produced both can be read either way while the datasets
                # move over.
                located=rg.located_peaks(
                    positions, p0, body_owner=body_owner,
                    s_centre=s_centre, OD=OD, zone_s_max=env.zone_s_max,
                    centre_x=sm.centre_x, x_window=x_window),
                # THE SAME PEAKS OVER A SECOND, NARROWER WINDOW, fixed in
                # DIAMETERS. One roller bay is 9 m whatever the pipe is, so
                # the bay window spans 41.6 D at 8 in, 22.4 D at 16 in and
                # 15.0 D at 24 in -- and measured, the 8 in rows then put
                # their pipeline peak at -39 to -43 D, hard against the
                # edge, out on a distant roller, while 16 in puts it at
                # -0.56 D on the junction itself. The same column would mean
                # two different physical things by section, and a surrogate
                # would read that as the section mattering.
                #
                # BOTH ARE RECORDED RATHER THAN ONE CHOSEN, because the
                # located peaks are computed from stored results -- no
                # solving -- so carrying a second window costs almost
                # nothing, while picking the wrong one costs the whole run
                # again. The fit can use either.
                located_near=rg.located_peaks(
                    positions, p0, body_owner=body_owner,
                    s_centre=s_centre, OD=OD, zone_s_max=env.zone_s_max,
                    centre_x=sm.centre_x,
                    x_window=(X_NEAR_OD * OD if x_window is not None
                              else None)),
                done=sweep.completion(positions_all, L, clear_before=1.0,
                                      clear_after=1.0),
                overstrained=overstrained,
                strain_stop=strain_stop,
                env=env, n=len(positions_all),
                # CONVERGENCE IS COUNTED OVER EVERY POSITION, not over the
                # survivors. Counted on the filtered list, a passage where
                # all 44 positions converged and the start state was
                # excluded reports 43 of 44 -- and the runner calls that
                # `partial`. Measured: the first five control rows after the
                # exclusion went in ALL read `partial`, none read `ok`, on
                # passages that were complete and fully converged. A status
                # column that says `partial` on every row is a column a
                # filter cannot use, and `status == "ok"` would have selected
                # nothing out of 17337 rows.
                n_ok=sum(1 for r in recs_all if r.converged),
                # The residual per position, the worst of the KEPT ones, and
                # how many were disqualified. All three on the row: a
                # dataset that excluded positions without saying how many
                # would be quietly reporting a different quantity.
                equil=equil, equil_tol=equil_tol,
                equil_resid=equil.get(env.index),
                equil_resid_max=max((d for i, d in equil.items()
                                     if i in {p_.index for p_ in positions}),
                                    default=None),
                n_unbalanced=sum(1 for d in equil.values()
                                 if not (d < (equil_tol or float('inf')))),
                # THE SOLVED PASSAGE ITSELF, carried so a dataset runner can
                # take reactions, the contact state and an equilibrium
                # residual off the same solve rather than repeating it. A
                # second solve would be a second answer: `_sweep` is now the
                # one place a GD-Simple passage is posed, and anything
                # measured elsewhere from its own solve could silently differ.
                scene=scene, s_centre=s_centre, positions=positions,
                recs=recs, p0=p0, model=model, L_comp=L, simple=sm)


def run_case(E_GPa, L_body_D, V_D, L1_D, L2_D, R, spacing, tension_mt,
             step_OD):
    """Solve one GD-Simple passage and measure it. Pure; prints nothing."""
    sm = sp.build(E=E_GPa * 1.0e9, L_body=L_body_D * D, V=V_D * D,
                  L1=L1_D * D, L2=L2_D * D)
    L = sm.extent[1] - sm.extent[0]
    scene = sweep.scene_for(R=R, spacing=spacing, L_comp=L)
    s_centre = sweep.start_centre(scene, L)

    # ONE dict for the solve and for the re-pose. `E_by_owner` gives the body
    # its modulus; the elastic span stops it yielding. Both must reach BOTH
    # calls or `differs_only_in_contact` is right to say they are not the
    # same problem -- and `with_buffer` is what keeps the feedstock buffer's
    # own elastic span from being replaced by the body's (L109).
    pkw = dict(elastic_spans=sm.elastic_spans(s_centre),
               E_by_owner=sm.E_by_owner())

    positions = sweep.run(scene, sm.ils, L_comp=L, step=step_OD * D,
                          tension=tension_mt * TON, material=material('j2'),
                          **pkw)
    recs = rp.measure(positions, scene, L_comp=L)
    env = rp.envelope(recs)

    model = sweep.passage_model(scene, sm.ils, s_centre=s_centre)
    p0 = sweep.repose(model, scene, shift=positions[env.index].shift,
                      s_centre=s_centre, problem_kw=pkw, ils=sm.ils,
                      tension=tension_mt * TON, material=material('j2'))

    geom = rg.simple_geometry(sm.ils, s_centre)
    if geom is None:
        raise SystemExit(
            'simple_geometry did not recognise this assembly as a '
            'GD-Simple. That is a defect, not a result -- the scheme keys on '
            'the shape (a neutral body owning a span over a shroud that '
            'owns contact) and one of those two facts is not true of what '
            'was built.')
    peaks = rg.region_peaks(positions, p0, geom, env.zone_s_max)
    done = sweep.completion(positions, L, clear_before=1.0, clear_after=1.0)
    return dict(simple=sm, geom=geom, peaks=peaks, done=done,
                n=len(positions),
                n_ok=sum(1 for r in recs if r.converged))


def _cell(r):
    """A region's peak, or `--` when the region holds no elements.

    L097: an unmeasured region printed as `0.0000%` reads as a measured zero
    strain, and nobody checks a quiet number.
    """
    if not r['measured']:
        return f'{"--":>9s}'
    return f'{100 * r["peak_strain"]:8.4f}%'


def main() -> int:
    def arg(flag, cast, default):
        return cast(sys.argv[sys.argv.index(flag) + 1]) \
            if flag in sys.argv else default

    # --FROM-ARTIFACTS: sweep the reductions `simplify_ils.py` wrote.
    if '--from-artifacts' in sys.argv:
        src = REPO / 'ils_simple_studies' / '2026-10_reduction_checks'
        only = arg('--case', str, '')
        files = ([src / f'simple_{only.lower()}.json'] if only
                 else sorted(src.glob('simple_*.json')))
        spacing = arg('--spacing', float, 9.0)
        # 1 x OD, matching `study_table_xxiii.py`'s own default. The GD-TP
        # numbers these are compared against were swept at that advance, and
        # a different one would change the envelope before any physics did.
        step_OD = arg('--step-OD', float, 1.0)
        mesh_OD = arg('--mesh-OD', float, 0.0) or None
        print(f'ILS-SIMPLE swept from the reductions in ils_simple_studies/2026-10_reduction_checks/.  '
              f'spacing {spacing:.0f} m, step {step_OD:g} x OD, mesh '
              f'{"ruled 2 x OD" if mesh_OD is None else f"{mesh_OD:g} x OD"}')
        print('  *** PREDICTION, no published counterpart. The GD-TP column '
              'is OUR OWN earlier\n      result for the layout each case '
              'was reduced from -- not a reference value.')
        print()
        # Xe AGAINST THE GD-TP PEAK, not Xb. A GD-TP's governing strain
        # sits at the PIPE-TO-COMPONENT JUNCTION -- the ledger's TABLE XX
        # note says so in as many words -- which is outboard of the body
        # and therefore in Xe's territory, not Xb's. Quoting Xb against it
        # compares two different pieces of steel and reads as a 90%
        # shortfall that is really a change of location.
        print(f'{"case":5s}{"R":>5s}{"E/GPa":>7s}{"Xb":>10s}{"Xe":>10s}'
              f'{"Xb/Xe":>7s}{"GD-TP":>9s}{"Xe/GDTP":>9s}'
              f'{"Xb M":>9s}{"dM":>7s}{"el b/e":>9s}  passage')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            for f in files:
                rec = json.loads(f.read_text())
                r, sm, e_ = run_reduction(rec, spacing, step_OD, mesh_OD)
                xb, xe = r['peaks']['Xb'], r['peaks']['Xe']
                gdtp = rec['reference']['gdtp_strain_pct']
                bm = rec['reference']['gdtp_body_moment_kNm']
                ratio = (xb['peak_strain'] / xe['peak_strain']
                         if xe['measured'] and xe['peak_strain'] > 0 else 0.0)
                print(f'{rec["case"]:5s}{rec["R"]:5.0f}'
                      f'{e_["E_equiv"] / 1e9:7.0f}'
                      f'{_cell(xb):>10s}{_cell(xe):>10s}{ratio:7.3f}'
                      f'{gdtp:8.4f}%'
                      # BOTH SIDES IN PER CENT. `peak_strain` is a
                      # FRACTION and the recorded GD-TP figure is a per
                      # cent, so dividing them raw under-reports by 100 --
                      # this printed 0.4% for what is 41.8%.
                      f'{100.0 * (100.0 * xe["peak_strain"]) / gdtp:8.1f}%'
                      f'{xb["peak_moment"] / 1e3:8.0f}k'
                      # Against the GD-TP BODY moment, which is where
                      # TABLE XXI and XXIV report it and what Sec. 2 records.
                      f'{100.0 * (xb["peak_moment"] / 1e3 / bm - 1.0):+6.1f}%'
                      f'{xb["n_elements"]:4d}/{xe["n_elements"]:<4d} '
                      f'{"full" if r["done"].complete else str(r["done"])}')
        return 0

    R = arg('--R', float, 85.0)
    spacing = arg('--spacing', float, 9.0)
    tension = arg('--tension', float, 100.0)
    L_body = arg('--L-body', float, 10.0)
    V = arg('--V', float, 1.5)
    L1 = arg('--L1', float, 10.0)
    L2 = arg('--L2', float, 2.5)
    step = arg('--step', float, 2.0)
    sweep_E = arg('--E-sweep', str, '')
    Es = ([float(x) for x in sweep_E.split(',')] if sweep_E
          else [arg('--E', float, 210.0)])

    print(f'GD-Simple.  R = {R:.0f} m, spacing = {spacing:.0f} m, '
          f'{tension:.0f} MT, step = {step:g} x OD')
    print(f'  body  L = {L_body:g} D, fully ELASTIC, pipeline section')
    print(f'  shroud  V = {V:g} D (pipe C/L to bottom flat), '
          f'L1 = {L1:g} D, L2 = {L2:g} D')
    print('  *** NO PUBLISHED COUNTERPART. Neither paper defines a '
          'GD-Simple, so every\n      number below is a PREDICTION and the '
          'comparisons are internal only.')
    print()
    print(f'{"E/GPa":>7s} {"Xb (body)":>10s} {"Xe (pipe)":>10s} '
          f'{"Xb/Xe":>7s} {"Xb M":>9s} {"Xe M":>9s} '
          f'{"el b/e":>8s}  passage')

    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for E in Es:
            r = run_case(E, L_body, V, L1, L2, R, spacing, tension, step)
            xb, xe = r['peaks']['Xb'], r['peaks']['Xe']
            ratio = (xb['peak_strain'] / xe['peak_strain']
                     if xe['measured'] and xe['peak_strain'] > 0 else 0.0)
            print(f'{E:7.0f} {_cell(xb):>10s} {_cell(xe):>10s} '
                  f'{ratio:7.3f} '
                  f'{xb["peak_moment"] / 1e3:8.0f}k {xe["peak_moment"] / 1e3:8.0f}k '
                  f'{xb["n_elements"]:3d}/{xe["n_elements"]:<4d} '
                  f'{"full" if r["done"].complete else str(r["done"])}')
            g = r['geom']
            if not g.body_covers_shroud:
                print(f'{"":7s}   note: the body ({g.L_body / D:.2f} D) does '
                      f'NOT cover the shroud ({g.L_total / D:.2f} D), so part '
                      f'of the lift is in Xe\n{"":7s}         and Xe is not '
                      f'plain unlifted pipe.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
