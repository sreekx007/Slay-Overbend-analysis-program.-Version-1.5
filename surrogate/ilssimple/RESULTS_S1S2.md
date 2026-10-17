# ILS-SIMPLE -- S1 and S2, run of 16-17 Oct 2026

4,140 cases, 4,140 rows, **no case lost and none duplicated** across seven
batches and one container restart. 52.3 core-hours at 45.5 s a case.

This is the FIRST run under the rulings of 16 Oct 2026. The earlier S1 run
of 3,789 rows is in `superseded_v1/` and must not be mixed with this one:
every rule beneath it changed.

| | |
|---|---|
| Dataset | `ilssimple_dataset_S1S2.csv` -- 4,140 x 70 |
| Legend | `ilssimple_dataset_S1S2_LEGEND.md` |
| Sidecar | `ilssimple_dataset_S1S2.csv.schema.json` |
| Rows | S1 1,548 + S2 2,592; block F 3,888, block B 252 |

## Status

| status | rows | what it means |
|---|---|---|
| `ok` | 3,497 | swept its whole travel, the peaks are peaks |
| `partial N/M` | 593 | one position short -- see **the one open question** below |
| `Overstrained, >2%` | 49 | stopped on purpose; **the peak is a lower bound** |
| `failed` | 1 | could not be solved |

**One refusal in 4,140, against 96 in the first run's 3,789.** That is the
over-2% stop doing what it was ruled for: F02941 is the only case that got
past it, and it could not have been caught -- 286% strain at POSITION 0,
so there was never a valid converged position for the rule to fire on.

## The targets

Over the 4,090 rows carrying them:

| | min | median | max |
|---|---|---|---|
| `comp_peak_strain_pct` | 0.0035 | 0.0490 | 1.0627 |
| `pipe_peak_strain_pct` | 0.1711 | 0.7042 | 1.9828 |
| `comp_peak_moment_kNm` | 427.5 | 1313.6 | 1554.5 |
| `pipe_peak_moment_kNm` | 743.6 | 1289.1 | 1432.7 |

`peak_strain_on` is **pipe on 3,777 rows and comp on 313** -- the pipeline
carries the worst strain in 92% of cases. The component peak is an order of
magnitude smaller at the median (0.049% against 0.704%), which is what a
stiffener is for.

No strain exceeds 2%, by construction: 1.9828% is the highest, and anything
beyond it stopped and became one of the 49.

## The gates

| gate | result |
|---|---|
| `equil_resid_max` | median 3.24e-05, 90th 6.12e-03, max 9.97e-03 -- **0 rows at or over the 1e-2 tolerance** |
| `elem_over_OD` | 1.974 to 2.019, so the mesh came out at the ruled 2 x OD everywhere |
| duplicate `case_id` | none; `make_csv` refuses them and found none |

### The item 33 check -- the one that mattered

The withdrawn `L_body/8` rule was caught by `equil_resid_max` DEGRADING as
the mesh refined: 1.59e-05 at 0.625 x OD, 1.06e-04 at 0.313, 2.80e-03 at
0.125 -- 176x worse at the finest. Under the ruled `min(2 x OD, L_body/2)`:

| component element | median `equil_resid_max` | rows |
|---|---|---|
| 0.500 x OD | 5.19e-05 | 430 |
| 1.000 x OD | 1.64e-05 | 1,273 |
| 1.250 x OD | 9.26e-04 | 432 |
| 2.000 x OD | 2.18e-04 | 1,703 |

**The monotone trend is gone.** The spread is no longer ordered by element
size, which means element size is no longer driving the conditioning. That
is the ruling working, and it is the thing to re-check on every future run.

## The baselines

252 block B rows -- a shroud with no body, the lift without the stiffening.
Every `comp_*` column is blank on all 252, which is correct and was
verified rather than assumed. These are the design's only reference case:
EI = 1 was never one, because that body is elastic inside pipe that yields.

## The one open question

**All 593 partial rows are NPS 24. Not one at 8 or 16 inch.**

| section | partial | of | |
|---|---|---|---|
| 8 in | 0 | 1,380 | 0.0% |
| 16 in | 0 | 1,380 | 0.0% |
| 24 in | **593** | 1,380 | **43.0%** |

They split 96 in S1 and 497 in S2, so it is not a property of either set,
and spread evenly over the three radii (194/199/200), so it is not the
curvature. **Every one loses exactly one position, always the last**, so
the passage stops one step short of its full travel.

The rows carry real targets over the travel they did sweep and are kept --
but they are `partial` rather than `ok`, and a fit wanting only complete
passages should filter on that. Tracked as **item 45**, with the first
place to look recorded there: the flat 1 x OD step makes the final advance
0.61 m at 24 in against 0.22 m at 8 in, and L106 records mode A failing to
take a large advance once a hinge has formed.

## What this dataset is not

* **Not S3.** 5,940 cases and 156 core-hours, awaiting review.
* **Not a validation set.** Every row is training data; nothing is held out.
* **Not comparable to `superseded_v1/`.** Different mesh, different step,
  different window, different columns.
