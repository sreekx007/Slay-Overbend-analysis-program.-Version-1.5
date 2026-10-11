#!/usr/bin/env python3
"""emit_ils_layout.py -- an ILS archetype, sampled and written down.

    python3 rebuild/Papers/emit_ils_layout.py [--out DIR] [ARCHETYPE ...]

THE GENERATOR HALF, again. `make_figures.py` may not import the builder for
the same reason it may not import the solver: a figure that constructs its
own geometry can assert a layout the program does not have. So this script
builds each archetype through `ils_builder` -- the real one, the mirrored
design layer the S-lay program itself uses -- and writes three tables per
archetype:

    <id>.layout.csv   one row per sampled x: the section the assembly
                      reports there, and the contact surface it reports
                      there, with the owner and the load path of each
    <id>.bodies.csv   one row per component: code, extent, centre
    <id>.slots.csv    one row per connector slot: position, type, active

Those three ARE the 2D structural layout in the sense this paper means it.
The assembly is not asked for a picture; it is asked, at a few hundred
positions, the two questions the analysis will later ask it -- what section
is here, and what does a roller touch here -- and the answers are the
figure.

WHY SAMPLING RATHER THAN READING THE DEFINITION. The definition says what
was asked for. The assembly says what that resolves to once every rule has
run: which body wins where two overlap, where a taper actually starts, what
the contact surface is in the gaps. `ils_builder.validate()` sweeps the
extent asking exactly these two questions for exactly this reason, and a
figure drawn from the definition instead would be a drawing of the input.
"""

from __future__ import annotations

import copy
import csv
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'rebuild'))

import ils_builder as ib                                      # noqa: E402

FIXTURE = REPO / 'rebuild' / 'fixtures' / 'standard_ils_layouts.json'
N_SAMPLES = 601


def definitions():
    return {a['id']: a['definition']
            for a in json.loads(FIXTURE.read_text())['archetypes']}


# The published cases are RE-DIMENSIONED archetypes, not the archetypes as
# shipped. The base structure ships at P_v = 4 D and the published F2 cases
# run at 2 D, so a figure of the shipped archetype beside a solved published
# case shows two different bodies -- which is exactly the error this entry
# was added to prevent. A variant names its own dimensions here, beside the
# archetype it edits, so the two halves of a figure can be made to agree.
VARIANTS = {
    # EA-SB F2 Case 2, as tools/study_easb_cases.py dimensions it. D = OD.
    'ILS-EASB-F2C2': ('ILS-EASB', {'P_l1': 10.0, 'P_l2': 2.5, 'P_v': 2.0,
                                   'P_c1': 10.0}, {'kB_ratio': 3.1}),
}


def write(stem: Path, arch_id: str, n: int = N_SAMPLES):
    if arch_id in VARIANTS:
        base, in_D, plain = VARIANTS[arch_id]
        spec = copy.deepcopy(definitions()[base])
        D = spec['pipeline']['OD_pipe']
        comp = spec['components'][0]
        # Dimensions given in DIAMETERS are converted here against the
        # archetype's own pipe, never against a constant.
        for k, v in in_D.items():
            comp[k] = v * D
        comp.update(plain)
    else:
        spec = definitions()[arch_id]
    ils = ib.build_ils(spec)
    lo, hi = ils.header
    pipe = ils.assembly.section_at(lo)

    rows = []
    for i in range(n):
        x = lo + (hi - lo) * i / (n - 1)
        sec = ils.assembly.section_at(x)
        con = ils.assembly.contact_at(x)
        rows.append({
            'x': f'{x:.6f}',
            'OD_section': f'{sec.OD:.6f}',
            't_section': f'{sec.t:.6f}',
            'section_owner': getattr(sec, 'owner', '') or '',
            'contact_y': f'{con.y:.6f}',
            'contact_owner': con.owner or '',
            'load_path': getattr(con.load_path, 'value', str(con.load_path)),
            'arm': f'{con.arm:.6f}',
        })
    _dump(Path(f'{stem}.layout.csv'), rows)

    bodies = []
    for cid, c in zip(ils.ids, ils.components):
        a, b = c.extent
        bodies.append({'id': cid, 'code': c.code, 'x_lo': f'{a:.6f}',
                       'x_hi': f'{b:.6f}',
                       'centre_x': f'{getattr(c, "centre_x", 0.0):.6f}'})
    _dump(Path(f'{stem}.bodies.csv'), bodies)

    slots = []
    for cid, c in zip(ils.ids, ils.components):
        try:
            got = list(ils.connectors_of(c))
        except Exception:                                  # noqa: BLE001
            got = []
        for slot, x, ctype, *_rest in got:
            slots.append({'id': cid, 'slot': slot, 'x': f'{x:.6f}',
                          'type': ctype})
    _dump(Path(f'{stem}.slots.csv'), slots)

    # The contact DATUM, written into the artifact so no figure has to
    # assume it. Contact.y is the depth of the contacting surface below the
    # pipe CENTRELINE -- for plain pipe it is exactly OD/2, which is the
    # check that says so.
    plain_y = ils.assembly.contact_at(hi).y
    meta = {'archetype': arch_id, 'header_lo': lo, 'header_hi': hi,
            'contact_datum': 'pipe centreline, positive down',
            'plain_pipe_contact_y': plain_y,
            'plain_pipe_contact_is_OD_over_2': abs(plain_y - pipe.OD / 2.0)
                                               < 1e-9,
            'deepest_contact_y': max(float(r['contact_y']) for r in rows),
            'max_lift_m': max(float(r['contact_y']) for r in rows)
                          - pipe.OD / 2.0,
            'extent_lo': ils.extent[0], 'extent_hi': ils.extent[1],
            'OD_pipe': pipe.OD, 't_pipe': pipe.t,
            'connection_system': ils.connection_system,
            'n_components': len(ils.components), 'n_samples': n,
            'findings': [f'{f.severity}: {f.where}: {f.message}'
                         for f in ils.validate()]}
    Path(f'{stem}.meta.json').write_text(json.dumps(meta, indent=2) + '\n')
    return meta


def _dump(path: Path, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text('')
        return
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    argv = sys.argv[1:]
    out = Path(argv[argv.index('--out') + 1]) if '--out' in argv else \
        Path(__file__).resolve().parent / 'data' / 'layouts'
    if '--out' in argv:
        i = argv.index('--out')
        argv = argv[:i] + argv[i + 2:]
    want = argv or ['ILS-TP', 'ILS-SH', 'ILS-EASB', 'ILS-EAST',
                    'ILS-EASB-F2C2']
    out.mkdir(parents=True, exist_ok=True)
    for arch in want:
        meta = write(out / arch, arch)
        bad = [f for f in meta['findings'] if f.startswith('error')]
        assert meta['plain_pipe_contact_is_OD_over_2'], (
            f'{arch}: plain-pipe contact is not OD/2 below the centreline, '
            f'so the contact datum is not what every figure assumes')
        print(f'{arch:14s} header {meta["header_lo"]:+.3f} .. '
              f'{meta["header_hi"]:+.3f} m, {meta["n_components"]} '
              f'component(s), system {meta["connection_system"] or "-"}, '
              f'{len(meta["findings"])} finding(s)'
              + ('  *** ERRORS ***' if bad else ''))
        for f in meta['findings']:
            print(f'    {f}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
