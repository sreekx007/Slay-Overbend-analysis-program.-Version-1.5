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


def main() -> int:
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
    st = Counter('ok' if r['status'] == 'ok'
                 else ('partial' if r['status'].startswith('partial')
                       else 'failed') for r in rows)
    with open(out, 'w', newline='') as fh:
        # The provenance travels WITH the file: a CSV whose own header
        # cannot say which shards it came from or how many rows are
        # refusals is indistinguishable from a short run.
        fh.write(f'# ILS-SIMPLE{" set " + only if only else ""} -- '
                 f'{len(rows)} rows, {st["ok"]} ok, {st["partial"]} partial, '
                 f'{st["failed"]} refused. '
                 f'Merged {datetime.now(timezone.utc).isoformat(timespec="seconds")} '
                 f'from {", ".join(src)}. Columns and their order are '
                 f'FEATURES_ilssimple.csv.\n')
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

    print(f'{out.name}: {len(rows)} rows x {len(names)} columns')
    print(f'  {dict(st)}')
    print(f'  from {", ".join(src)}')
    print(f'  schema: {out.name}.schema.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
