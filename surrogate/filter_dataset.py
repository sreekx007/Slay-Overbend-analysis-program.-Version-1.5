#!/usr/bin/env python3
"""filter_dataset.py -- a bounded-target subset of the plain-pipelay dataset.

    python3 surrogate/filter_dataset.py [--max-peak-strain 1.0]
                                        [--in plain_dataset_v4.2.csv]

Writes `<in>_peak_le_<X>pct.csv` beside the input, with its schema, and
prints what it dropped.

WHY A SCRIPT AND NOT A ONE-LINER. The dataset's whole argument is that a
row carries the evidence for its own use (`RESULTS_plain_surrogate_v4.md`
§12). A subset produced by a command nobody wrote down has none: six months
later the file says 1397 rows and cannot say which 121 are missing or why.
This script is the provenance, and the `# filter:` header line it writes
into the CSV is the short version of it.

WHY 1.0% IS THE DEFAULT. Peak strains during pipeline installation rarely
exceed 1%, so a cut there bounds the surrogate's domain to the range it will
actually be asked about. A configuration above it is outside normal lay
practice rather than a case a concept-stage tool must predict well.

WHAT A CUT ON THE TARGET STILL DOES, stated because a bounded domain does
not make these go away and the file should not pretend otherwise:

  * It TRUNCATES the target distribution. A surrogate fitted to the subset
    is interpolating inside 0.116-0.993% and extrapolating above it, and
    extrapolating across a boundary that was drawn by the fit's own data
    is the failure mode this kind of cut invites. The cut is a statement
    about where the model will be USED, not about where the program is
    right.
  * It is NOT uniform across the design. At a 1.0% cut, 78 of the 92 rows
    dropped are NPS 6 and 12 are NPS 10, so the small-diameter corner of
    the space loses density that the large-diameter corner keeps. Any
    per-section comparison made on the subset is a comparison between
    unequal samples.
  * It removes exactly the rows where the moment-to-strain amplification
    of the paper's Section 6.0.1 is largest -- past yield the M-kappa curve
    flattens, so the cases above 1% are the ones where a small moment error
    is a large strain error. They are the hard cases, and dropping them
    makes the remaining fit look better than the method is.

THE REFUSALS ARE KEPT, DELIBERATELY. A case that did not converge has NO
peak strain -- not a high one, not a low one -- so a cut on that column
cannot speak to it. The 29 failures stay, carrying their status and reason,
because they are what says where the valid domain ends. `--drop-failed`
removes them as a separate, explicit decision.
"""

from __future__ import annotations

import csv
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMN = 'peak_strain_pct'


def arg(flag, cast, default):
    return cast(sys.argv[sys.argv.index(flag) + 1]) \
        if flag in sys.argv else default


def main() -> int:
    cap = arg('--max-peak-strain', float, 1.0)
    src = HERE / arg('--in', str, 'plain_dataset_v4.2.csv')
    drop_failed = '--drop-failed' in sys.argv

    with open(src) as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0]) if rows else []
    if COLUMN not in fields:
        raise SystemExit(f'{src.name} has no {COLUMN!r} column; it carries '
                         f'{len(fields)} columns and this filter is written '
                         f'against the dataset CSV, not the run file')

    kept, over, blank = [], [], []
    for r in rows:
        v = r[COLUMN]
        if v in ('', None):
            blank.append(r)
            if not drop_failed:
                kept.append(r)
        elif float(v) > cap:
            over.append(r)
        else:
            kept.append(r)

    tag = f'{cap:g}'.replace('.', 'p')
    out = src.with_name(f'{src.stem}_peak_le_{tag}pct.csv')
    with open(out, 'w', newline='') as fh:
        # The filter travels WITH the file. A subset whose own header does
        # not say what was taken out is indistinguishable from a short run.
        fh.write(f'# filter: {COLUMN} <= {cap:g}; source {src.name}; '
                 f'{len(rows)} rows in, {len(kept)} out, {len(over)} dropped '
                 f'over the cap, {len(blank)} with no peak strain '
                 f'({"dropped" if drop_failed else "kept"})\n')
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)

    schema_src = src.with_suffix('.csv.schema.json')
    if schema_src.exists():
        schema_out = out.with_suffix('.csv.schema.json')
        shutil.copyfile(schema_src, schema_out)
        s = json.loads(schema_out.read_text())
        if isinstance(s, dict):
            s['filter'] = (f'{COLUMN} <= {cap:g}, applied by '
                           f'filter_dataset.py; {len(over)} rows dropped')
            schema_out.write_text(json.dumps(s, indent=2) + '\n')

    vals = [float(r[COLUMN]) for r in kept if r[COLUMN] not in ('', None)]
    print(f'{out.name}: {len(kept)} rows of {len(rows)}')
    print(f'  dropped {len(over)} over {cap:g}%'
          + (f', and {len(blank)} refusals' if drop_failed else ''))
    if over:
        o = sorted(float(r[COLUMN]) for r in over)
        print(f'  dropped range {o[0]:.4f}% .. {o[-1]:.4f}%')
        by = {}
        for r in over:
            by[r.get('NPS') or '-'] = by.get(r.get('NPS') or '-', 0) + 1
        print('  dropped by NPS: '
              + ', '.join(f'{k}: {v}' for k, v in sorted(by.items())))
    if vals:
        print(f'  kept range {min(vals):.4f}% .. {max(vals):.4f}%')
    if not drop_failed and blank:
        print(f'  {len(blank)} rows have no peak strain (they did not '
              f'converge) and are KEPT -- see the module docstring')
    return 0


if __name__ == '__main__':
    sys.exit(main())
