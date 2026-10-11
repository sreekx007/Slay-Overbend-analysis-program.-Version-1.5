#!/usr/bin/env python3
"""merge_shards.py -- the sharded v4 run, gathered into one file.

    python3 surrogate/merge_shards.py [--check-only]

Reads `plain_runs_v4.jsonl` and every `plain_runs_v4.shard*.jsonl`, checks
the set against the runner's own `case_list()`, and rewrites
`plain_runs_v4.jsonl` as the whole dataset in case_id order.

IT REFUSES RATHER THAN MERGING A HOLE. A missing case, an unexpected case, or
the same case written twice stops the merge and names the ids: a dataset with
a silent gap is worse than no dataset, because it still loads.

The shard files are LEFT ON DISK. Removing them is a separate decision and
git holds them either way; this script's job is to produce the canonical file,
not to tidy.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_plain_dataset_v4 as runner             # noqa: E402

MERGED = HERE / 'plain_runs_v4.jsonl'


def gather():
    """`(rows, {case_id: [files]})` over the merged file and every shard."""
    rows, seen = [], collections.defaultdict(list)
    # A CLOSED LIST, not a glob. `plain_runs_v4*.jsonl` also matched an
    # archive of superseded rows, which would have merged two meshes of the
    # same case and been caught only by the duplicate check -- if at all.
    files = [HERE / 'plain_runs_v4.jsonl']
    files += sorted(HERE.glob('plain_runs_v4.shard[0-9].jsonl'))
    for p in [f for f in files if f.exists()]:
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            rows.append(r)
            seen[r['case_id']].append(p.name)
    return rows, seen


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--check-only', action='store_true')
    a = ap.parse_args()

    rows, seen = gather()
    want = [c['case_id'] for c in runner.case_list()]
    missing = [c for c in want if c not in seen]
    extra = sorted(set(seen) - set(want))
    dupes = {k: v for k, v in seen.items() if len(v) > 1}

    print(f'{len(rows)} rows over {len(seen)} case_ids; expected {len(want)}')
    if missing or extra or dupes:
        if missing:
            print(f'MISSING {len(missing)}: {missing[:20]}')
        if extra:
            print(f'UNEXPECTED {len(extra)}: {extra[:20]}')
        if dupes:
            print(f'DUPLICATED {len(dupes)}: '
                  f'{dict(list(dupes.items())[:10])}')
        raise SystemExit('refusing to merge: the set does not match the '
                         'case list, and a dataset with a silent gap still '
                         'loads')
    print('set matches the case list exactly: none missing, none extra, '
          'none duplicated')
    if a.check_only:
        return 0

    by_id = {r['case_id']: r for r in rows}
    MERGED.write_text(''.join(json.dumps(by_id[c]) + '\n' for c in want))
    print(f'wrote {MERGED.name}: {len(want)} rows in case_id order')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
