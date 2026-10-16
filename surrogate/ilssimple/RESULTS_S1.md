# ILS-SIMPLE Set 1 — complete

**3,789 of 3,789 cases run.** 59.5 core-hours, median 48.2 s a case, across
eleven batches and three container restarts on 15–16 Oct 2026.

Every number here is computed from `ilssimple_runs.shard*.jsonl`, not quoted
from a plan.

## Counts

| | |
|---|---|
| ok | **3,533** |
| partial | 160 (4.22%) |
| refused | 96 (2.53%) |
| block A (controls) / F (training) | 9 / 3,780 |
| with a shroud / body-only | 3,240 / 549 |

Coverage is **630 or 633 of 633** in every one of the six (section, wall)
cells — the design is complete, not merely sampled.

A **partial** is a passage that lost a position to non-convergence: the
sweep halves its advance, retries, and gives up at the floor. The row
carries a real envelope over fewer positions and records the count
(`partial 25/26`). A **refusal** is the program declining to report a state
its material model does not describe — all 96 are "STRAIN BEYOND THE
MATERIAL DATA", recorded as rows with their reason.

## Quality gates — none ever breached

| gate | over 3,533 solved rows |
|---|---|
| `equil_resid_max` ≤ 1e-2 | 1.8e-06 to 9.96e-03, median 1.4e-04 — **0 exceedances** |
| `C_n_elems` ≥ 8 | 8 on every row — **0 below** |
| `elem_over_OD` ≈ 2.0 | 1.974 to 2.011, median 1.993 |
| `n_unbalanced` | 0 to 2, median 1 |

The equilibrium residual is measured at **every position** against the
problem that position was solved from, which `sweep.run` now carries
(`Position.problem`). Positions failing the 1e-2 cut are disqualified from
the envelope and counted in `n_unbalanced` — normally the unrelaxed start
state, whose rollers can carry five times the pipe's weight.

## Targets

| | min | max | median |
|---|---|---|---|
| `C_strain_pct` | 0.0091 | 1.9329 | 0.1177 |
| `P_strain_pct` | 0.1127 | 6.8792 | 0.4507 |
| `Pn_strain_pct` | 0.0608 | 6.8792 | 0.4504 |
| `C_moment_knm` | 62.6 | 1677.3 | 1205.4 |
| `P_moment_knm` | 449.4 | 1437.8 | 1188.3 |
| `Pn_moment_knm` | 206.1 | 1437.8 | 1188.3 |

### Where the peak strain is

**Pipeline 72.9% (2,574 rows), component body 27.1% (959).**

This corrects a reading taken off the 20-case trial, where P exceeded C in
all 19 training rows and I reported it as the headline physics — "the
component is not where the problem is". Over 3,533 rows better than a
quarter of the design has its worst strain **inside** the stiffened body.
Which side governs is itself something a surrogate can be asked to predict,
and a 19-row sample could not have shown it.

### Locations, in diameters from the component centre

| | min | max | median |
|---|---|---|---|
| `C_strain_x_OD` | −2.19 | +2.19 | −0.44 |
| `P_strain_x_OD` | −47.74 | +35.37 | −1.99 |
| `Pn_strain_x_OD` | −9.54 | +9.55 | −1.98 |

Signed, positive toward the vessel, so the sign carries which end.

### The two P windows

`P_*` bounds the pipeline region at one roller bay — 9 m, so 41.6 D at 8 in
against 15.0 D at 24 in. `Pn_*` bounds it at a fixed **10 D**, consistent
across sections. Both were carried because choosing one would have been a
guess, and the located peaks cost no extra solving.

| | peaks on the window edge |
|---|---|
| `P` | 189 (5.3%) |
| `Pn` | 72 (2.0%) |

A peak on the bound is the bound's location, not the physics'. The bay
window pins more than twice as often.

### Strain and moment peaks separate on 7.4% of rows

262 of 3,533, with C gaps of −1.88 to +4.37 D on 40 rows and Pn gaps of
−19.00 to +11.56 D on 227.

This corrects an "identically zero" reading taken off 18 rows, where I
reported the gap columns as constants and suggested dropping them. A 7%
rate reads as exactly zero in an 18-row sample.

## Refusals — spread, not concentrated

| by | |
|---|---|
| NPS | 8: 29, 16: 30, 24: **37** |
| D/t | 15: 44, 25: 52 |
| tension | 100: 44, 200: 52 |
| radius | 85: **47**, 115: 28, 140: 21 |
| `EI_ratio` | 1: 13, 2: 18, 3: 19, 4: 23, 6: 23 |

The only real gradients are **radius** (tightest radius refuses most, which
is what one would expect) and **`EI_ratio`** (stiffer bodies refuse more).
Section is flat — if anything the largest refuses most. An early reading off
two cases had both at NPS 8 and asked whether the 219.1 mm section was the
cause; it is not.

## The CSV

`ilssimple_dataset_S1.csv` — 3,789 rows × 99 columns, with
`ilssimple_dataset_S1.csv.schema.json` beside it. Produced by
`make_csv.py --only-set S1`, which merges the eight shard files, orders
columns by `FEATURES_ilssimple.csv`, and refuses a duplicate `case_id`
rather than picking one of two rows for the same case.

Refusals and partials are **kept** — a refusal carries `status` and `error`
and no targets, a partial carries real targets over fewer positions. Filter
`status == 'ok'` for the 3,533 clean rows.

**`D_over_t` is the built ratio, `D_over_t_nominal` is the swept level.**
`propose_cases` rounds `t_wall` to six decimals (0.2191 / 15 = 0.0146067 →
0.014607), so the built ratio reads 14.9997, 15.0002 or 15.0 across the
8/16/24 in sections rather than exactly 15. The difference is 2 parts in
10⁵ and physically irrelevant, but a filter on `D_over_t == 15` returns
nothing — so the level is carried as its own column, recovered from the
design by `case_id`, and the measured geometry is left untouched. Use
`D_over_t_nominal` to select a wall; use `D_over_t` if you want the ratio
of the pipe that was actually solved.

## Open items

1. **Block A is not a valid control.** Its premise was that at
   `EI_ratio` = 1 with no lift, where nothing yields, C must equal P. It
   cannot: C is the worst of a span at the component and P the worst of a
   window containing rollers, and the strain field peaks at every roller, so
   two maxima over different windows need not agree however homogeneous the
   pipe. Measured on A00001, fully elastic (0.1478% and 0.1183% against a
   0.1714% yield strain), C sits 25% from P. An earlier recommendation to
   move the block to 60 MT so nothing yields would not have rescued it —
   yielding was never the problem. **The control that works** is the same
   configuration run as plain pipe, with no component, compared against the
   GD-Simple's peak. Seven passages; `make_plain_dataset_v4` already runs
   plain pipe.
2. **Tracker item 32** — `sweep.repose` at shift 0 does not reproduce what
   the sweep solved there. Bounded: it corrupted one evidence column and no
   target, and is moot now that `Position.problem` is carried, but a re-pose
   that silently differs from its solve is a trap for the next caller.
3. **Shard backlog imbalance.** `index % n` pins each case to a fixed shard,
   so a shard that falls behind stays behind: the last 331 S1 cases split
   35 / 132 / 60 / 104 across four shards. Re-partitioning the tail at `/8`
   over the same four cores removed it (291 cases to 43 in 52 minutes). For
   S3's 10,944 cases, deal round-robin from a shuffled list instead.

## Operational lessons

* **A batch must be a tracked background command** that starts the shards
  and `wait`s for them. The container is suspended when the session goes
  idle, and detached `nohup` processes die with it — that cost 11 rows
  instead of ~500 on the first attempt.
* **Container lifetime is unpredictable**: 1 h 41 m, 3 h 50 m, and over
  8 h 48 m measured. Prefer 45–60 minute budgets; a cut batch costs only
  unused budget because rows flush per case and resume is by `case_id`.
  3,789 rows came through three restarts and one idle suspension with no
  case lost or duplicated.
* **Every rate quoted off fewer than ~100 rows in this run later moved** —
  refusals (6.5% → 2.5%), partials (1.2% → 5.4% → 4.2%), the
  pipeline/body split (100% → 72.9%), the strain-moment gap (0% → 7.4%),
  and the per-case pace, which never had a trend at all.

## Next

S2 is 2,592 cases and S3 is 10,944 — roughly 11 hours of four cores
together. Neither has been started.
