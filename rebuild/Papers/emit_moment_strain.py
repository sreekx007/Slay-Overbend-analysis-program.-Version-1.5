#!/usr/bin/env python3
"""emit_moment_strain.py -- how hard it is to compare a strain, measured.

    python3 rebuild/Papers/emit_moment_strain.py [--out FILE]

WHY THIS EXISTS. The benchmark campaign agrees far better on bending
moment than on peak strain, and the obvious reading -- that the strain
recovery is worse than the section forces -- is only half of it. The other
half is that past yield a strain is a far more sensitive quantity than the
moment that produced it: the section's moment-curvature curve flattens,
so a small difference in moment corresponds to a large difference in
strain. Two models that agree on moment to 2% can disagree on strain by
tens of percent without either being wrong about the mechanics.

That is an assertion about a material and a section, so it is COMPUTED
from the material the benchmarks were run with rather than argued. The
section is integrated fibre by fibre under the project's own `j2` curve
and the amplification

    A(eps) = (d eps / eps) / (d M / M)

is reported at each strain. A = 1 is elastic, where the two quantities
carry the same information; A = 10 means a 1% moment difference IS a 10%
strain difference.

Writes `data/moment_strain.csv`. Nothing here reads a solved result: it is
a property of the section and the material, which is the point.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'rebuild'))

from slay.data.materials import material                       # noqa: E402

OD, T_WALL = 0.4064, 0.021        # the 16 in section every benchmark uses
N_R, N_TH = 40, 720


def _sigma(mat, eps):
    """Uniaxial stress on the multilinear curve, monotonic loading.

    `yield_stress` is tabulated against PLASTIC strain, so the total
    strain a given stress corresponds to is `eps_p + sigma/E` and the
    inverse has to be solved. Bisection, because the curve is only given
    at points and a derivative would be a second approximation.
    """
    ps = np.asarray(mat.plastic_strain, float)
    ys = np.asarray(mat.yield_stress, float)
    arr = np.asarray(eps, float)
    shape = arr.shape
    e = np.abs(arr).ravel()                 # FLAT: the index below is flat
    out = np.where(e <= ys[0] / mat.E, mat.E * e, 0.0)
    idx = np.flatnonzero(e > ys[0] / mat.E)
    if idx.size:
        lo = np.full(idx.size, ys[0])
        hi = np.full(idx.size, ys[-1] * 1.5)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            too_low = np.interp(e[idx] - mid / mat.E, ps, ys) > mid
            lo = np.where(too_low, mid, lo)
            hi = np.where(too_low, hi, mid)
        out[idx] = 0.5 * (lo + hi)
    return np.sign(arr) * out.reshape(shape)


def section(OD=OD, t=T_WALL):
    r = np.linspace(OD / 2 - t, OD / 2, N_R)
    th = np.linspace(0.0, 2 * np.pi, N_TH, endpoint=False)
    R, TH = np.meshgrid(r, th, indexing='ij')
    dA = (r[1] - r[0]) * (th[1] - th[0]) * R
    return R * np.sin(TH), dA


def main() -> int:
    argv = sys.argv[1:]
    out = Path(argv[argv.index('--out') + 1]) if '--out' in argv else \
        Path(__file__).resolve().parent / 'data' / 'moment_strain.csv'
    mat = material('j2')
    Y, dA = section()
    r_o = OD / 2.0
    eps_y = mat.sigma_y0 / mat.E

    def moment(kappa):
        return float(np.sum(_sigma(mat, kappa * Y) * Y * dA))

    rows = []
    for pct in np.concatenate([np.linspace(0.02, 0.30, 29),
                               np.linspace(0.32, 3.00, 135)]):
        eps = pct / 100.0
        k = eps / r_o
        m0, m1 = moment(k), moment(k * 1.005)
        dm = (m1 - m0) / m0
        rows.append({'eps_pct': f'{pct:.4f}',
                     'eps_over_eps_yield': f'{eps / eps_y:.5f}',
                     'kappa': f'{k:.6f}',
                     'M_knm': f'{m0 / 1e3:.4f}',
                     'amplification': f'{0.005 / dm:.4f}'})
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f'{out.name}: {len(rows)} rows, {OD * 1e3:.1f} x {T_WALL * 1e3:.0f} '
          f'mm section on j2 (yield strain {100 * eps_y:.4f}%)')
    for want in (0.17, 0.25, 0.5, 1.0, 2.0, 2.5):
        r = min(rows, key=lambda q: abs(float(q['eps_pct']) - want))
        print(f'   eps {float(r["eps_pct"]):5.2f}%  '
              f'({float(r["eps_over_eps_yield"]):5.2f} x yield)  '
              f'M {float(r["M_knm"]):7.1f} kN.m   '
              f'amplification {float(r["amplification"]):5.1f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
