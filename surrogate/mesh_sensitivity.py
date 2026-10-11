#!/usr/bin/env python3
"""mesh_sensitivity.py -- what is the dataset's absolute mesh worth?

    python3 surrogate/mesh_sensitivity.py [--out FILE]

THE QUESTION. `plain_runs_v4.jsonl` was produced at the library's default
element length, which is `config.OD_MULTIPLE * config.OD_PIPE_DEF` -- two
times the DEFAULT 16 in diameter, a fixed 0.8128 m for every pipe, NOT two
times the diameter of the case being built. So mesh refinement relative to
the pipe runs from 4.8 x OD at NPS 6 to 1.0 x OD at NPS 32, a factor of 4.8
across an axis that is also a feature, and `n_elems_SR2` correlates with OD
at rho +0.954. This measures what that costs the targets.

NOT A CORRECTION. The default stays: every validated Sec. 1 number was
produced on it and block A4 reproduced all nine anchors to four decimals on
it. The point is to put a number on a known systematic, not to change it.

THE LADDER is per-diameter, so each pipe is refined against its OWN OD:

    2 x OD, 1 x OD, 0.5 x OD, plus the dataset's own 0.8128 m

At NPS 6 the default is 4.8 x OD, coarser than every rung; at NPS 32 it is
1.0 x OD and lands on the middle rung, which is why the two ends are the
ones worth measuring.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
for p in (REPO / 'rebuild', REPO, REPO / 'tools'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import config                                               # noqa: E402
from slay.report import passage as rp                        # noqa: E402

import slide                                                 # noqa: E402

TARGETS = ('SR1', 'SR2', 'SR3')
DEFAULT_LEN = config.OD_MULTIPLE * config.OD_PIPE_DEF        # 0.8128 m
SPACING_VR, N_VR = 9.0, 5

# The two ends of the OD axis, at two (R, spacing, tension) points each: one
# at the design centre and one in the harder corner.
SECTIONS = ((6, 0.1683, 0.01097, '80/XS'),       # D/t 15.3, converges at 240
            (32, 0.8128, 0.01748, '40'))         # D/t 46.5
POINTS = ((115.0, 8.0, 120.0), (85.0, 12.0, 180.0))
RUNGS = (2.0, 1.0, 0.5)                          # multiples of the case's OD


def n_sr_for(spacing):
    import math
    return max(6, math.ceil(40.0 / spacing))


def one(OD, t_wall, R, spacing, T, target_len):
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        sc, _L, _recs, _j, _probs, pos, done = slide.passage(
            arch_id='none', R=R, spacing=spacing, tension_mt=T, OD=OD,
            t_wall=t_wall, step=2 * OD, clear_after=5 * OD, mode='A',
            verbose=False, n_sr=n_sr_for(spacing), n_vr=N_VR,
            spacing_vr=SPACING_VR, target_len=target_len)
    ok = [p for p in pos if p.converged]
    half = rp.station_window(sc, OD)
    best = {n: {} for n in TARGETS}
    for p in ok:
        for n, (e, m, _ea, _ka, ne) in rp.station_values(
                p, sc, half, TARGETS).items():
            b = best[n]
            if 'eps' not in b or e > b['eps']:
                b.update(eps=e, n_elems=ne)
            if m == m and ('M' not in b or m > b['M']):
                b['M'] = m
    return dict(target_len=target_len, n_pos=len(pos), n_ok=len(ok),
                complete=bool(done.complete), seconds=round(time.time() - t0, 1),
                window_half_m=half,
                **{f'eps_{n}': best[n].get('eps') for n in TARGETS},
                **{f'M_{n}': best[n].get('M') for n in TARGETS},
                **{f'n_elems_{n}': best[n].get('n_elems') for n in TARGETS})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path,
                    default=HERE / 'mesh_sensitivity_v4.jsonl')
    a = ap.parse_args()
    rows = []
    with a.out.open('w') as fh:
        for nps, OD, t_wall, sch in SECTIONS:
            lens = sorted({round(m * OD, 6) for m in RUNGS} | {DEFAULT_LEN})
            for R, spacing, T in POINTS:
                for L in lens:
                    r = one(OD, t_wall, R, spacing, T, L)
                    r.update(NPS=nps, schedule=sch, OD=OD, t_wall=t_wall,
                             R=R, spacing=spacing, tension_mt=T,
                             len_over_OD=round(L / OD, 4),
                             is_dataset_default=abs(L - DEFAULT_LEN) < 1e-9)
                    rows.append(r)
                    fh.write(json.dumps(r) + '\n')
                    fh.flush()
                    e = r['eps_SR2']
                    print(f'NPS{nps:3d} R{R:5.0f} sp{spacing:4.1f} T{T:4.0f}  '
                          f'len {L:.4f} m ({L/OD:5.2f} x OD)'
                          f'{"  <-- dataset" if r["is_dataset_default"] else "":14s}'
                          f'  SR2 {"--" if e is None else f"{100*e:7.4f}%"}  '
                          f'n_el {r["n_elems_SR2"]}  {r["seconds"]:6.1f}s',
                          flush=True)
    print(f'\n{len(rows)} runs -> {a.out.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
