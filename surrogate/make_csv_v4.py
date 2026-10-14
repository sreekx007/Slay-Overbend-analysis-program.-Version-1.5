#!/usr/bin/env python3
"""make_csv_v4.py -- the v4 CSV, generated FROM the results document.

    python3 surrogate/make_csv_v4.py

THE DOCUMENT IS THE CONTRACT. Section 12 of
`RESULTS_plain_surrogate_v4.md` names every column; this script parses it and
emits exactly that, carrying no column list of its own. Two lists drift, and
then the document is a story about a table nobody produced from it (L122).

It refuses rather than guesses: a name in the document that no row carries,
a key in `plain_runs_v4.jsonl` the document does not name, or a computed
column the document asks for that is not implemented here, each stops the
CSV being written.

STRAIN IS EMITTED AS PERCENT. The raw file stores strain as a FRACTION --
0.0004 is 0.04%. Every strain column is multiplied by 100 and suffixed
`_pct`, so the CSV is percent throughout. `kappa_*` is NOT a strain (it is
1/m) and is left alone; `ref_strain_pct` is already percent and keeps its
name. That trap has cost this project three separate corrections and it does
not get to reach a model fit.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MD = HERE / 'RESULTS_plain_surrogate_v4.md'
JSONL = HERE / 'plain_runs_v4.jsonl'
# EACH RE-MESHED BLOCK GETS A NEW FILE, NOT AN OVERWRITE. v4.1 re-ran the
# NPS 6 block at a 2 x OD mesh after Section 7 measured what the library
# default was costing it, and v4.2 does the same for NPS 10, the section
# that was left flagged rather than re-run. Each file therefore disagrees
# with the one before it on exactly 300 of its 1518 rows. Writing over the
# earlier file would leave every statement already made about those rows
# pointing at numbers that no longer exist; the earlier files stay, v4
# reproducible from `archive_meshdefault_v4.jsonl`, and each is marked
# superseded in the document.
CSV_OUT = HERE / 'plain_dataset_v4.2.csv'
SCHEMA_OUT = HERE / 'plain_dataset_v4.2.csv.schema.json'
SECTION = '## 12. Columns, for the CSV step'

# Fractions in the raw file that are STRAINS and become percent. `kappa_*`
# is deliberately absent: a curvature in 1/m is not a strain, and scaling it
# by 100 would be a unit error dressed as a convention.
TO_PCT = ('eps_total_SR1', 'eps_total_SR2', 'eps_total_SR3',
          'eps_membrane_SR1', 'eps_membrane_SR2', 'eps_membrane_SR3',
          'eps_pure_bend', 'eps_axial_nominal', 'eps_yield',
          'peak_strain', 'start_strain')

MESH_SUSPECT_AT = 2.5        # elem/OD above which the section under-reads
TABLE_TOP_PCT = 5.43         # j2 hardening curve ends here, in PERCENT


def _section(text: str, head: str) -> str:
    i = text.find(head)
    if i == -1:
        raise SystemExit(f'no section "{head}" in {MD.name}: the CSV is '
                         f'generated from it, so there is nothing to '
                         f'generate from.')
    j = text.find('\n## ', i + len(head))
    return text[i:j if j != -1 else len(text)]


def contract(md_text: str):
    """`(raw column order, {group: [names]}, {computed: definition})`."""
    sec = _section(md_text, SECTION)
    groups, order, computed = {}, [], {}
    for line in sec.splitlines():
        if not line.startswith('|') or set(line) <= set('|- '):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if cells[0] in ('group', 'column'):
            continue
        if len(cells) == 3:                        # the computed table
            computed[re.sub(r'`|\*\*', '', cells[0])] = cells[1]
            continue
        names = re.findall(r'`([A-Za-z_]\w*)`', cells[1])
        groups[re.sub(r'\*\*', '', cells[0])] = names
        order += names
    if not order:
        raise SystemExit(f'no column table found under "{SECTION}"')
    dupes = sorted({n for n in order if order.count(n) > 1})
    if dupes:
        raise SystemExit(f'the document names these columns twice: {dupes}')
    return order, groups, computed


# ---------------------------------------------------------------------------
# the computed columns
# ---------------------------------------------------------------------------

def _elem_over_OD(r):
    """Mesh element length relative to the pipe it meshes.

    READ FROM THE ROW, not from a constant. Through v4 this divided a
    hard-coded 0.8128 m, which was true of every row then and is false of
    300 of them now: the NPS 6 block was re-run at 2 x OD. A constant that
    was right when it was written is exactly the kind that goes on being
    read long after the run it described, so the mesh each case actually
    used is carried on the case and the column is derived from it. In v4.2
    it is 2.00 at NPS 6, 10 and 16, 1.33 at NPS 24 and 1.00 at NPS 32 --
    every factorial row at or finer than 2 x its own diameter, which is
    the first version of this dataset for which that is true."""
    if r.get('target_len_m') is None:
        raise SystemExit(f'{r["case_id"]} carries no target_len_m: the mesh '
                         f'it ran at is unknown, and a guessed element '
                         f'length would be indistinguishable in the CSV '
                         f'from a measured one')
    return r['target_len_m'] / r['OD']


def _mesh_suspect(r):
    """True where the mesh is coarser than 2.5 x the pipe's own diameter.

    In v4 that was NPS 6 and NPS 10; in v4.1, NPS 10 alone. In v4.2 NO
    FACTORIAL ROW IS SUSPECT. What the flag still catches is block A, which
    deliberately keeps the library's own call -- the ledger's numbers came
    from it -- so the four anchors on 168.3 mm pipe sit at 4.83 x OD and
    are flagged. An anchor is a gate, not training data, and the flag says
    so rather than being special-cased away."""
    return _elem_over_OD(r) > MESH_SUSPECT_AT


def _over_table(r):
    """Worst target strain past the end of `j2`'s hardening curve.

    Section 9: three rows. They converged, but the stress they carry is
    extrapolated material, so they are flagged rather than deleted."""
    v = [r.get(f'eps_total_{n}') for n in ('SR1', 'SR2', 'SR3')]
    v = [x for x in v if x is not None]
    return (max(v) * 100.0 > TABLE_TOP_PCT) if v else None


COMPUTED = {'elem_over_OD': _elem_over_OD,
            'mesh_suspect': _mesh_suspect,
            'over_table': _over_table}


# ---------------------------------------------------------------------------

UNITS = {
    'R': ('m', 'length'), 'spacing': ('m', 'length'),
    'spacing_vr': ('m', 'length'), 'OD': ('m', 'length'),
    't_wall': ('m', 'length'), 'tension_mt': ('MT', 'force'),
    'window_half_m': ('m', 'length'), 'arc_stinger': ('m', 'length'),
    'curvature': ('1/m', 'curvature'), 'pitch_angle': ('rad', 'angle'),
    'theta_stinger': ('rad', 'angle'), 'D_over_t': ('-', 'ratio'),
    'I': ('m4', 'second moment'), 'A': ('m2', 'area'),
    'EI': ('N.m2', 'bending stiffness'), 'EA': ('N', 'axial stiffness'),
    'w_per_m': ('N/m', 'weight per length'),
    'sag_over_OD': ('-', 'ratio'), 'spacing_over_OD': ('-', 'ratio'),
    'sigma_axial': ('Pa', 'stress'), 'axial_over_yield': ('-', 'ratio'),
    'bend_over_yield': ('-', 'ratio'),
    'M_SR1': ('N.m', 'bending moment'), 'M_SR2': ('N.m', 'bending moment'),
    'M_SR3': ('N.m', 'bending moment'),
    'react_SR1': ('N', 'force'), 'react_SR2': ('N', 'force'),
    'react_SR3': ('N', 'force'), 'peak_moment': ('N.m', 'bending moment'),
    'kappa_SR1': ('1/m', 'curvature'), 'kappa_SR2': ('1/m', 'curvature'),
    'kappa_SR3': ('1/m', 'curvature'),
    'ref_strain_pct': ('%', 'strain (PERCENT)'),
    'elem_over_OD': ('-', 'ratio'), 'seconds': ('s', 'time'),
    'equil_resid_frac': ('-', 'fraction of applied load'),
}
ABOUT = {
    'eps_total_SR2_pct': 'the primary target. PERCENT. Total strain -- '
                         'membrane AND bending -- enveloped over the passage.',
    'elem_over_OD': 'mesh element / OD, from the row\'s own '
                    'target_len_m. 2.00 at NPS 6, 10 and 16, 1.33 at '
                    'NPS 24, 1.00 at NPS 32: every factorial row is now at '
                    'or finer than 2 x its own diameter. Results section 7 '
                    'measured what the coarser mesh cost.',
    'mesh_suspect': 'False for every factorial row in v4.2. True only for '
                    'the four block-A anchors on 168.3 mm pipe, which keep '
                    'the library call the ledger was produced by.',
    'over_table': 'worst target strain past the end of the j2 hardening '
                  'curve (5.43%). True for 3 rows; extrapolated material.',
    'react_SR1': 'push positive. 0.0 is a MEASURED zero -- SR1 lifts off in '
                 '541 of 1493 rows; read active_SR1 beside it.',
    'ref_strain_pct': 'the validation-ledger value for a block-A anchor, in '
                      'PERCENT. Empty for every non-anchor row.',
    'status': "'ok', or 'failed' with a reason in `error`. The 25 failures "
              'are all NPS 6 Sch 40 at 240 MT, 1.82 x membrane yield.',
    'equil_resid_frac': 'vertical equilibrium residual over slots and the '
                        'fixed anchor. Median 0.00046; 3 rows above 0.02.',
    'block': 'A4 anchors at the ledger 4xOD travel, A5 the same nine at '
             '5xOD, F the 1500-case factorial.',
}


def out_name(n):
    return f'{n}_pct' if n in TO_PCT else n


def fmt(v):
    if v is None:
        return ''
    if isinstance(v, bool):
        return 'True' if v else 'False'
    if isinstance(v, float):
        return '' if math.isnan(v) else repr(v)
    return str(v)


def main() -> int:
    order, groups, computed = contract(MD.read_text())
    rows = [json.loads(l) for l in JSONL.read_text().splitlines() if l.strip()]
    if not rows:
        raise SystemExit(f'{JSONL.name} is empty')
    if set(computed) != set(COMPUTED):
        raise SystemExit(
            f'the document asks for computed columns {sorted(computed)} and '
            f'this script implements {sorted(COMPUTED)}; the CSV is not '
            f'written')

    have = set()
    for r in rows:
        have |= set(r)
    missing = sorted(set(order) - have)
    extra = sorted(have - set(order))
    if missing:
        raise SystemExit(f'the document names columns no row carries: {missing}')
    if extra:
        raise SystemExit(f'the run wrote columns the document does not name, '
                         f'and a column is not dropped silently: {extra}')

    header = [out_name(n) for n in order] + list(COMPUTED)
    with CSV_OUT.open('w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in rows:
            line = []
            for n in order:
                v = r.get(n)
                if n in TO_PCT and isinstance(v, (int, float)) \
                        and not isinstance(v, bool):
                    v = v * 100.0
                line.append(fmt(v))
            line += [fmt(f(r)) for f in COMPUTED.values()]
            w.writerow(line)

    by_group = {n: g for g, names in groups.items() for n in names}
    fields = []
    for n in order:
        nm = out_name(n)
        unit, qty = UNITS.get(n, ('-', 'name'))
        if n in TO_PCT:
            unit, qty = '%', 'strain (PERCENT)'
        vals = [r.get(n) for r in rows if r.get(n) is not None]
        dt = ('bool' if vals and isinstance(vals[0], bool) else
              'int' if vals and isinstance(vals[0], int) else
              'float' if vals and isinstance(vals[0], float) else 'str')
        fields.append(dict(name=nm, raw_name=n, dtype=dt, unit=unit,
                           quantity=qty, group=by_group.get(n, '?'),
                           source='run', converted=(n in TO_PCT),
                           about=ABOUT.get(nm)))
    for n, d in computed.items():
        fields.append(dict(name=n, raw_name=None, dtype='float', unit=
                           UNITS.get(n, ('-', 'flag'))[0], quantity=
                           UNITS.get(n, ('-', 'flag'))[1], group='computed',
                           source='computed', definition=d,
                           about=ABOUT.get(n)))
    SCHEMA_OUT.write_text(json.dumps(dict(
        schema_version=rows[0]['schema_version'], generated_from=MD.name,
        raw=JSONL.name, n_rows=len(rows), n_columns=len(header),
        strain_units='percent -- every eps_* column is x100 from the raw '
                     'fraction and suffixed _pct',
        fields=fields), indent=1) + '\n')

    ok = sum(1 for r in rows if r['status'] == 'ok')
    sus = sum(1 for r in rows if _mesh_suspect(r))
    print(f'{CSV_OUT.name}: {len(rows)} rows x {len(header)} columns')
    print(f'  {ok} ok, {len(rows)-ok} failed')
    print(f'  strain columns in PERCENT, suffixed _pct: {len(TO_PCT)}')
    print(f'  mesh_suspect (elem/OD > 2.5): {sus} rows')
    print(f'  over_table: {sum(1 for r in rows if _over_table(r))} rows')
    print(f'{SCHEMA_OUT.name}: {len(fields)} field descriptions')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
