#!/usr/bin/env python3
"""study_easb_simple.py -- EA-SB against its GD-Simple stand-in.

    python3 tools/study_easb_simple.py [--spacing 9] [--step-OD 1]

Re-runs the reduction the 8 Oct 2026 study did by hand
(`docs/simple/RESULTS_EASB_F2_2026-10-08.txt`), as a tool, because the
DETAIL side of that comparison has since changed: item 29 / L135 moved the
roller load off the pipe and onto the structure, and EA-SB's X_c went from
1.222 / 2.053 / 1.447% to 2.014 / 2.224 / 2.251%. The 8 Oct deltas of
+10.2 / +6.5 / +8.4% were measured against the old detail and say nothing
about the new.

WHY THIS FAMILY NEEDS A RIG AND THE THICK PIPE DOES NOT. A GD-TP carries
its stiffness in the pipe wall, so `simplify.equivalent` reads EI straight
off `section_at`. An EA-SB carries it in a FRAME tied to the pipe at two
connectors, and `section_at` returns plain pipeline everywhere along it --
there is nothing to read, so `equivalent` REFUSES it by name and the
stiffness is measured instead: pure bending between the two pipeline-side
connector nodes, gravity off, no tension, linear elastic, EI = M L / dtheta
in closed form.

THE RIG IS UNAFFECTED BY ITEM 29 and that is worth stating rather than
assuming. It applies moments at the connector nodes directly; no roller
touches anything in it, so the load path that changed cannot enter. If the
measured EI comes back as the 8 Oct values -- 4.183, 7.870 and 6.289 times
the pipe -- that is the check, and this tool prints the comparison.

THE SECOND MEASUREMENT is the lifted footprint, taken from the assembly's
own `contact_at` rather than from the component's declared dimensions: the
assembly is the single source for what a roller touches, and a shroud
reproduced from P_l1 and P_l2 would be the drawing rather than the body.

NOTHING HERE IS VALIDATION. Neither reference study defines a GD-Simple, so
there is no published counterpart and no delta against one. Every number is
internal: our own stand-in against our own detailed model.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for _p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import config                                                 # noqa: E402
import stiffness_rig as rig                                   # noqa: E402
import study_easb_cases as detail                             # noqa: E402
import study_simple as ss                                     # noqa: E402
from slay.define import simple as sp                          # noqa: E402

D = detail.D
N_SAMPLE = 2001
FLAT_TOL = 1.0e-4            # m; `regions.FLAT_TOL`, reused rather than
                             # a second number chosen for the same job

# The detail values these are compared against. Read from the ledger of
# record rather than recomputed here, so the comparison cannot quietly
# drift from the table the paper prints -- and carried with the date of
# the run that produced them, because that is what makes them checkable.
DETAIL_XC = {'F2 Case 1': 2.014, 'F2 Case 2': 2.224, 'F2 Case 3': 2.251}
DETAIL_WAS = {'F2 Case 1': 1.222, 'F2 Case 2': 2.053, 'F2 Case 3': 1.447}


def footprint(ils):
    """(V, L1, L2) in metres, measured off the assembly's contact surface.

    The flat is where the surface sits at its deepest to within `FLAT_TOL`;
    the tapers are the ramps either side of it, back to where the pipe's own
    wall takes the surface over. Sampled rather than read from P_l1/P_l2 --
    the assembly is the single source for what a roller touches.
    """
    lo, hi = ils.extent
    OD = ils.assembly.pipe.OD_pipe
    xs = [lo + (hi - lo) * i / (N_SAMPLE - 1) for i in range(N_SAMPLE)]
    ys = [ils.assembly.contact_at(x).y for x in xs]
    V = max(ys)
    flat = [x for x, y in zip(xs, ys) if y >= V - FLAT_TOL]
    lifted = [x for x, y in zip(xs, ys) if y > OD / 2.0 + FLAT_TOL]
    if not flat or not lifted:
        raise SystemExit('this layout lifts nothing; there is no shroud to '
                         'reproduce')
    L1 = max(flat) - min(flat)
    L2 = 0.5 * ((max(lifted) - min(lifted)) - L1)
    return V, L1, L2


def main() -> int:
    def arg(flag, cast, default):
        return cast(sys.argv[sys.argv.index(flag) + 1]) \
            if flag in sys.argv else default

    spacing = arg('--spacing', float, 9.0)
    step_OD = arg('--step-OD', float, 1.0)
    R, tension = 85.0, 100.0

    print(f'EA-SB F2 against its GD-Simple stand-in.  R = {R:.0f} m, '
          f'{spacing:.0f} m spacing, {tension:.0f} MT, step {step_OD:g} x OD')
    print('  *** NOT VALIDATION. No reference study defines a GD-Simple. '
          'The detail column is\n      OUR OWN model, after item 29 moved '
          'the roller load onto the structure.')
    print()
    print(f'{"case":12s}{"EI/EIp":>8s}{"E_eq":>8s}{"L_body":>8s}'
          f'{"V/D":>7s}{"L1/D":>7s}{"L2/D":>7s} | '
          f'{"Xb":>9s}{"Xe":>9s}{"peak":>9s}{"detail":>9s}{"delta":>8s}'
          f'{"  (8 Oct)":>10s}')

    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for name in ('F2 Case 1', 'F2 Case 2', 'F2 Case 3'):
            ils = detail.build(detail.CASES[name])
            m = rig.measure(ils, name)
            V, L1, L2 = footprint(ils)
            sm = sp.build(E=m['E_eq'], L_body=m['L'], V=V, L1=L1, L2=L2)
            r = ss._sweep(sm, R, spacing, tension, step_OD)
            xb, xe = r['peaks']['Xb'], r['peaks']['Xe']
            peak = max(p['peak_strain'] for p in (xb, xe) if p['measured'])
            det = DETAIL_XC[name]
            d_now = 100.0 * (100.0 * peak / det - 1.0)
            d_old = 100.0 * (100.0 * peak / DETAIL_WAS[name] - 1.0)
            print(f'{name:12s}{m["ratio"]:8.3f}{m["E_eq"] / 1e9:7.0f}G'
                  f'{m["L"]:8.3f}{V / D:7.3f}{L1 / D:7.3f}{L2 / D:7.3f} | '
                  f'{100 * xb["peak_strain"]:8.4f}%'
                  f'{100 * xe["peak_strain"]:8.4f}%'
                  f'{100 * peak:8.4f}%{det:8.3f}%{d_now:+7.1f}%'
                  f'{d_old:+9.1f}%')
            rows.append((name, m, peak, det, d_now, d_old))

    print()
    print('  delta    = the stand-in against the detailed model AS IT NOW IS')
    print('  (8 Oct)  = the same stand-in against the detail BEFORE item 29,')
    print('             which is the comparison the earlier study published')
    ds = [r[4] for r in rows]
    print(f'\n  mean {sum(ds) / len(ds):+.1f}%, band {min(ds):+.1f} to '
          f'{max(ds):+.1f} points, '
          f'{"one sign" if min(ds) * max(ds) > 0 else "BOTH SIGNS"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
