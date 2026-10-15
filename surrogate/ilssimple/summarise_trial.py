#!/usr/bin/env python3
"""summarise_trial.py -- read an ILS-SIMPLE run file and check it.

    python3 surrogate/ilssimple/summarise_trial.py [--in FILE.jsonl]

Prints the rows, then the checks a trial exists to answer. It asserts
nothing and exits 0 whatever it finds: the point is to SHOW what came back,
including the parts that are wrong, not to pass.

WHAT IT CHECKS, AND WHY EACH ONE IS HERE RATHER THAN ASSUMED:

  * `elem_over_OD` against 2.0. The first trial row was meshed at the
    FIXTURE's diameter -- 3.71 x OD on an 8 in pipe -- while recording
    2 x OD, and this column is what said so.
  * `C_n_elems` against 8. The mesh rule exists to make the located peak
    mean something; at the ruled density a body of any length to 10 D gets
    two elements, so a row with two is a row whose location has two places
    to be.
  * The window edge. A peak sitting ON the bound is a truncation and not a
    measurement, and the flag is the only way to tell it from an interior
    peak.
  * The control. Block A's whole content is that where nothing yields the
    body and the pipe read the SAME strain. It is checked against the
    measured peak and not against `bend_over_yield`, because pure bending
    is not what yields these cases -- tension and spacing are.
  * The strain-to-moment gap. It is a TARGET, and on the one case solved
    before this trial it was exactly zero in both regions, both peaks
    landing on the same element. A target that is always zero is not a
    target, so the count of non-zero gaps is the thing to watch.
  * Seconds against the design's own estimate, which is calibrated on two
    measured points and whose mesh term was measured on element counts
    rather than on time.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import propose_cases as design                               # noqa: E402


def load(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def main() -> int:
    src = HERE / (sys.argv[sys.argv.index('--in') + 1]
                  if '--in' in sys.argv else 'ilssimple_trial20.jsonl')
    rows = load(src)
    print(f'{src.name}: {len(rows)} rows\n')

    print(f'{"case":8s}{"blk":4s}{"set":4s}{"NPS":>4s}{"L_bdy":>6s}'
          f'{"L1":>6s}{"EI":>4s}{"R":>5s}{"T":>5s} {"status":<9s}'
          f'{"C %":>8s}{"C x/D":>7s}{"P %":>8s}{"P x/D":>8s}'
          f'{"gapC":>6s}{"nC":>3s}{"edge":>5s}{"s":>7s}')
    for r in rows:
        edge = ('P' if r.get('P_strain_at_edge') else '') + \
               ('C' if r.get('C_strain_at_edge') else '')
        f = lambda k, d='-': (f'{r[k]:.4f}' if isinstance(r.get(k), float)
                              else d)                        # noqa: E731
        print(f'{r["case_id"]:8s}{r["block"]:4s}{r["set"]:4s}'
              f'{r["NPS"]:>4d}{r["L_body_OD"]:>6g}'
              f'{(r["L1_OD"] if r["L1_OD"] else 0):>6g}'
              f'{r["EI_ratio"]:>4g}{r["R"]:>5.0f}{r["tension_mt"]:>5.0f} '
              f'{r["status"]:<9s}{f("C_strain_pct"):>8s}'
              f'{f("C_strain_x_OD"):>7s}{f("P_strain_pct"):>8s}'
              f'{f("P_strain_x_OD"):>8s}{f("C_strain_moment_gap_OD"):>6s}'
              f'{r.get("C_n_elems", 0):>3d}{edge:>5s}{r["seconds"]:>7.1f}')

    ok = [r for r in rows if r['status'] == 'ok']
    bad = [r for r in rows if r['status'] != 'ok']
    print(f'\n  {len(ok)} ok, {len(bad)} not ok')
    for r in bad:
        print(f'    {r["case_id"]}  {r["status"]}  {r["error"]}')

    def span(key, rs=None):
        v = [r[key] for r in (rs or ok) if isinstance(r.get(key), float)]
        return (min(v), max(v), statistics.median(v)) if v else (0, 0, 0)

    lo, hi, med = span('elem_over_OD')
    print(f'\n  elem_over_OD        {lo:.3f} to {hi:.3f}, median {med:.3f} '
          f'(ruled 2.0)'
          + ('' if abs(med - 2.0) < 0.05 else '   <-- NOT THE RULED MESH'))
    nel = [r['C_n_elems'] for r in ok]
    print(f'  C_n_elems           {min(nel)} to {max(nel)}'
          + ('' if min(nel) >= 8 else '   <-- BELOW THE MESH RULE')
          if nel else '')
    lo, hi, med = span('equil_resid_frac')
    print(f'  equil_resid_frac    max {hi:.2e}'
          + ('' if hi < 0.01 else '   <-- NOT IN EQUILIBRIUM'))

    n_edge = sum(1 for r in ok if r.get('P_strain_at_edge'))
    print(f'  P peak on the window edge   {n_edge} of {len(ok)}'
          + ('   <-- the bound, not the physics' if n_edge else ''))
    n_gap = sum(1 for r in ok
                if abs(r.get('C_strain_moment_gap_OD') or 0) > 1e-9
                or abs(r.get('P_strain_moment_gap_OD') or 0) > 1e-9)
    print(f'  strain/moment gap non-zero  {n_gap} of {len(ok)}'
          + ('   <-- a target that is always zero is not a target'
             if not n_gap else ''))

    ctrl = [r for r in ok if r['block'] == 'A']
    if ctrl:
        print(f'\n  CONTROL BLOCK, {len(ctrl)} row(s). Content: where nothing '
              f'yields, C == P.')
        for r in ctrl:
            c, p_, y = (r['C_strain_pct'], r['P_strain_pct'],
                        r['eps_yield_pct'])
            yielded = max(c, p_) > y
            print(f'    {r["case_id"]} NPS{r["NPS"]:>3} '
                  f'C {c:.4f}%  P {p_:.4f}%  yield {y:.4f}%  '
                  + ('YIELDED -- not a control at this tension'
                     if yielded else f'ratio {c / p_:.3f}'))

    secs = [r['seconds'] for r in ok]
    if secs:
        print(f'\n  seconds             {min(secs):.0f} to {max(secs):.0f}, '
              f'median {statistics.median(secs):.0f}, total '
              f'{sum(secs) / 60:.1f} min')
        pred = [design.seconds(r['footprint_OD'], r['set']) for r in ok]
        rat = [a / b for a, b in zip(secs, pred)]
        print(f'  measured / estimated {min(rat):.2f} to {max(rat):.2f}, '
              f'median {statistics.median(rat):.2f}')
        print(f'  campaign at this median ratio: '
              f'{295 * statistics.median(rat):.0f} core-hours '
              f'(design says 295)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
