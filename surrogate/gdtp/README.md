> **SUPERSEDED 15 Oct 2026, and not run.** GD-TP is already well represented by the simplified model (ten cases, -3.3% to -1.0% in strain, within 1% in body moment), so a separate GD-TP surrogate would model something the reduction already covers. See [`../ilssimple/`](../ilssimple/). This design is kept as the record of what was considered.

# GD-TP (thick pipe) ML dataset — PROPOSED, for review

Nothing has been run. This folder holds the **feature list** and the
**design** so both can be reviewed before any CPU is spent.

| | |
|---|---|
| Component | `GD-TP`, a thickened pipe body that REPLACES a length of pipeline |
| Pipe sizes | **NPS 10, 16 and 24 only**, three walls each |
| Feature list | [`FEATURES_gdtp.csv`](FEATURES_gdtp.csv), 81 columns |
| Status | design only; no runner, no data |

## The proposed design

| Axis | Levels | Why these |
|---|---|---|
| Stinger radius `R` | 85, 115, 145 m | the plain dataset's range, thinned from 5 levels to 3 |
| Roller spacing | 6, 9, 12 m | 9 m is the benchmark pitch and sits in the middle |
| Lay tension | 60, 120, 180 MT | 240 MT is dropped: it is where the plain dataset put all 29 of its refusals |
| NPS | 10, 16, 24 | as instructed |
| Wall | 3 schedules per size | the plain dataset's own, spanning each pipe's layable *D*/*t* |
| **Component length** | **2.5, 10, 20, 40 D** | the published TABLE XXIII/XXIV sweep, which is what the saturation question is about |
| **Wall ratio** `t_comp/t_pipe` | **1.5, 2.5, 3.5** | 2.5 is the archetype default; 1.0 would be a neutral section and is not a thick pipe |

**3 × 3 × 3 × 9 × 4 × 3 = 2916 cases.** At roughly 90 s a case that is
about **73 core-hours, 24 h wall on three workers**.

## What the targets are

Peak strain and peak moment in the reporting zone, **plus the body's own
peak strain and moment** — read on the component's own elements, never the
junction peak beside it (L133) — plus the junction probes at ±2, ±4 and
±6 diameters either side of each section step, per-station reactions, and
the per-row status and equilibrium evidence the plain dataset carries.

The body moment matters more than it looks: the published thick-pipe tables
report the moment **on the body**, and across the whole benchmark campaign
moment is reproduced to a median 2.3% against 13.1% for strain.

## Decisions worth your eye before this runs

1. **Tension at 240 MT is dropped.** Every refusal in the plain dataset was
   in that cell. Keeping it would spend about a quarter of the run on cases
   that may not converge — but those refusals are also what maps the edge of
   the valid domain. Put it back if the edge matters more than the density.
2. **40 D at NPS 24 is a 24 m component** on a 40 m stinger. It will span
   three roller bays and may not be a sensible configuration; it is in the
   grid because the published saturation question lives at that length.
3. **A 1% strain cap, as agreed for the plain set, is NOT applied here.**
   Thick bodies shield the pipe, so most rows will sit well under it; the
   cap can be applied afterwards with `filter_dataset.py`.
4. **Mesh is 2 × OD**, per L129 and L134. At NPS 10 that is 0.546 m, so a
   2.5 D body holds about five elements and the junction probes at ±2 D are
   two elements out.
