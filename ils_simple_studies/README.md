# ILS-SIMPLE studies

Studies of ILS-SIMPLE, the program's reduced model of an in-line structure:
a pipe-section body of equivalent bending stiffness on an offset shroud,
standing in for a real component. Everything here measures how faithful
that reduction is against the program's own detailed component models.

**None of it is validation.** Both sides of every comparison are this
program's models, and no published study defines ILS-SIMPLE.

## The report

[`ILS-SIMPLE_vs_actual_components.docx`](ILS-SIMPLE_vs_actual_components.docx)
-- the full write-up of the December comparison: the four component
families and their parameters, the ILS-SIMPLE model and how it is
calculated, the 60 cases, results by family with figures of where the
peak strain and moment sit, and a discussion of the variation and the
shortcomings. Exported from the shared Claude doc of the same name.

## Contents

| folder | date | what it is |
| --- | --- | --- |
| [`2026-12_comparison/`](2026-12_comparison/) | 15 Dec 2026 | **The current study.** 60 cases -- GD-TP, GD-TP + GD-SH, EA-ST, EA-SB, 15 each -- every one run as the actual component and as its ILS-SIMPLE stand-in |
| [`2026-10_reduction_checks/`](2026-10_reduction_checks/) | 8-15 Oct 2026 | The first checks of the reduction: ten GD-TP cases, the EA-ST and EA-SB F2 cases, and two EA-SB sweeps |

### `2026-12_comparison/`

| file | |
| --- | --- |
| `RESULTS.md` | results by family, in markdown |
| `ANALYSIS_PLAN.md` | scope, how each family is reduced, run settings, known limits |
| `COMPARISON_CASES_PROPOSED.csv` | the 60-case load case table |
| `runs/compare_runs.shard[0-3].jsonl` | one row per case, both sides, every measured quantity |
| `runs/compare_shard[0-3].log` | the run logs |
| `figures/comp_*.png` | each family's actual component above its stand-in, parameters marked |
| `figures/res_*.png` | strain and moment along the pipe for eight representative cases, peaks marked |
| `figures/*.py` | the scripts that drew them (`profiles.py` re-runs a case and records the envelopes) |

### `2026-10_reduction_checks/`

| file | |
| --- | --- |
| `RESULTS_10_cases_2026-10-08.txt` | ten GD-TP cases, actual against stand-in |
| `RESULTS_5_cases_2026-10-08.txt` | the first five of those, and the B1 mesh check |
| `RESULTS_EAST_F2_2026-10-08.txt` | EA-ST F2 cases 1 and 2, stiffness measured with the rig |
| `RESULTS_EASB_F2_2026-10-08.txt` | EA-SB F2 cases 1-3 -- **superseded** by the 15 Oct file |
| `RESULTS_EASB_F2_2026-10-15.txt` | EA-SB F2 cases 1-3, re-run after item 29 moved the roller load onto the structure |
| `RESULTS_EASB_PV_SWEEP_2026-10-09.txt`, `RESULTS_EASB_PCPL_SWEEP_2026-10-09.txt` | EA-SB sweeps of depth and of connector span against base length -- **measured before item 29, so their numbers are stale** |
| `simple_*.json` | the GD-TP reductions, written by `tools/simplify_ils.py` and read by `tools/study_simple.py --from-artifacts` and `tools/plot_simple_ils.py` |

## The code stays with the program

The tools and the reduction are part of the program and are not moved here,
because other code imports them:

| | |
| --- | --- |
| `rebuild/slay/define/simple.py` | the ILS-SIMPLE model itself (body + shroud) |
| `rebuild/slay/define/simplify.py` | the reduction: `simplify` (GD-TP), `simplify_in_shroud` (GD-TP + GD-SH), `contact_profile` |
| `tools/stiffness_rig.py` | measures EA-ST and EA-SB bending stiffness |
| `tools/compare_ils_simple.py` | runs the December comparison; reads and writes `2026-12_comparison/` |
| `tools/simplify_ils.py`, `tools/study_simple.py`, `tools/plot_simple_ils.py`, `tools/study_easb_simple.py` | the October tools; read and write `2026-10_reduction_checks/` |

Related but separate: `surrogate/ilssimple/` is the ILS-SIMPLE machine
learning dataset (7,272 cases). It uses the same model but answers a
different question, and its runner writes there.

## Re-running

```
OMP_NUM_THREADS=1 python3 tools/compare_ils_simple.py --trial       # one case per family
OMP_NUM_THREADS=1 python3 tools/compare_ils_simple.py --all --shard 0/4 \
    --out ils_simple_studies/2026-12_comparison/runs/compare_runs.shard0.jsonl
```

Rows resume by `case_id`; a case already in the output file is skipped.
About 75 s a pair, 25 minutes for all 60 on four cores.
