#!/usr/bin/env python3
"""compare_ils_simple.py -- ILS-SIMPLE against the actual component.

    python3 tools/compare_ils_simple.py --trial            # one per family
    python3 tools/compare_ils_simple.py --case TP5-A --case SB2-A
    python3 tools/compare_ils_simple.py --all [--shard I/N]

Reads `ils_simple_studies/2026-12_comparison/COMPARISON_CASES_PROPOSED.csv` and, for each case,
runs a PAIR: the actual component through a full passage, and the
ILS-SIMPLE stand-in reduced from that same built component. One JSON row
per case is appended to `ils_simple_studies/2026-12_comparison/runs/compare_runs.jsonl`, flushed
per case and resumed by `case_id`. The case list is frozen: L141 says a
resume key that is a POSITION goes stale when the design moves, so this
resumes on the case_id the CSV itself prints, which names the case.

NOT VALIDATION. Both sides are this program's own models. No published
study defines a GD-Simple, so the comparison measures the REDUCTION.

HOW EACH FAMILY IS REDUCED (ils_simple_studies/2026-12_comparison/ANALYSIS_PLAN.md):

    TP     simplify.simplify            EI off the section, lift = OD_comp/2
    SHTP   simplify.simplify_in_shroud  EI off the body, lift off the shroud
    EAST   stiffness_rig.measure        EI measured; no shroud (no lift)
    EASB   stiffness_rig.measure        EI measured; lift off the base
           + simplify.contact_profile

ONE METRIC ON BOTH SIDES, and that is the point of writing this as one
tool rather than reusing the per-family runners. Each of those reports in
its own regions (X1-X5, X_c/X_i/X_e, Xb/Xe) and a comparison across them
would be a comparison of region definitions. Here BOTH sides go through
`regions.located_peaks` with `body_owner=None`: every element on the
`pipeline` line is one region, the component body included, frame members
excluded. The peak strain and peak moment over the passage, and where each
sits from the component centre, are taken the same way for both.

EQUILIBRIUM IS FILTERED ON BOTH SIDES with `study_simple._equil_resid` at
the same tolerance. `_sweep` already does it for the stand-in; the actual
side's `slide.passage` does not, and without it the unrelaxed start state
(item 32) could carry a peak on one side only.

THE OVER-2% STOP IS OFF. A stopped sweep records a lower bound, and a
comparison needs the true peak on both sides.
"""
from __future__ import annotations

import copy
import csv
import json
import math
import os
import sys
import time
import traceback
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import ils_builder                                            # noqa: E402
import slide                                                  # noqa: E402
import stiffness_rig as rig                                   # noqa: E402
import study_easb_cases                                       # noqa: E402
import study_f2                                               # noqa: E402
import study_simple as ss                                     # noqa: E402
from slay.define import simple as sp                          # noqa: E402
from slay.define import simplify as S                         # noqa: E402
from slay.report import passage as rp                         # noqa: E402
from slay.report import regions as rg                         # noqa: E402
from slay.study import sweep                                  # noqa: E402

CASES_CSV = REPO / 'ils_simple_studies' / '2026-12_comparison' / 'COMPARISON_CASES_PROPOSED.csv'
OUT = REPO / 'ils_simple_studies' / '2026-12_comparison' / 'runs' / 'compare_runs.jsonl'
FIXTURE = REPO / 'rebuild' / 'fixtures' / 'standard_ils_layouts.json'
D = 0.4064
EQUIL_TOL = 1.0e-2          # the ILS-SIMPLE dataset's tolerance
TRIAL = ('TP5-A', 'SH1-A', 'ST2-A', 'SB2-A')
# The trial cases are chosen to TIE BACK: TP5-A is the 40 D outlier B4's
# geometry, ST2-A is EA-ST F2 case 1 exactly (L_top 22 D), SB2-A is EA-SB
# F2 case 2. SH1-A is the ILS-SHTP fixture as shipped.


def _num(v):
    return float(v) if v not in ('', None) else None


def load_cases():
    with open(CASES_CSV) as fh:
        return {r['case_id']: r for r in csv.DictReader(fh)}


def _arch(name):
    return copy.deepcopy({a['id']: a for a in json.loads(
        FIXTURE.read_text())['archetypes']}[name]['definition'])


# ---------------------------------------------------------------------------
# build the actual component, and reduce it
# ---------------------------------------------------------------------------

def build_actual(c):
    fam = c['family']
    if fam == 'TP':
        d = _arch('ILS-TP')
        d['components'][0].update(t_comp=_num(c['t_comp_mm']) / 1000.0,
                                  L_comp=_num(c['L_comp_D']) * D)
        return ils_builder.build_ils(d)
    if fam == 'SHTP':
        d = _arch('ILS-SHTP')
        V = _num(c['V_D']) * D
        for comp in d['components']:
            if comp['code'] == 'GD-SH':
                comp.update(V=V, L1=_num(c['L1_D']) * D,
                            L2=_num(c['L2_D']) * D)
            else:
                comp.update(t_comp=_num(c['t_comp_mm']) / 1000.0,
                            L_comp=_num(c['L_comp_D']) * D)
        d['associations'][0]['value'] = V
        return ils_builder.build_ils(d)
    if fam == 'EAST':
        return study_f2.build(_num(c['P_c1_D']), _num(c['kT']),
                              _num(c['L_top_D']), c['connection_system'])
    if fam == 'EASB':
        return study_easb_cases.build(dict(
            system=c['connection_system'], P_l1=_num(c['P_l1_D']),
            P_l2=_num(c['P_l2_D']), P_v=_num(c['P_v_D']), kB=_num(c['kB']),
            P_c1=_num(c['P_c1_D'])))
    raise ValueError(f'unknown family {fam!r}')


def reduce(c, ils):
    """(Simple, equivalence record). The record is what the stand-in WAS
    given and what it cannot reproduce."""
    fam = c['family']
    if fam == 'TP':
        sm, eq = S.simplify(ils)
        return sm, dict(method='simplify', EI_ratio=eq.EI_ratio,
                        E_equiv_GPa=eq.E_equiv / 1e9, EA_error=eq.EA_error,
                        L_body_m=eq.L, V_m=eq.depth)
    if fam == 'SHTP':
        sm, eq = S.simplify_in_shroud(ils)
        return sm, dict(method='simplify_in_shroud',
                        EI_ratio=eq.body.EI_ratio,
                        E_equiv_GPa=eq.body.E_equiv / 1e9,
                        EA_error=eq.body.EA_error, L_body_m=eq.body.L,
                        V_m=eq.shroud.V, L1_m=eq.shroud.L1,
                        L2_m=eq.shroud.L2)
    m = rig.measure(ils, c['case_id'])
    rec = dict(method='stiffness_rig', EI_ratio=m['ratio'],
               E_equiv_GPa=m['E_eq'] / 1e9, L_body_m=m['L'],
               rig_lin_err=m['lin_err'], rig_bnd_err=m['bnd_err'],
               rig_ctrl_err=m['ctrl_err'])
    if fam == 'EAST':
        # A top structure leaves the roller on the plain pipe: no shroud.
        return sp.build(E=m['E_eq'], L_body=m['L']), rec
    p = S.contact_profile(ils, n=2001)       # the EA-SB tool's own sampling
    rec.update(V_m=p.V, L1_m=p.L1, L2_m=p.L2)
    return sp.build(E=m['E_eq'], L_body=m['L'], V=p.V, L1=p.L1,
                    L2=p.L2), rec


# ---------------------------------------------------------------------------
# one metric for both sides
# ---------------------------------------------------------------------------

def _moment_outside(kept, prob0, s_centre, centre_x, zone_s_max, half_span):
    """Peak |moment| on the PIPELINE outside the stiffened span, located.

    Ruled by the user, 15 Dec 2026: "measure peak moment on the pipeline,
    just outside connectors". The whole-line peak is not like for like on
    the EA families -- the stand-in's body is the pipe AND the frame merged,
    so it carries the frame's moment, while on the actual component the
    frame is on its own lines and the pipe under it carries little. The
    trial showed it: EA moments +12 to +14%, with the stand-in's peak at
    -1.25 D, inside its body, and the actual's at -6.0 D.

    The excluded span is the SAME on both sides by construction:
    `half_span` is half the equivalence's L_body, which for EA-ST and EA-SB
    IS the connector span the rig measured between, and for GD-TP (bare or
    in a shroud) is the thick body. An element is inside when its midpoint
    is, so the first element outboard of a connector counts.
    """
    ends = rg._ends(prob0)
    best, best_x = 0.0, None
    for pos in kept:
        for (idx, _s, m) in getattr(pos.result, 'moments', ()):
            if idx not in ends:
                continue
            lo, hi = ends[idx]
            if hi + pos.shift >= zone_s_max:
                continue
            x = (s_centre - 0.5 * (lo + hi)) - centre_x
            if abs(x) < half_span - 1e-9:
                continue
            if abs(m) > best:
                best, best_x = abs(m), x / D
    return best, best_x


def measure(positions, problems, scene, L_comp, centre_x, half_span):
    """Peak strain and peak moment over the pipeline line, located.

    Positions that did not converge, or that miss vertical equilibrium by
    more than EQUIL_TOL, are excluded -- on BOTH sides, by the same rule.
    """
    kept, resid = [], []
    for pos, prob in zip(positions, problems):
        if prob is None or not pos.converged:
            continue
        r = ss._equil_resid(prob, pos.result, scene)
        if not (r > EQUIL_TOL):          # NaN (nothing to balance) is kept
            kept.append(pos)
            if r == r:
                resid.append(r)
    if not kept:
        raise ValueError('no converged, balanced position in this passage')
    prob0 = next(p for p in problems if p is not None)
    zone_s_max, _ = rp.zone(scene)
    s_centre = sweep.start_centre(scene, L_comp)
    loc = rg.located_peaks(kept, prob0, body_owner=None, s_centre=s_centre,
                           OD=D, zone_s_max=zone_s_max, centre_x=centre_x,
                           x_window=None)['P']
    done = sweep.completion(positions, L_comp, clear_before=1.0,
                            clear_after=1.0)
    m_out, m_out_x = _moment_outside(kept, prob0, s_centre, centre_x,
                                     zone_s_max, half_span)
    return dict(peak_strain_pct=100.0 * loc['peak_strain'],
                strain_x_OD=loc['strain_x_OD'],
                # THE moment compared: pipeline, outside the stiffened span
                pipe_moment_out_kNm=m_out / 1e3,
                pipe_moment_out_x_OD=m_out_x,
                # kept for the record -- whole line, body included
                line_moment_kNm=loc['peak_moment'] / 1e3,
                line_moment_x_OD=loc['moment_x_OD'],
                n_positions=len(positions),
                n_converged=sum(1 for p in positions if p.converged),
                n_kept=len(kept), complete=bool(done.complete),
                equil_resid_max=max(resid) if resid else None)


def run_actual(c, ils, half_span):
    sc, L_comp, _recs, _junc, probs, positions, _done = slide.passage(
        arch_id='none', ils=ils, R=_num(c['R_m']),
        spacing=_num(c['spacing_m']), tension_mt=_num(c['tension_mt']),
        step=_num(c['step_OD']) * D, verbose=False,
        emit_unenforced_conn_types=frozenset({'S'}))
    return measure(positions, probs, sc, L_comp, 0.0, half_span)


def run_simple(c, sm, half_span):
    r = ss._sweep(sm, R=_num(c['R_m']), spacing=_num(c['spacing_m']),
                  tension_mt=_num(c['tension_mt']),
                  step_OD=_num(c['step_OD']), mesh_OD=_num(c['mesh_OD']),
                  OD=D, equil_tol=math.inf)
    # `_sweep`'s own filter is switched OFF (inf) so that BOTH sides are
    # filtered by `measure`, by one rule, rather than this side twice.
    pos = r['positions']
    L = sm.extent[1] - sm.extent[0]
    return measure(pos, [p.problem for p in pos], r['scene'], L,
                   sm.centre_x, half_span)


# ---------------------------------------------------------------------------
# the pair
# ---------------------------------------------------------------------------

def run_pair(c):
    row = dict(case_id=c['case_id'], family=c['family'],
               geometry=c['geometry'], lay=c['lay'], R_m=_num(c['R_m']),
               tension_mt=_num(c['tension_mt']),
               connection_system=c['connection_system'] or None,
               status='failed', error=None)
    t0 = time.time()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            ils = build_actual(c)
            sm, eq = reduce(c, ils)
            row['equivalence'] = eq
            half = 0.5 * eq['L_body_m']
            row['excluded_half_span_OD'] = half / D
            t1 = time.time()
            row['actual'] = run_actual(c, ils, half)
            row['seconds_actual'] = round(time.time() - t1, 1)
            t2 = time.time()
            row['simple'] = run_simple(c, sm, half)
            row['seconds_simple'] = round(time.time() - t2, 1)
        a, s = row['actual'], row['simple']
        row['delta_strain_pct'] = 100.0 * (s['peak_strain_pct']
                                           / a['peak_strain_pct'] - 1.0)
        row['delta_moment_pct'] = 100.0 * (s['pipe_moment_out_kNm']
                                           / a['pipe_moment_out_kNm'] - 1.0)
        row['delta_line_moment_pct'] = 100.0 * (s['line_moment_kNm']
                                                / a['line_moment_kNm'] - 1.0)
        row['status'] = ('ok' if a['complete'] and s['complete']
                         else 'partial')
    except KeyboardInterrupt:
        raise
    except BaseException as ex:          # noqa: BLE001 -- a row, not a crash
        row['error'] = f'{type(ex).__name__}: {ex}'
        row['trace'] = traceback.format_exc()[-800:]
    row['seconds'] = round(time.time() - t0, 1)
    return row


def done_ids(path):
    if not path.exists():
        return set()
    return {json.loads(l)['case_id'] for l in open(path) if l.strip()}


def main() -> int:
    argv = sys.argv[1:]
    known = {'--trial', '--all', '--case', '--shard', '--out'}
    bad = [a for a in argv if a.startswith('--') and a not in known]
    if bad:
        raise SystemExit(f'unknown option(s): {bad}; known {sorted(known)}')

    def opt(flag):
        return [argv[i + 1] for i, a in enumerate(argv) if a == flag]

    cases = load_cases()
    if '--trial' in argv:
        ids = list(TRIAL)
    elif '--all' in argv:
        ids = list(cases)
    else:
        ids = opt('--case')
    if not ids:
        raise SystemExit('nothing selected: --trial, --all or --case ID')
    missing = [i for i in ids if i not in cases]
    if missing:
        raise SystemExit(f'not in {CASES_CSV.name}: {missing}')
    if opt('--shard'):
        k, n = (int(x) for x in opt('--shard')[0].split('/'))
        ids = [x for j, x in enumerate(ids) if j % n == k]

    out = Path(opt('--out')[0]) if opt('--out') else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    have = done_ids(out)
    todo = [i for i in ids if i not in have]
    print(f'{out.name}: {len(ids)} selected, {len(ids) - len(todo)} done, '
          f'{len(todo)} to run', flush=True)
    for k, cid in enumerate(todo, 1):
        row = run_pair(cases[cid])
        with open(out, 'a') as fh:
            fh.write(json.dumps(row) + '\n')
        if row['status'] == 'failed':
            print(f'  [{k}/{len(todo)}] {cid:7s} FAILED  {row["error"]}',
                  flush=True)
            continue
        a, s = row['actual'], row['simple']
        print(f'  [{k}/{len(todo)}] {cid:7s} {row["status"]:7s} '
              f'strain {a["peak_strain_pct"]:.4f} -> '
              f'{s["peak_strain_pct"]:.4f}% ({row["delta_strain_pct"]:+.1f}%)'
              f'  pipe moment outside {a["pipe_moment_out_kNm"]:.0f} -> '
              f'{s["pipe_moment_out_kNm"]:.0f} kN.m '
              f'({row["delta_moment_pct"]:+.1f}%)  {row["seconds"]:.0f}s',
              flush=True)
    return 0


if __name__ == '__main__':
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    sys.exit(main())
