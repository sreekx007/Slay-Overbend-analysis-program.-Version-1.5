# S1, first run -- SUPERSEDED, kept for reference

3,789 rows produced 15-16 Oct 2026 under rules that have all since been
withdrawn or changed. **Nothing here should be used to fit a surrogate.**
It is kept because it is the evidence behind several of the rulings that
replaced it, and because a number quoted in `docs/` or in a commit message
should be traceable to the rows it came from.

## What changed underneath it

| | This data | Now |
|---|---|---|
| Component mesh | `min(2 x OD, L_body/8)` | `min(2 x OD, L_body/2)` (item 33) |
| Sweep step | `min(2, footprint/4) x OD` | `1 x OD` (item 40) |
| Pipeline window | `footprint/2 + spacing` | `L_body/2 + spacing` (item 35) |
| Second window | `Pn_*` at a fixed 10 D | dropped (item 36) |
| Over 2% strain | ran to completion | stops, `Overstrained, >2%` (item 37) |
| Columns | 99 | 70, renamed (items 34, 36, 41) |
| Controls | 21 block A rows | dropped; block B baselines (items 39, 42) |
| EI = 1 | present, read as neutral | dropped; it was never neutral (L139) |

## What it is still good for

* **The sliver finding (item 33, L138).** `equil_resid_max` degrading 176x
  as the component mesh refined, and 74 of 96 refusals landing on 1 D
  bodies, are measured here.
* **The axis sensitivities (item 41).** The taper axis at 1.8%, the radius
  at 51%, and the EI = 3 interpolation error, all come from these rows.
* **The per-position cost model.** 4.71 s at NPS 8, 3.13 at 16, 2.80 at 24
  -- the numbers every core-hour estimate since is built on.
* **EI = 1 is not neutral (L139).** All 106 such rows past yield.

The run logs are kept with the data: eleven batches, three container
restarts and one idle suspension, with no case lost or duplicated.
