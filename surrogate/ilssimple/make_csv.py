#!/usr/bin/env python3
"""make_csv.py -- the ILS-SIMPLE shard files, merged into one CSV.

    python3 surrogate/ilssimple/make_csv.py [--only-set S1] [--out NAME.csv]

Reads every `ilssimple_runs.shard*.jsonl`, orders the rows by `case_id`,
and writes them with the columns of `FEATURES_ilssimple.csv` in that file's
order. Also writes `<out>.schema.json` beside it.

THE FEATURE LIST IS THE COLUMN ORDER, not whatever order a row's keys
happen to be in. The runner builds each row from the feature list and
refuses one that does not match it, so the two cannot disagree -- but a CSV
written from `row.keys()` would still order columns by insertion, which
changes whenever the runner's code is edited. A reader diffing two vintages
of this dataset should see changed VALUES, not reshuffled columns.

DUPLICATES ARE AN ERROR, NOT A MERGE. Resume is by `case_id` across sibling
shard files, so the same case cannot legitimately appear twice; if it does,
two workers disagreed about what was already done and the dataset's
provenance is broken. Refused rather than silently de-duplicated, because
picking one of two rows for the same case is a choice nobody recorded.

FAILURES AND PARTIALS ARE KEPT. A refusal carries `status` and `error` and
no targets; a partial carries real targets measured over fewer positions.
Both say where the valid domain ends, which is the whole reason the runner
writes a row instead of raising. A consumer wanting only clean rows filters
on `status == 'ok'` -- and `surrogate/filter_dataset.py` is the worked
example of doing that with the filter recorded in the file.
"""

from __future__ import annotations

import csv
import glob
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent


def arg(flag, cast, default):
    return cast(sys.argv[sys.argv.index(flag) + 1]) \
        if flag in sys.argv else default


def feature_names() -> list:
    with open(HERE / 'FEATURES_ilssimple.csv') as fh:
        return [r['name'] for r in csv.DictReader(
            l for l in fh if not l.startswith('#'))]


def _reject_unknown_flags(known):
    """An unknown flag must FAIL, not be ignored.

    `arg()` scans argv for a name and returns a default when it is absent,
    which means a misspelled flag is silently a no-op. Measured 18 Oct
    2026: `--only S3` instead of `--only-set S3` produced a file named
    `ilssimple_dataset_S3.csv` containing all 7272 rows of every set. The
    file was wrong and its NAME said it was right, which is the worst
    combination a data file can have.
    """
    import sys as _sys
    bad = [a for a in _sys.argv[1:]
           if a.startswith('--') and a.split('=')[0] not in known]
    if bad:
        raise SystemExit(
            f'unknown option(s): {", ".join(bad)}\n'
            f'known: {", ".join(sorted(known))}\n'
            'Refusing rather than ignoring them: an ignored flag writes a '
            'file whose name promises a filter that was never applied.')


def main() -> int:
    _reject_unknown_flags({'--only-set', '--out'})
    only = arg('--only-set', str, None)
    names = feature_names()

    # THE SWEPT LEVEL, recovered from the design rather than inferred.
    # `D_over_t` in a row is the BUILT ratio OD / t_wall, which reads
    # 14.9997 because `propose_cases` rounds t_wall to 6 dp. That is the
    # honest geometry of the pipe that was solved, so it is not touched --
    # but a reader filtering on 15 needs the level, and the level lives in
    # the design, keyed by case_id. Not rounded to nearest: a rounding rule
    # would silently relabel a wall that really was different.
    sys.path.insert(0, str(HERE))
    import propose_cases as design                        # noqa: E402
    nominal = {c['case_id']: c['D_over_t'] for c in design.cases()[0]}

    rows, seen, src = [], {}, []
    for f in sorted(glob.glob(str(HERE / 'ilssimple_runs.shard*.jsonl'))):
        n = 0
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            cid = r['case_id']
            if cid in seen:
                raise SystemExit(
                    f'{cid} appears in both {seen[cid]} and {Path(f).name}. '
                    'Resume is by case_id across sibling shard files, so a '
                    'duplicate means two workers disagreed about what was '
                    'already done. Refused rather than de-duplicated: '
                    'choosing one of the two rows is a decision nobody '
                    'recorded.')
            seen[cid] = Path(f).name
            if only and r.get('set') != only:
                continue
            rows.append(r)
            n += 1
        src.append(f'{Path(f).name}:{n}')
    if not rows:
        raise SystemExit('no rows found')
    rows.sort(key=lambda r: r['case_id'])

    tag = f'_{only}' if only else ''
    out = HERE / arg('--out', str, f'ilssimple_dataset{tag}.csv')
    # FOUR VALUES NOW, not three. `Overstrained, >2%` is its own status
    # (item 37) and must not be counted as a refusal: a refusal is a case
    # the program could not solve, and an overstrained row is one it solved
    # far enough to know the answer is out of range.
    st = Counter('ok' if r['status'] == 'ok'
                 else ('partial' if r['status'].startswith('partial')
                       else ('overstrained'
                             if r['status'].startswith('Overstrained')
                             else 'failed')) for r in rows)
    # THE HEADER IS LINE 1. It used to be line 2, under a `#` provenance
    # banner, and that one line cost the user the whole dataset: a
    # spreadsheet takes the banner as the header, every real column name
    # drops a row, and the file reads as scrambled. The user went looking
    # for the peak strain and moment columns, could not find them, and
    # reported the targets missing when all twelve were present (item 34).
    #
    # The provenance has not been lost -- the sidecar `.schema.json` and the
    # legend below both carry it, and neither is parsed as data by anything.
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=names, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            row = {k: r.get(k) for k in names}
            row['D_over_t_nominal'] = nominal.get(r['case_id'])
            w.writerow(row)

    schema = {
        'dataset': out.name,
        'family': 'ILS-SIMPLE',
        'set': only or 'all',
        'rows': len(rows),
        'status_counts': dict(st),
        'columns': len(names),
        'merged_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'sources': src,
        'column_contract': 'FEATURES_ilssimple.csv',
        'targets': [n for n in names
                    if n.split('_')[0] in ('C', 'P', 'Pn')
                    or n in ('peak_strain_pct', 'peak_strain_on')],
        'notes': [
            'Refusals and partials are KEPT. A refusal has status=failed, '
            'an error, and no targets; a partial has real targets measured '
            'over fewer sweep positions. Filter on status == "ok" for clean '
            'rows.',
            'Locations (*_x_OD) are signed ILS-local x in diameters from '
            'the component centre, positive toward the vessel.',
            'P_* bounds the pipeline region at one roller bay (9 m, so '
            '41.6 D at 8 in and 15.0 D at 24 in); Pn_* bounds it at a fixed '
            '10 D. Both are carried; *_at_edge flags a peak sitting on the '
            'bound, which is the bound\'s location and not the physics\'.',
            'Moment peaks are each region\'s own maximum, not the moment at '
            'the strain peak.',
            'block A rows are NOT a valid control -- see RESULTS_S1.md.',
        ],
    }
    (out.parent / (out.name + '.schema.json')).write_text(
        json.dumps(schema, indent=2) + '\n')

    _legend(out, names, rows, st, src, only)


# ---------------------------------------------------------------------------
# the legend
# ---------------------------------------------------------------------------

DERIVED = (
    ('eps_pure_bend_pct', 'OD / (2 R), x 100',
     'strain from following the stinger arc alone, no rollers'),
    ('pitch_angle', 'spacing / R',
     'angle subtended by one roller bay, radians'),
    ('theta_stinger', '4 x spacing / R',
     'angle over the four stations the scene builds, radians'),
    ('sag_over_OD', 'w x spacing^4 / (384 x EI_pipe x OD)',
     'roller-to-roller sag in diameters; w is pipe weight per metre'),
    ('lift_over_sag', 'lift_OD / sag_over_OD',
     'is the shroud lift a perturbation on the sag or does it dominate'),
    ('span_over_footprint', 'L_body_OD / footprint_OD',
     'how much of what the roller touches is stiffened'),
    ('EI_pipe', 'E_steel x pi x (OD^4 - ID^4) / 64',
     "the pipe's own bending stiffness; the RATIO is "
     'EI_comp_by_EI_pipe'),
)


def _legend(out, names, rows, st, src, only):
    """A plain-English key to every column, written BESIDE the dataset.

    RULED 16 Oct 2026 (item 34): "Add a legend file explaining the meaning
    of columns." `FEATURES_ilssimple.csv` is the column CONTRACT and holds
    most of this text already, but it is ordered for the designer, it is
    not shipped with the data, and it describes the design rather than the
    file. This is the reader's key: one line per column, IN FILE ORDER, so
    a reader can count across a spreadsheet and land on the right row.

    It also carries the provenance that used to sit on line 1 of the CSV
    itself, and the formulas for the columns dropped on 16 Oct -- so
    dropping those columns did not drop the knowledge of how to get them
    back.
    """
    import csv as _csv
    with open(HERE / 'FEATURES_ilssimple.csv') as fh:
        meta = {r['name']: r for r in _csv.DictReader(
            l for l in fh if not l.startswith('#'))}
    path = out.parent / (out.stem + '_LEGEND.md')
    L = []
    L.append(f'# {out.name} -- what every column means\n')
    L.append(f'{len(rows)} rows, {len(names)} columns. '
             f'{st["ok"]} ok, {st["partial"]} partial, '
             f'{st["overstrained"]} overstrained, {st["failed"]} refused.')
    L.append(f'Merged {datetime.now(timezone.utc).isoformat(timespec="seconds")} '
             f'from {", ".join(src)}.\n')
    L.append('## How to read it\n')
    L.append('* The header is row 1. There is no banner line above it.')
    L.append('* **`status`** says what a row is, and the four values mean '
             'different things:\n'
             '  * `ok` -- solved, swept its whole travel, the peaks are peaks.\n'
             '  * `partial N/M` -- solved fewer positions than planned; the '
             'peaks are over what was swept.\n'
             '  * `Overstrained, >2%` -- the pipe went past 2% strain inside '
             'the window and the sweep was STOPPED there on purpose. **The '
             'peak in such a row is a LOWER BOUND, not the maximum** -- we '
             'stopped looking. Use these rows to predict WHETHER a '
             'configuration overstrains, not by how much.\n'
             '  * `failed` -- the program could not solve it. A defect or a '
             'state outside the material model, never a result.')
    L.append('* **Positions** (`*_x_OD`) are signed distances in pipe '
             'diameters from the CENTRE of the component, positive toward '
             'the vessel. The sign is the only thing saying which end, so '
             'do not take the absolute value.')
    L.append('* **Blank cells** are honest: a shroud-only baseline row '
             '(block B) has no component, so every `comp_*` column is '
             'empty; a refused row has no targets at all.')
    L.append('* `block` is **F** for a training case and **B** for a '
             'shroud-only baseline -- the lift with no stiffening.\n')
    L.append('## The columns, in file order\n')
    L.append('| # | column | unit | role | meaning |')
    L.append('|---|---|---|---|---|')
    for i, n in enumerate(names, 1):
        m = meta.get(n, {})
        unit = (m.get('unit') or '-').strip()
        note = (m.get('about') or '').strip()
        lev = (m.get('levels') or '').strip()
        if lev:
            note = f'**{lev}.** {note}' if note else f'**{lev}**'
        note = note.replace('|', '/').replace('\n', ' ')
        if len(note) > 400:
            note = note[:397] + '...'
        role = (m.get('role') or '-').strip()
        L.append(f'| {i} | `{n}` | {unit} | {role} | {note} |')
    L.append('\n## Columns that were dropped, and how to get them back\n')
    L.append('These were removed on 16 Oct 2026 because each is arithmetic '
             'on columns that remain. The formulas are kept here so the '
             'knowledge was not dropped with them.\n')
    L.append('| column | formula | what it meant |')
    L.append('|---|---|---|')
    for n, f, w in DERIVED:
        L.append(f'| `{n}` | `{f}` | {w} |')
    path.write_text('\n'.join(L) + '\n')
    print(f'  legend -> {path.name}')

    print(f'{out.name}: {len(rows)} rows x {len(names)} columns')
    print(f'  {dict(st)}')
    print(f'  from {", ".join(src)}')
    print(f'  schema: {out.name}.schema.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
