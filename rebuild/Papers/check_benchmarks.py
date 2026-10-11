#!/usr/bin/env python3
"""check_benchmarks.py -- re-derive every delta in data/benchmarks.csv.

WHY THIS FILE EXISTS. `data/benchmarks.csv` is a TRANSCRIPTION of the
comparison tables in `docs/validation/VALIDATION_v3.0_2026-10-06.md`, and a
transcription is the one step in the figure chain that no test covers: the
ledger is prose, the figures read the CSV, and a digit lost between them
would travel into the paper looking exactly like a result. So the CSV carries
BOTH the two values and the ledger's own stated delta, and this script
recomputes the delta from the values and compares.

A mismatch means one of three things and the script does not guess which:
the transcription is wrong, the ledger's arithmetic is wrong, or the
published value is rounded hard enough that the delta cannot be recovered
from it (0.46% against 0.5468% is +18.9% exactly, but a published 1.20%
could be anything from 1.195 to 1.205 and moves the delta by a quarter
point). The tolerance below is set to let the third case through and catch
the first two; every row that uses it is listed, not hidden.

    python3 rebuild/Papers/check_benchmarks.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# A published value rounded to 2 significant decimals can hide +-0.005, which
# on the smallest strain in the set (0.13%) is +-3.8% of itself. The delta is
# therefore allowed to move by this much before it is called an error.
TOL_PTS = 0.7


def rows(path=None):
    with open(path or HERE / 'data' / 'benchmarks.csv', newline='') as fh:
        return list(csv.DictReader(fh))


def _f(v):
    return None if v in ('', None) else float(v)


def check(rs):
    bad, loose = [], []
    for r in rs:
        for kind, pub, our, stated in (
                ('strain', _f(r['pub_strain_pct']), _f(r['our_strain_pct']),
                 _f(r['ledger_d_strain_pct'])),
                ('bm', _f(r['pub_bm_knm']), _f(r['our_bm_knm']),
                 _f(r['ledger_d_bm_pct']))):
            if pub is None or our is None or stated is None:
                # A blank delta beside two present values is a transcription
                # gap, not a missing comparison -- say so.
                if pub is not None and our is not None:
                    loose.append((r['case_id'], kind, 'two values, no delta'))
                continue
            got = 100.0 * (our - pub) / pub
            off = abs(got - stated)
            if off > TOL_PTS:
                bad.append((r['table'], r['case_id'], kind, pub, our,
                            stated, got, off))
            elif off > 0.05:
                loose.append((r['case_id'], kind,
                              f'{stated:+.1f} vs {got:+.2f} recomputed'))
    return bad, loose


def main() -> int:
    rs = rows()
    bad, loose = check(rs)
    n_s = sum(1 for r in rs if r['ledger_d_strain_pct'])
    n_b = sum(1 for r in rs if r['ledger_d_bm_pct'])
    print(f'{len(rs)} rows, {n_s} strain deltas and {n_b} moment deltas '
          f'recomputed from the two values they compare')
    for c, k, why in loose:
        print(f'  rounding  {c:12s} {k:6s} {why}')
    if bad:
        print(f'\n*** {len(bad)} DELTA(S) DO NOT RECOMPUTE ***')
        for t, c, k, pub, our, stated, got, off in bad:
            print(f'  {t:14s} {c:12s} {k:6s} {pub} -> {our}: ledger says '
                  f'{stated:+.1f}%, values give {got:+.2f}% ({off:.2f} pts)')
        return 1
    print(f'\nall {n_s + n_b} deltas reproduce from their own two values '
          f'within {TOL_PTS} points')
    return 0


if __name__ == '__main__':
    sys.exit(main())
