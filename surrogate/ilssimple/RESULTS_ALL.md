# ILS-SIMPLE -- the complete campaign, 16-18 Oct 2026

**7,272 cases, 7,272 rows, no case lost and none duplicated.** 113.9
core-hours across roughly twenty batches, five container restarts and three
defects found and fixed mid-run.

| | |
|---|---|
| Full dataset | `ilssimple_dataset_ALL.csv` -- 7,272 x 70 |
| Per set | `ilssimple_dataset_S1.csv`, `_S2`, `_S3` |
| Legend | `ilssimple_dataset_ALL_LEGEND.md` (one beside each dataset) |
| Superseded | `superseded_v1/` -- the first S1 run, under withdrawn rules |

## Composition

| set | block F | block B | total | what it is |
|---|---|---|---|---|
| S1 | 1,296 | 252 | 1,548 | short thick bodies, 1-5 D |
| S2 | 2,592 | 0 | 2,592 | short large-OD, deep lift |
| S3 | 2,268 | 864 | 3,132 | long bodies, 10-40 D |

Block B is the **shroud-only baseline** -- the lift with no stiffening. It
is the design's only true reference case: EI = 1 was never one, because
that body is elastic inside pipe that yields.

## Status

| status | rows | |
|---|---|---|
| `ok` | 4,967 | swept its whole travel |
| `partial` | 1,973 | one position short -- **see below** |
| `Overstrained, >2%` | 327 | stopped on purpose; the peak is a LOWER BOUND |
| `failed` | **5** | could not be solved |

**Five refusals in 7,272 rows**, against 96 in the first S1 run's 3,789.
One is a case reading 286% strain at position 0, past the material table,
which the over-2% stop cannot catch because it needs a valid converged
position to fire on. Four are cases whose every position misses
equilibrium. All five are NPS 24.

## Targets

| | min | median | max |
|---|---|---|---|
| `comp_peak_strain_pct` | 0.0035 | 0.0764 | 1.0627 |
| `pipe_peak_strain_pct` | 0.1417 | 0.6663 | 1.9930 |
| `comp_peak_moment_kNm` | 263.9 | 1317.7 | 3655.9 |
| `pipe_peak_moment_kNm` | 600.4 | 1280.8 | 1432.7 |

The pipeline carries the worst strain on **6,112 rows against the
component's 828** -- 88%. The component peak is an order of magnitude
smaller at the median, which is what a stiffener is for. Nothing exceeds
2% by construction.

## Gates

| gate | result |
|---|---|
| `equil_resid_max` | median 5.0e-04, max 9.97e-03, **0 rows at or over the 1e-2 tolerance** |
| `elem_over_OD` | 1.974 to 2.019 -- the ruled 2 x OD density everywhere |
| duplicate `case_id` | none |

### The item 33 check

| component element | median `equil_resid_max` | rows |
|---|---|---|
| 0.500 x OD | 5.19e-05 | 430 |
| 1.000 x OD | 1.64e-05 | 1,273 |
| 1.250 x OD | 9.26e-04 | 432 |
| 2.000 x OD | 1.45e-03 | 3,689 |

The withdrawn `L_body/8` rule made this residual **176x worse as the mesh
refined**. It no longer rises as the element shrinks -- if anything it now
falls -- so element size is no longer driving the conditioning.

## The partials, and a correction

**1,973 rows are one position short, always the last.** Every one loses
exactly one position, so each passage stops one step before completing its
travel.

| section | partial | of | |
|---|---|---|---|
| 8 in | 743 | 2,676 | 27.8% |
| **16 in** | **0** | 2,424 | **0.0%** |
| 24 in | 1,230 | 2,172 | 56.6% |

**This corrects what I reported after S1 and S2.** On those two sets every
partial was NPS 24 and I said so. With S3 in, 743 of them are NPS 8 --
and 16 in still has not produced a single one. A defect that skips the
MIDDLE section is not a size effect, so whatever drives it, it is not
simply "bigger pipe is harder". Tracked as item 45; deliberately not
chased, on the user's instruction.

The rows carry real targets over the travel they swept and are kept. A fit
wanting only complete passages should filter on `status == "ok"`.

## What this dataset is not

* **Not validated.** Every row is training data; nothing is held out.
* **Not comparable to `superseded_v1/`.** Different mesh, step, window and
  columns.
* **Not free of known issues.** Items 32, 45 and 46 are open, and L141
  records why the design must stay frozen while a campaign runs.
