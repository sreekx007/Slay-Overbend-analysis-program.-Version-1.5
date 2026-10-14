"""A case_id must name the same case in a restricted run as in a full one.

`case_id` is the only identity the dataset has. A worker resumes by it, the
merge checks for missing, unexpected and duplicate ones, and the whole
point of the NPS 6 and NPS 10 re-runs is to compare a row against the row
of the SAME id at a coarser mesh. If a restricted run numbers its cases
differently from the full design, every one of those uses is wrong, and
wrong in a way that still loads.

That is what `--only-nps` did (L134). The filter ran BEFORE the numbering
loop, so a restricted list numbered from zero: `--only-nps 10` produced
F00018 upward, which are NPS 6's ids in the full design. The NPS 6 re-run
had not exposed it because NPS 6 is the FIRST section, so its renumbering
happened to be the identity -- the one section for which the defect is
invisible.

These tests pin the numbering against the full design for every section,
not just the first one.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO / 'surrogate'))

import make_plain_dataset_v4 as runner                     # noqa: E402

KEYS = ('NPS', 'OD', 't_wall', 'R', 'spacing', 'tension_mt', 'schedule')


def _full():
    return {c['case_id']: c for c in runner.case_list()}


def test_every_section_keeps_its_ids_when_run_alone():
    """The defect was invisible at NPS 6 and real at every other size."""
    full = _full()
    for nps, _OD, _walls in runner.SECTIONS:
        sub = [c for c in runner.case_list(only_nps=nps)
               if c['block'] == 'F']
        assert sub, f'NPS {nps} produced no factorial cases'
        for c in sub:
            ref = full[c['case_id']]
            assert [ref[k] for k in KEYS] == [c[k] for k in KEYS], (
                f'NPS {nps}: {c["case_id"]} is a different case in a '
                f'restricted run than in the full design')


def test_a_restricted_run_is_exactly_its_own_section():
    full = _full()
    for nps, _OD, _walls in runner.SECTIONS:
        got = {c['case_id'] for c in runner.case_list(only_nps=nps)
               if c['block'] == 'F'}
        want = {i for i, c in full.items()
                if c['block'] == 'F' and c['NPS'] == nps}
        assert got == want, f'NPS {nps}: {len(got)} ids against {len(want)}'


def test_the_ids_already_on_disk_are_the_ids_the_runner_still_builds():
    """The strongest form: the committed dataset must not be orphaned by a
    change to the design or to the numbering."""
    import json
    runs = REPO / 'surrogate' / 'plain_runs_v4.jsonl'
    full = _full()
    seen = 0
    for line in runs.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        c = full.get(r['case_id'])
        assert c is not None, f'{r["case_id"]} is no longer in the design'
        if r['block'] != 'F':
            continue
        seen += 1
        for k in ('OD', 't_wall', 'R', 'spacing', 'tension_mt'):
            assert abs(float(r[k]) - float(c[k])) < 1e-12, (
                f'{r["case_id"]}: {k} on disk is {r[k]}, the design says '
                f'{c[k]} -- the ids have shifted under the data')
    assert seen > 1000


def test_block_A_is_unaffected_by_a_restriction():
    """Block A is the gate and runs whatever section is being re-run."""
    full = _full()
    sub = [c for c in runner.case_list(only_nps=10) if c['block'] != 'F']
    assert len(sub) == 18
    assert all(full[c['case_id']]['ref_table'] == c['ref_table']
               for c in sub)


def test_the_mesh_override_does_not_touch_block_A():
    """A different mesh in block A would stop it being a gate: the ledger's
    numbers came from the library's own call."""
    for c in runner.case_list(mesh_od=2, only_nps=10):
        if c['block'] == 'F':
            assert abs(c['target_len'] / c['OD'] - 2.0) < 1e-12
        else:
            assert c['target_len'] is None
