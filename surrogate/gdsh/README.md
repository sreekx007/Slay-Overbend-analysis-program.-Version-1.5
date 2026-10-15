> **SUPERSEDED 15 Oct 2026, and not run.** A bare shroud needs no reduction -- it IS already (stiffness ratio 1, length, lift) -- so it appears as the `EI_ratio` = 1 slice of the ILS-SIMPLE design rather than as its own dataset. See [`../ilssimple/`](../ilssimple/). This design is kept as the record of what was considered.

# GD-SH (offset shroud) ML dataset — PROPOSED, for review

Nothing has been run. This folder holds the **feature list** and the
**design** so both can be reviewed before any CPU is spent.

| | |
|---|---|
| Component | `GD-SH`, an offset shroud: it steps **no section at all** and only moves the contact surface |
| Pipe sizes | **NPS 10, 16 and 24 only**, three walls each |
| Feature list | [`FEATURES_gdsh.csv`](FEATURES_gdsh.csv), 84 columns |
| Status | design only; no runner, no data |

## Why this family is not the thick pipe with different numbers

A shroud adds **no bending stiffness**. The pipe inside it is unchanged;
what moves is the contact surface, which holds the pipe off the roller arc
by `V − OD/2`. So the mechanism is geometric rather than structural, and the
dataset has to carry the lift explicitly — **without `contact_lift_max` a
row cannot be told apart from bare pipe**, and every other number in it
would still look plausible.

## The proposed design

| Axis | Levels | Why these |
|---|---|---|
| Stinger radius `R` | 85, 115, 145 m | as the thick-pipe set |
| Roller spacing | 6, 9, 12 m | as the thick-pipe set |
| Lay tension | 60, 120, 180 MT | as the thick-pipe set |
| NPS | 10, 16, 24 | as instructed |
| Wall | 3 schedules per size | the plain dataset's own |
| **Offset depth `V`** | **0.75, 1.5, 2.5 D** | the published TABLE XXXI sweep; 0.75 D is barely a lift at all and 2.5 D is deep |
| **Deep-section length `L1`** | **5, 10, 15 D** | published configurations A, B and C |
| **Taper length `L2`** | **2.5, 5 D** | 5 D is the corrected default; 2.5 D is what the archetype shipped with |

**3 × 3 × 3 × 9 × 3 × 3 × 2 = 4374 cases.** At roughly 75 s a case that is
about **91 core-hours, 30 h wall on three workers**.

## Decisions worth your eye before this runs

1. **`V` below `OD`/2 lifts nothing.** At `V` = 0.75 D the surface sits
   0.25 D below the pipe wall, which is a real but small lift; at `V` = 0.5 D
   it would be zero and the case would be plain pipe wearing a shroud. The
   grid starts at 0.75 D for that reason — say if you want a no-lift control
   level included deliberately.
2. **The region columns can report a mesh rather than a strain.** In the
   published shroud comparison the deep-section region held a single element
   in nine of twelve cases. `X2_n_elems` is carried on every row so a fit can
   drop or weight those, and at 2 × OD with `L1` = 5 D the deep section is
   about two and a half elements.
3. **4374 cases is the larger of the two sets** because the shroud has three
   geometry axes to the thick pipe's two. Dropping `L2` to a single level
   halves it to 2187 if the taper is not of interest.
4. **No 1% strain cap**, as with GD-TP; apply afterwards with
   `filter_dataset.py` if wanted.
