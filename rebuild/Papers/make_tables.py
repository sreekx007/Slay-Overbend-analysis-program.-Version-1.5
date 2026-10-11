#!/usr/bin/env python3
"""make_tables.py -- the paper's benchmark tables, from the same file the
figures read.

    python3 rebuild/Papers/make_tables.py > rebuild/Papers/tables.md

Tables 5, 6 and 7 of the paper are the detailed per-case comparisons. They
are GENERATED rather than typed, from `data/benchmarks.csv`, for the same
reason the figures are: a table and a figure that disagree about the same
case is the error this project is least able to detect by eye, and typing
the same fifty-seven rows twice is how that happens. `check_benchmarks.py`
has already re-derived every delta in that file from the two values it
compares, so what is printed here inherits that check.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows():
    with open(HERE / 'data' / 'benchmarks.csv', newline='') as fh:
        return list(csv.DictReader(fh))


def f(v, nd=4):
    return '—' if v in ('', None) else f'{float(v):.{nd}f}'


def d(v):
    return '—' if v in ('', None) else f'**{float(v):+.1f}%**'


def table(title, sel, cols):
    print(f'\n{title}\n')
    print('| ' + ' | '.join(c[0] for c in cols) + ' |')
    print('|' + '---|' * len(cols))
    for r in sel:
        print('| ' + ' | '.join(c[1](r) for c in cols) + ' |')


def main() -> int:
    rs = rows()

    def by(*t):
        return [r for r in rs if r['table'] in t]

    table('**Table 5 — Plain pipe, detailed comparison.** Reference Study 1 '
          'TABLE X (16 in, 120 MT) and TABLE XI (three diameters at R = 70 m, '
          'wall 21 mm). Bending moment is unpublished for both tables, so the '
          'rebuild moments are predictions.',
          by('X', 'XI'),
          [('Table', lambda r: r['table']),
           ('Case', lambda r: r['case_id']),
           ('R, m', lambda r: f(r['R_m'], 0)),
           ('T, MT', lambda r: f(r['tension_mt'], 0)),
           ('Published strain, %', lambda r: f(r['pub_strain_pct'], 3)),
           ('Rebuild, %', lambda r: f(r['our_strain_pct'])),
           ('Δ', lambda r: d(r['ledger_d_strain_pct'])),
           ('Rebuild moment, kN·m', lambda r: f(r['our_bm_knm'], 0))])

    table('**Table 6 — Thick-pipe components, detailed comparison.** '
          'Reference Study 1 TABLE XX/XXI (wall thickness, 2.5 D component), '
          'TABLE XXIII/XXIV (component length) and TABLE XXVI (two components '
          'at three spacings). Moment is read on the component body, which is '
          'where the published "peak moment" is reported.',
          by('XX-XXI', 'XXIII-XXIV', 'XXVI'),
          [('Table', lambda r: r['table']),
           ('Case', lambda r: r['case_id']),
           ('Varied', lambda r: f'{r["param_name"]} = '
                                f'{float(r["param_value"]):g}'),
           ('Published strain, %', lambda r: f(r['pub_strain_pct'], 3)),
           ('Rebuild, %', lambda r: f(r['our_strain_pct'])),
           ('Δ', lambda r: d(r['ledger_d_strain_pct'])),
           ('Published moment, kN·m', lambda r: f(r['pub_bm_knm'], 0)),
           ('Rebuild, kN·m', lambda r: f(r['our_bm_knm'], 1)),
           ('Δ', lambda r: d(r['ledger_d_bm_pct']))])

    table('**Table 7 — Shroud and shroud-plus-thick-pipe, detailed '
          'comparison.** Reference Study 1 TABLE XXXI/XXXIV (offset depth in '
          'three configurations), TABLE XXXII/XXXIII (deep-section and taper '
          'length) and TABLE XXXIX/XLI (a thick pipe inside the shroud). '
          'Strain is the X2 deep-section region except where the note says '
          'the peak fell elsewhere. **The source study publishes a bending '
          'moment only for TABLE XXXIX and XLI**; the rebuild moment is '
          'given for every case, as a prediction where there is nothing to '
          'compare it against.',
          by('XXXI-A', 'XXXI-B', 'XXXI-C', 'XXXII-XXXIII', 'XXXIX', 'XLI'),
          [('Table', lambda r: r['table']),
           ('Case', lambda r: r['case_id']),
           ('Varied', lambda r: f'{r["param_name"]} = '
                                f'{float(r["param_value"]):g}'),
           ('Published strain, %', lambda r: f(r['pub_strain_pct'], 3)),
           ('Rebuild, %', lambda r: f(r['our_strain_pct'])),
           ('Δ', lambda r: d(r['ledger_d_strain_pct'])),
           ('Published moment, kN·m', lambda r: f(r['pub_bm_knm'], 0)),
           ('Rebuild, kN·m', lambda r: f(r['our_bm_knm'], 1)),
           ('Δ', lambda r: d(r['ledger_d_bm_pct'])),
           ('Note', lambda r: r['note'] or '')])

    # The headline split, computed here so that the abstract and Section 6
    # cannot drift from the file.
    st = sorted(abs(float(r['ledger_d_strain_pct'])) for r in rs)
    bm = sorted(abs(float(r['ledger_d_bm_pct'])) for r in rs
                if r['ledger_d_bm_pct'])
    print(f'\n<!-- headline: {len(rs)} comparisons; strain median '
          f'{st[len(st) // 2]:.1f}%, {100 * sum(1 for x in st if x <= 10) / len(st):.0f}% '
          f'within 10%; moment n={len(bm)}, median {bm[len(bm) // 2]:.1f}%, '
          f'{100 * sum(1 for x in bm if x <= 10) / len(bm):.0f}% within '
          f'10% -->')
    return 0


if __name__ == '__main__':
    sys.exit(main())
