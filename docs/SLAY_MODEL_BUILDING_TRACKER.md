# SLAY Model Building -- Open Items Tracker

Tracks unresolved questions and pending decisions from the model building
rebuild. Referenced from `SLAY_MODEL_BUILDING.md`. An item moves to
Resolved once settled, with the outcome recorded and the date.

---

## Open

### 46. The axis rankings were measured on the wrong target, and the taper drop extends to S3

- **Raised:** 17 Oct 2026, measuring the S2 axes against the finished run
- **Related step:** item 41 (the S1 rankings); `SETS[*]['L2']`
- **Status:** THE ERROR IS CORRECTED AND RECORDED. The S3 taper drop is
  ruled and applied.

I RANKED EVERY AXIS AGAINST THE WRONG COLUMN. Item 41's table, and the
advice built on it, measured sensitivity on `peak_strain_pct` -- the
OVERALL peak. That column is the PIPELINE peak on 92% of rows, so the
ranking answered "how much does this axis move the pipeline" while being
presented as a ranking for the dataset.

THE TWO TARGETS HAVE NEARLY OPPOSITE DRIVERS, which is exactly why one
column cannot stand for both. Old S1 data, each target measured
separately:

        axis              overall    COMPONENT   PIPELINE
        EI ratio           19.8 %       82.3 %     16.1 %
        taper L2            1.8 %        0.5 %      2.8 %
        shroud excess L1    9.3 %        2.7 %      9.5 %
        body length        20.7 %       10.4 %     19.3 %

EI barely touches the pipeline and dominates the component; the shroud
geometry does the reverse. S2 agrees: EI moves the component peak 74.9%
and the pipeline peak 2.15%.

WHAT THE ERROR COST. Dropping EI = 3 was justified at 1.74% interpolation
error -- which is the figure for the overall peak. On the COMPONENT peak
strain it is 11.72% (90th percentile 12.46%). S1 has already run at
EI = (2, 4, 6). It is a loss of RESOLUTION on one target, not a bias, and
a fit can still interpolate -- but the number quoted at the time was wrong
by a factor of seven and the user decided on it.

WHAT THE ERROR DID NOT COST. The taper drop stands on its own evidence:
0.5% on the component and 2.8% on the pipeline in S1, 0.38% and 5.59% in
S2. Weak on BOTH targets in BOTH sets.

RULED 17 Oct 2026: S3 KEEPS L2 = V ONLY. The case is strongest there, and
for a reason that is a property of S3 rather than an extrapolation -- the
taper is a smaller share of what the roller touches in S3 than in either
other set:

        S2   0.20 - 0.80 of the footprint   (median 0.43)
        S1   0.10 - 0.60                    (median 0.19)
        S3   0.04 - 0.44                    (median 0.12)

An axis already weak where it is largest is weakest here. S3 falls from
5940 cases and 156.4 core-hours to 3132 and 83.6.

THE EI LADDER IS EXPLICITLY NOT CUT. S3 runs 2, 4, 8 -- already a wide
jump from 4 to 8 -- and EI is the axis the COMPONENT target depends on
most. Each level costs 46.8 core-hours and is worth paying.

THE RULE THIS LEAVES BEHIND: a design with more than one target cannot be
thinned on a summary of them. Measure each axis against each target, and
keep an axis that any target needs.

---

### 45. Every partial row in S1+S2 is NPS 24, and each loses exactly one position

- **Raised:** 17 Oct 2026, reading the finished S1+S2 dataset
- **Related step:** `sweep.run`'s bisection and `sweep.completion`;
  `material_margin`; the 1 x OD step of item 40
- **Status:** MEASURED, NOT DIAGNOSED. Not blocking: the rows carry real
  targets and are correctly not marked `ok`.

THE PATTERN, AND A CORRECTION TO IT. On S1 and S2 alone every partial was
NPS 24 and I reported it that way:

        NPS  8      0 partial of 1380   ( 0.0%)
        NPS 16      0 partial of 1380   ( 0.0%)
        NPS 24    593 partial of 1380   (43.0%)

WITH S3 IN, THAT IS NO LONGER TRUE, and the shape of the thing changed:

        NPS  8    743 partial of 2676   (27.8%)
        NPS 16      0 partial of 2424   ( 0.0%)
        NPS 24   1230 partial of 2172   (56.6%)

8 in now has 743 of them and 16 in STILL has none. A defect that skips the
MIDDLE section is not a size effect -- "bigger pipe is harder" cannot
produce that -- so the diagnosis sketched below, which assumed the largest
absolute step, is at best incomplete. They spread across sets (96 in S1,
497 in S2, 1380 in S3) and evenly over the radii, so it is neither the set
nor the curvature.

EVERY ONE LOSES EXACTLY ONE POSITION. `n_positions - n_converged` is 1 on
all 1973 -- never 2, never half a passage -- and `complete` is False on all
of them, so the position that fails is the LAST one. The passage stops one
step before it has swept its full travel.

WHAT THAT MEANS FOR THE ROWS. A truncated passage is a different quantity
from a complete one (L101): the envelope is taken over slightly less
travel than the design asked for. One step in twenty-odd is a small
truncation and the targets are real, which is why these rows are kept --
but they are `partial` and not `ok`, and a fit that wants only complete
passages should filter on that.

WHAT IT IS NOT. Not equilibrium: `n_unbalanced` splits 88/99 across the
partials and 210/309 across the NPS 24 rows that are fine, so the
unrelaxed start state is as common in one as the other. Not a refusal: the
solve does not diverge into nonsense, it simply fails to take the last
advance.

WHERE TO LOOK FIRST. The last advance is where `material_margin` and the
terminal slot live, and item 40's flat 1 x OD step makes the final advance
a FIXED fraction of a diameter at every section -- which in METRES is
0.61 m at 24 in against 0.22 m at 8 in. L106 records mode A failing to
take a large advance in one step once a hinge has formed, and the
bisection that exists for it has a floor. A 24 in passage taking the
largest absolute final step is the obvious suspect, and the test is cheap:
re-run a handful of the partials at a halved step and see whether they
complete.

---

### 44. S3: EI = 1 dropped, a 12 m physical cap on the body, and the hole it leaves

- **Raised:** 16 Oct 2026, the user reviewing S3 after S1 and S2
- **Related step:** `propose_cases.SETS['S3']`, `L_BODY_MAX_M`; item 42
  (EI = 1 is not a baseline); item 43 (the lift cap)
- **Resolved:** 16 Oct 2026. Both rulings applied and the cap settled at
  12.2 m after the coverage hole at 12.0 m was put to the user.

WHERE S3'S COST ACTUALLY SAT, measured per-position before these rulings.
Every axis spread its 253 core-hours evenly except the body length, which
did not:

        L_body    cases    core-h    share
        10 D       1872      35.7     14%
        20 D       1872      54.1     21%
        30 D       1872      72.6     29%
        40 D       1872      91.0     36%

Same number of runs at every level, 2.5x the cost at the top of the
ladder, because a longer body means a longer journey past the station and
so more positions to solve. EI, by contrast, was exactly 25% per level --
no level there is cheaper to cut than another.

RULED, 1: EI = 1 IS DROPPED and S3 takes the shroud-only baseline in its
place, exactly as S1 did (item 42, L139). The reason is the same one and
it is worth not restating loosely: the body at EI = 1 carries the pipe's
diameter, wall and modulus, so it READS as plain pipe, but it is elastic by
construction and so is a patch that cannot yield inside pipe that can.

RULED, 2: `L_BODY_MAX_M = 12.2` (asked as 12 m; see the coverage hole
below for the 0.2). The first PHYSICAL constraint in a design
that is otherwise specified entirely in diameters, and that is the point of
it -- a 40 D body is 8.8 m of steel on an 8 in line and 24.4 m on a 24 in
one, and only one of those is a component anybody would build. The cap is
applied in `cases()` AFTER resolving to metres, because that is the only
place a length in diameters becomes a length. It removes CASES, not
components: the same 30 D component is legal at 8 in (6.6 m) and not at
24 in (18.3 m).

AT THE 12.0 m CAP FIRST TRIED, the design was 9144 cases and 180.9
core-hours. The cap moved to 12.2 m for the reason below; the final figures
are there.

THE COVERAGE HOLE AND HOW IT WAS CLOSED. The cap is in metres and the
ladder is in diameters, so at 12.0 m it bit unevenly by section and left
NPS 24 with a SINGLE body length -- nothing in the set varying length on
the largest pipe, so a surrogate could only have carried that behaviour
over from the 8 in cases, which is exactly the transfer item 43 refuses to
make for the taper.

TWO CASES MISSED BY 19 CENTIMETRES: 30 D at 16 in and 20 D at 24 in are
both 12.192 m. Put back to the user rather than rounded away, and the cap
was moved to 12.2 m on their word. 0.2% on the cap decided whether the
dataset can see length on large pipe at all.

        cap          8 in              16 in         24 in
        12.0 m    10,20,30,40 D      10,20 D       10 D ONLY
        12.2 m    10,20,30,40 D      10,20,30 D    10,20 D

Every section now carries at least two lengths. The 19 cm cost 936 cases
and 25 core-hours.

THE DESIGN AT THE 12.2 m CAP:

        S1    1548 cases     17.9 core-h
        S2    2592 cases     31.5 core-h
        S3    5940 cases    156.4 core-h
        TOTAL 10080 cases    205.9 core-h   = 69 h on three workers

Against 17,337 cases and 447 core-hours at the start of the day, and after
absorbing the 1 x OD step which by itself cost 1.72x.


---

### 43. S2: the lift is capped at V = 2 D, and the set cannot be thinned on evidence yet

- **Raised:** 16 Oct 2026, the user moving on to S2 after S1
- **Related step:** `propose_cases.SETS['S2']`; item 41 (the S1 analysis)
- **Status:** THE CAP IS RULED AND APPLIED. The rest of S2 is unmeasured
  and deliberately untouched.

RULED: "I think 3D cases are too much. Cap it at 2D." S2's deep level was
V = 3.0 D. V is pipe CENTRELINE to shroud bottom flat, so the lift is
V - 0.5 D and 3.0 D meant 2.5 D of clearance -- 0.55 m under an 8 in pipe,
1.02 m under 16 in, 1.52 m under 24 in. The cap puts the deepest case at
1.5 D of lift, 0.91 m at 24 in. The footprint range falls from 5-24 D to
5-20 D. THE CASE COUNT DOES NOT CHANGE -- still two levels -- and neither
does the cost, because the sweep length is set by the body and the
clearances, not by the shroud.

S2 CANNOT BE THINNED THE WAY S1 WAS, and the reason is simply that no S2
case has been run. The S1 analysis held one axis against another over 3533
solved rows; for S2 there is nothing to hold.

THE S1 TAPER RESULT MUST NOT BE CARRIED ACROSS, and this is the trap worth
writing down. In S1 the taper is a detail at the ends of the shroud --
2 x L2 is 10 to 60% of the footprint, typically 19%. In S2 it is typically
HALF the entire contact length, 20 to 86%. The same axis name describes a
different thing in the two sets, and an S1 measurement of 1.8% says nothing
about S2.

NOTHING IN S2 COLLAPSES. All 72 specified components are distinct: both
lift levels genuinely lift, so there is no analogue of S1's zero-lift
collapse to harvest.

S2 IS NOT WHERE THE COST IS. Measured per-position, S1 is 17.9 core-hours
(4%), S2 31.5 (8%) and S3 370.4 (88%). Halving S2 would save 16 core-hours
out of 420. The effort belongs on S3.

PROPOSED, NOT RUN -- A SCREENING SET. All 72 S2 components at three
sections, one radius and one tension: 216 cases, about 2.6 core-hours, 8%
of what S2 costs in full. That measures every S2 axis directly and lets the
set be cut on its own evidence instead of by analogy.

- **EXTENDED TO S3, 16 Oct 2026** on the user's word ("Yes apply same cap
  on S3"). S3 carried V = 2.5 D -- 2 D of lift, 1.22 m under a 24 in pipe
  -- and unlike the S2 cap, which only MOVED a level, this one REMOVES one:
  four lift levels become three. S3 falls from 304 components and 10,944
  cases to 208 and 7488, and from 370.4 core-hours to 253.4.

THE DESIGN AFTER A DAY OF RULINGS, measured per-position and with the
controls gone:

        S1    1548 cases     17.9 core-h
        S2    2592 cases     31.5 core-h
        S3    7488 cases    253.4 core-h
        TOTAL 11628 cases    302.8 core-h   = 101 h on three workers

Against 17,337 cases and 447 core-hours this morning: a third off both. And
that is AFTER absorbing the 1 x OD step, which on its own made the campaign
1.72x more expensive. S3 remains 84% of the bill.

---

### 42. `L_body = 0` as the baseline -- RESOLVED, it is the shroud alone

- **Raised:** 16 Oct 2026, by the user: "Instead of EI = 1, what if we
  consider L_body = 0 cases. That is no component, just pure pipeline with
  some offset where applicable"
- **Resolved:** 16 Oct 2026. The user chose option B, shroud-only. Built,
  solved end to end, tested, and in the design as block B. EI = 1 is
  dropped. Recorded as L139.

WHAT WAS BLOCKING IT WAS A GUARD, NOT THE STRUCTURE. `build` asserted that
the built assembly holds exactly one GD-TP body, so a bodyless GD-Simple
was refused. The structure never required one: THE SHROUD'S ASSOCIATION IS
TO `pipeline_centreline`, not to the body, so removing the body leaves the
shroud fully constrained -- `ils_builder` built one on the first attempt
with the body simply filtered out of the spec. The limit was a validation
rule written when nobody had wanted the case.

WHAT CHANGED, five places:

1. `simple.spec` -- `L_body = 0` omits the GD-TP and REQUIRES a shroud. No
   body and no shroud is not a component; it is plain pipe, which is run by
   building no ILS at all.
2. `simple.build` -- the body assertion is now `want = 1 if has_body else
   0`, asserted just as explicitly in both directions: a body arriving from
   a default would make the baseline a quiet duplicate of an ordinary case.
   `E` is REFUSED rather than ignored when there is no body. A negative
   `L_body` is checked FIRST, before the branch treats "not positive" as
   "absent" -- otherwise `build(L_body=-1, E=...)` reports that a
   shroud-only component has no body to give a modulus to, which is true of
   what it decided the caller meant and useless to one who typed a minus.
3. `Simple` -- gains `has_body`; `E_by_owner` returns `{}` and
   `elastic_spans` returns `()` with no body, which is the right answer
   rather than an omission. `body_extent` RAISES instead of returning the
   zero-length `(centre_x, centre_x)`: a zero-length span matches no
   element, so it would pass silently into `elastic_spans` and leave the
   caller believing a body had been made elastic.
4. `study_simple._sweep` -- `simple_geometry` returning None is CORRECT for
   a bodyless assembly, since the Xb/Xe scheme keys on a neutral body
   owning a span. The baseline skips the geometry and the C region and
   reports the pipeline alone. Anything else with no geometry is still a
   defect and still raises.
5. `regions.located_peaks` -- `body_owner=None` returns 'P' for every
   pipeline element, written as an explicit branch. It would fall through
   correctly today, since no element carries the owner `None`, but that is
   a coincidence of how owners are spelled and the next scheme admitting a
   None would move the whole pipeline into 'C'.

MEASURED, one case end to end (NPS 8, R = 85 m, 100 MT, V = 0.75 D,
L1 = 5 D, L2 = V, ruled 1 x OD step):

    positions 19, all converged, passage complete
    equil_resid_max 5.13e-03, 0 unbalanced
    C measured=False, 0 elements          <- correct: there is no body
    P measured=True, 42 elements, 0.5374% at -2.87 D

IN THE DESIGN it is block B, one case per DISTINCT SHROUD GEOMETRY rather
than one per component: with the body gone, EI and L_body name nothing and
what remains is (V, L1, L2), so components differing only in their bodies
share a baseline. L1 is still `L_body + excess`, so the L_body levels
survive as the set of flat lengths rather than as an axis. Zero-lift
components contribute none -- at V = 0.5 D no shroud is built, so their
baseline would be plain pipe, which is a different thing.

S1 GETS SEVEN BASELINES, 252 cases, 2.3 core-hours. S2 AND S3 GET NONE YET:
the count scales with how many shroud geometries a set has, and switching
it on everywhere gives S2 twenty-four and S3 seventy-two -- 2592 extra
cases in S3 alone, a quarter of that set, on a baseline not yet asked for.
They are sized when those sets are reviewed.

---

### 41. S1 carries one axis that does almost nothing, and no plain-pipe baseline

- **Raised:** 16 Oct 2026, by the user asking whether any S1 runs are
  redundant for the ML study
- **Related step:** `propose_cases.SETS['S1']`, `L2_OVER_V`
- **Status:** MEASURED, NOT RULED ON.

WHAT MOVES THE ANSWER. Median percentage change in `peak_strain_pct` when
one axis moves and every other design axis is held fixed, over S1's 3533
good training rows:

        stinger radius R        51.0 %
        pipe size (NPS)         40.5 %
        tension                 26.2 %
        component length        20.7 %
        EI ratio                19.8 %
        shroud excess L1         9.3 %
        wall D/t                 4.7 %
        TAPER LENGTH L2          1.8 %      <-- near nothing

THE TAPER AXIS IS THE REDUNDANT ONE. `L2 = V` against `L2 = 2V` moves the
peak strain 1.8% at the median and 0.53% on the component peak itself. It
is the only axis in S1 whose effect is comparable to the noise we would
accept elsewhere.

IT IS NOT UNIFORMLY NEGLIGIBLE, and the exception was checked rather than
assumed. In 40 of 2116 comparisons the taper moves the answer by more than
20%. All 40 are on the PIPELINE peak, not the component; none has a peak
sitting on the window edge, so they are not artefacts of the bound; they
concentrate on short bodies (26 at 1 D) and large pipe (29 at 24 in).
Dropping L2 loses real information in about 2% of configurations.

- **Saving if dropped:** 105 distinct components become 60, so S1 goes from
  3780 cases to 2160, and from 45 to 26 core-hours at the ruled step.
- **A second, smaller candidate:** EI ratio 3 interpolates from 2 and 4
  within 1.7% at the median and 14.6% at the 90th percentile. Dropping it
  takes S1 to 1728 cases, about 21 core-hours. Weaker evidence than the
  taper and a real axis, so it is offered rather than recommended.
- **NOT candidates:** the second wall and the middle body length. D/t looks
  weak at 4.7%, but it is already down to two levels and one level would
  leave the surrogate unable to vary wall thickness at all. L_body is a
  primary driver and 1 D to 5 D is already a wide gap to interpolate.

THERE IS NO PLAIN-PIPE CASE IN THE DESIGN, which is a separate finding and
matters for how the surrogate is read. At EI ratio 1 with no shroud the
body has the pipe's diameter, the pipe's wall and the pipe's stiffness --
but the body is ELASTIC BY CONSTRUCTION, and all 106 such rows run past
yield (peak 0.207 to 1.694%, yield 0.171%). So the body is a patch that
cannot yield inside pipe that has, and the body LENGTH still moves the
answer 33.7% at the median across those rows. That is physics, not
discretisation noise -- but it means "EI ratio = 1" is not "no component",
and the surrogate must not be read as if it were.

CAVEAT ON ALL OF THE ABOVE. These numbers come from rows run under the
withdrawn mesh rule, the old P window and the old step. The RANKING is
unlikely to invert -- an axis worth 1.8% against one worth 51% is not a
close call -- but the magnitudes will move on the re-run, and the 40
taper-sensitive groups should be re-checked once the window is sized off
the component (item 35).

---

### 40. The sweep step is ruled at 1 x OD, and the cost estimator is wrong

- **Raised:** 16 Oct 2026. The user ruled the step while I was recording
  item 38 (the sweep spending most of its positions away from the roller).
- **Related step:** `propose_cases.step_mult` / `seconds`; item 38;
  `sweep.critical_shifts`
- **Status:** RULED, NOT YET IMPLEMENTED. The cost consequence is measured
  and is the largest of any ruling so far.

RULED: "Step size = 1 x OD of Pipeline." A flat diameter for every case,
replacing `min(2, footprint/4)`, which sized the advance off what the
roller touches and therefore ranged from 0.25 x OD to 2 x OD across the
design.

THE COST, ON MEASURED SECONDS RATHER THAN THE DESIGN'S FORMULA. Per
position, from S1's 3533 good rows: 4.71 s at NPS 8, 3.13 s at 16, 2.80 s
at 24. Positions from the real schedule, `(L_body + 2.0 m)/step + 3`,
controls dropped per item 39:

                   current rule      ruled 1 x OD
        S1          38.8 core-h       45.4 core-h
        S2          19.9              31.5
        S3         201.4             370.4
        TOTAL      260.1 core-h      447.3 core-h      1.72x

87 hours of wall clock on three workers becomes 149. Almost all of the
increase is S3: the long bodies step at 2 x OD today, so halving the step
doubles them. S1 partly IMPROVES -- its 1 D bodies were stepping at
0.25 x OD, four positions per diameter, and now take one.

THE 196.7 CORE-HOUR ESTIMATE IN THE DESIGN SCRIPT IS WRONG AND MUST BE
REPLACED. `seconds()` uses `2.0 / step_mult(footprint)` as a stand-in for
the position count. That proxy has no travel in it at all, so it cannot
see the fixed 2 m of clearance that item 38 shows dominating the short
cases -- it predicts 8 positions for case A00000, which actually ran 44.
It was calibrated against measured points and so is not nonsense, but it
is a fit over the OLD step distribution and the ruling moves every case
off that distribution. Replace it with the real schedule length times a
measured per-position cost, per section.

ACCURACY: 1 x OD IS A DEFENSIBLE CHOICE, on the one measurement available.
`critical_shifts` records a step of one whole element missing the envelope
by 16% and half an element landing within 3% of the quarter-element value.
At the ruled mesh an element is 2 x OD away from the component, so 1 x OD
IS half an element -- the within-3% point. The edge-crossing travels are
solved exactly whatever the step, and that is where the peak sharpens, so
the step only sets the sampling between them.

- **Affects:** `step_mult` and `seconds` in `propose_cases.py`, the
  `step_OD` column and its FEATURES entry, every published core-hour
  figure, and the batch plan for the re-run.
- **Note against item 38:** the two interact. Item 38 asks whether the
  fixed 1 m clearances should scale with diameter; at a flat 1 x OD step
  that clearance is now the ONLY thing setting how many positions a short
  case takes. If 38 is ever acted on, this estimate moves again.

---

### 39. Block A controls are dropped from the ILS-SIMPLE design

- **Raised:** 16 Oct 2026. I put the block A problem to the user; the user
  ruled the controls out altogether.
- **Related step:** `propose_cases.CONTROL_R / CONTROL_DT /
  CONTROL_TENSION`; `RESULTS_S1.md`
- **Status:** RULED, NOT YET IMPLEMENTED.

RULED: "controls are not required here. We already benchmark tested the
program against various cases."

WHAT WAS WRONG WITH THEM ANYWAY, which is why I raised it. The 21 block A
cases ran at R = 250 m where nothing yields, and the check they were
supposed to support was that the component reading and the pipeline
reading agree where the component does nothing. They cannot agree, for a
reason that has nothing to do with the model: the component figure is the
largest strain over the COMPONENT (1 D of length) and the pipeline figure
is the largest over the WINDOW (tens of diameters). Strain varies along
the pipe, and the largest value over a long stretch beats the largest over
a short stretch inside it, every time. The control could never pass and
would have been read as a defect in the program.

THE USER'S GROUND FOR DROPPING THEM IS DIFFERENT AND STRONGER: the program
is already benchmarked against the Abaqus cases, so a control embedded in
a training design is not where that confidence comes from. A control that
tests the window sizes rather than the physics adds cost and a standing
source of false alarm.

- **Effect on the design:** 21 cases and 0.35 core-hours out of 17,337 and
  196.7. The design becomes 17,316 cases in three sets with no block A, and
  `block` as a column goes with it unless something else needs it.
- **Effect on S1:** the 21 control rows already in the CSV are dropped with
  the re-run rather than kept.
- **NOT superseded:** item 32 and the `equil_*` columns remain the standing
  check that a row can be believed. Dropping the controls removes a
  comparison that never worked; it does not remove the evidence columns,
  which the user has explicitly kept.

---

### 38. The sweep spends most of its positions with the component nowhere near the roller

- **Raised:** 16 Oct 2026, by the user asking why the first row of the S1
  dataset carries 44 positions
- **Related step:** `sweep.sweep_length`, `CLEAR_BEFORE` / `CLEAR_AFTER`,
  `step_OD` in `propose_cases`
- **Status:** OBSERVED AND COSTED, NOT RULED ON. Nothing changed.

THE ARITHMETIC ON THAT ROW (case A00000, NPS 8, L_body = 1 D):

    component length                      0.219 m
    travel = L_comp + 1.0 + 1.0           2.219 m
    step   = footprint/4 = 0.25 x OD      0.055 m
    positions = travel/step + 1 + edges      44
    measured cost                         206 s

THE CLEARANCES ARE FIXED IN METRES AND THE COMPONENT IS NOT. `CLEAR_BEFORE`
and `CLEAR_AFTER` are 1.0 m each, chosen so the component starts clear of
the station and finishes clear of it. On a 40 D body at 24 in that is a
sensible fraction of the travel. On a 1 D body at 8 in the travel is TEN
TIMES the component length, so roughly 90% of the positions have the
component far from the station with nothing to measure, and about four of
the 44 have it actually over the roller.

WHY IT IS NOT OBVIOUSLY WASTE. The pipeline peak can sit away from the
component, so a position with the component clear is not measuring nothing
-- it is measuring the pipe. But those positions are near-duplicates of
each other: with the component far from SR2 the state barely changes from
one 55 mm step to the next, and the envelope takes the same answer 40
times.

THE OBVIOUS CHANGE, NOT MADE: scale the clearances with the pipe diameter
or the footprint instead of fixing them at 1 m. It would cut S1 hardest,
which is the set of short bodies, and S1 is 3780 of the 17,337 cases.

DO NOT CHANGE IT ON THIS REASONING ALONE. The envelope is sensitive to the
schedule -- `critical_shifts` exists because a whole-element step
undersampled the peak by 16% -- so a shorter travel has to be shown not to
move the answer before it is adopted, on the same footing as the mesh
convergence study of item 33. Measure first, then rule.

---

### 37. Cases that go over 2% strain must stop and be recorded as overstrained

- **Raised:** 16 Oct 2026, by the user
- **Related step:** `tools/study_simple.py::_sweep`; the `status` column;
  the 96 refusals of S1
- **Status:** RULED AND FULLY SPECIFIED, NOT YET IMPLEMENTED.

RULED: "When strains are over 2.0%, stop the runs and record as
overstrained (>2%) cases."

WHAT IT MEANS IN THE RUNNER. A sweep walks the component past the rollers
one position at a time and keeps the worst of them. Under this ruling the
sweep ABANDONS the remaining positions the moment a position reads over
2% strain, and the row is written with `status = overstrained` rather than
`ok`, keeping whatever was measured up to that point.

THE RECORDED PEAK IS THEN A LOWER BOUND, NOT A PEAK, and the file must not
pretend otherwise. We stop looking before the sweep is finished, so the
true maximum over the full passage is unknown and is at least the value
recorded. A surrogate trained on these rows as if they were converged peaks
would be fitting a censored number. They are a separate class: they say
"this configuration goes past 2% somewhere", which is the engineering
answer wanted, and they do not say where the maximum is.

WHY 2% IS THE RIGHT PLACE TO STOP. The J2 table runs to 5.26% plastic
strain and past that the model extrapolates -- which is where S1's absurd
refusals (strains in the thousands of percent) came from. 2% sits well
inside the table, so a case is stopped while the material model still
describes it rather than after it has left it. It should remove most of the
96 refusals by stopping those cases early instead of letting them run to a
bad solve. It also saves the most expensive rows in the design: a case
heading for a refusal currently pays for the whole sweep first.

ANSWERED BY THE USER, 16 Oct 2026. Three points, and they close the item's
specification:

1. THE 2% APPLIES TO THE PIPE, NOT THE BODY. The component body stays
   elastic with no limit -- its strain is still recorded, it just never
   stops a run. So the stiff short-body corner of the design survives,
   which it would not have if a body reading triggered the stop.
2. THE STRAIN IS THE ONE IN THE MEASURED WINDOW, which the user restated
   as 9 m beyond each end of the component. That is exactly the item 35
   window (`L_body/2 + spacing` from the centre, spacing = 9 m), so the
   stop criterion and the `P_*` columns read the SAME region and cannot
   disagree. The far sag is outside it and cannot stop a case.
3. THE TRIGGER IS ANY CONVERGED POSITION, not just the final worst one.
   The sweep stops at the first converged position whose pipe strain in
   that window exceeds 2%. "Converged" matters: a mid-iteration excursion
   in a solve that then settles is not a result and must not stop
   anything.

THE ROW IS RECORDED AS `Overstrained, >2%` -- ITS OWN STATUS, ruled by the
user on 16 Oct 2026 after I pointed out that putting it under `failed`
would overload that word. It is the right call and it removes the problem
rather than papering over it. `failed` keeps its single meaning: the
program could not solve this case, which is a defect to investigate.
`Overstrained, >2%` means the opposite -- the program solved it well
enough to know the answer is out of range, which is a RESULT. S1's 96
refusals were read as defects for weeks when part of the explanation was
almost certainly this. The status vocabulary is therefore:

    ok                  solved, full sweep, peaks are peaks
    partial             solved, fewer positions than planned
    Overstrained, >2%   stopped early on purpose; peak is a LOWER BOUND
    failed              could not be solved; no targets

THESE ROWS ARE STILL WORTH HAVING, and not as regression targets. The peak
in an overstrained row is a LOWER BOUND -- the sweep stopped before
finishing, so the true maximum is unknown and at least that value. What the
row does carry, exactly and usefully, is a yes: this configuration goes
past 2% somewhere in the window. That is a classification label, and a
surrogate that predicts WHETHER a configuration overstrains the pipe is
worth as much as one that predicts how much.

- **Affects:** the sweep loop in `tools/study_simple.py`, the `status`
  vocabulary in `run_ilssimple.py` and `make_csv.py` (which currently
  classifies ok / partial / failed), the legend of item 34, and the
  core-hour estimate -- stopping early makes the campaign cheaper by an
  amount that cannot be predicted until it is measured.

---

### 36. Column discipline: the dataset carries 23 columns that were never asked for

- **Raised:** 16 Oct 2026, by the user, reading the S1 header in a
  spreadsheet
- **Related step:** `FEATURES_ilssimple.csv`, `make_csv.py`, item 34
- **Status:** RULED, NOT YET IMPLEMENTED.

RULED, AND IT IS A STANDING RULE, NOT A ONE-OFF CLEAN-UP: "Discuss and
agree with me before adding columns." A column added on my own judgement is
a column the user has to discover in a spreadsheet and then ask about. The
default is now NO: a new column is proposed and agreed before it is
written, and the reason it earns its place is stated when it is proposed.

DROP THESE 19, agreed 16 Oct 2026:

    Pn_strain_pct            Pn_strain_x_OD          Pn_moment_knm
    Pn_moment_x_OD           Pn_strain_moment_gap_OD Pn_strain_shift_m
    Pn_moment_shift_m        Pn_n_elems              Pn_strain_at_edge
    Pn_moment_at_edge        P_strain_shift_m        P_moment_shift_m
    P_n_elems                P_strain_at_edge        P_moment_at_edge
    body_covers_shroud       span_over_footprint     active_SR2
    n_active

That is the WHOLE `Pn_*` block -- the second pipeline window at a fixed
10 D -- plus the pipeline's shift, element-count and edge-flag columns, two
derived geometry columns and two roller-detail columns, plus four of the
component's own (below) and five derived lay quantities (next paragraph).
99 columns becomes 71.

DROPPING `Pn_*` LEAVES ONE PIPELINE WINDOW, and the consequence should be
stated plainly: the surviving `P_*` window is fixed in METRES (item 35 now
sizes it L_body/2 + one 9 m spacing), so it still spans a different number
of diameters on each section. The 10 D window existed precisely so a fit
could choose a window fixed in diameters instead. That choice is now made
-- one window, sized off the component -- and if a later fit wants the
diameter-fixed view it must be re-run, not recovered from the file.

DROPPING THE `at_edge` FLAGS LOSES A VALIDITY SIGNAL. A set flag meant the
peak sat ON the window boundary, so the recorded location was the edge of
the search box rather than a real turning point in the pipe -- 189 rows
(5.3%) in S1. Without it a clipped location is indistinguishable from a
genuine one. Noted here rather than argued: the user has ruled, and item 35
widens the window, which should reduce the clipping.

KEEP THESE FOUR, confirmed by the user after I asked to reconsider:

    equil_resid_frac   equil_tol   n_unbalanced   equil_resid_max

They are not features. They are the record of whether the row can be
believed -- how far the worst position in that sweep missed force balance.
`equil_resid_max` is the ONLY column that saw the sliver mesh failure
(item 33): it drifted 176x worse as the mesh refined while every other
column looked healthy. A dataset without it looks equally healthy whether
it is or not.

DROP FIVE MORE, ruled 16 Oct 2026: `eps_pure_bend_pct`, `pitch_angle`,
`theta_stinger`, `sag_over_OD`, `lift_over_sag`. The user's ground is that
they can be derived, and that is exactly true -- every one is arithmetic on
columns that remain (OD, R, spacing, tension, lift_OD), computed by
`features()` to save a reader the formula. They cost a column each and earn
nothing a notebook cannot recompute in a line. Noted for the legend: the
formulas should go in it, so dropping the columns does not drop the
knowledge.

RULED 16 Oct 2026 ON THE COMPONENT EQUIVALENTS: keep `C_n_elems`, drop
`C_strain_shift_m`, `C_moment_shift_m`, `C_strain_at_edge` and
`C_moment_at_edge`. `C_n_elems` is how many elements the component was cut
into and is the direct check on the item 33 mesh ruling -- the column that
proves the mesh actually came out as ruled rather than as intended. The
drop list is therefore 23 columns and 99 becomes 76.

---

### 35. The P window is sized off the roller footprint; it must be sized off the component

- **Raised:** 16 Oct 2026, by the user
- **Related step:** item 31 (located peaks); `P_window_m` / `P_window_OD`;
  `run_ilssimple` passes `x_window`
- **Status:** RULED, NOT YET IMPLEMENTED. No runs pending the change.

RULED: "P_window shall be component length + 1 x roller spacing on both
sides of the component."

As built, the half-width from the component centre is
`footprint/2 + spacing` -- half the length of pipe the ROLLER touches, plus
one 9 m bay each side. The ruling replaces the footprint with the COMPONENT
length, so the window is the component plus one roller spacing beyond each
of its ends:

    half-width from centre = L_body / 2 + spacing          (spacing = 9 m)

CONFIRMED BY THE USER, 16 Oct 2026. The ruling was ambiguous between this
half-width and `L_body + spacing` -- a window two component lengths wide
plus the bays, which on a 40 D body is 20 diameters of pipeline further out
-- and the user confirmed the narrower reading above: the component, with
one roller spacing beyond each of its ends.

WHY IT MATTERS. The footprint is what the ROLLER touches and it varies with
radius and section independently of the component -- so the present window
is sized by the stinger geometry, not by the thing being studied. Two cases
with the same component and different radii get different search boxes,
which puts a stinger effect into a component target. Sizing it off L_body
removes that.

IT DOES NOT FIX THE UNITS PROBLEM. The 9 m spacing is a fixed LENGTH, so
the window is still much wider in diameters on a small pipe (42 D at 8 in)
than a large one (15 D at 24 in). The `Pn_*` columns at a fixed 10 D exist
for that reason and are unaffected by this ruling. Whether both windows
stay is a separate open question put to the user.

- **Affects:** `surrogate/ilssimple/run_ilssimple.py` (the `x_window`
  argument), `FEATURES_ilssimple.csv` (`P_window_m`, `P_window_OD`),
  `tools/study_simple.py` docstrings, and every `P_*` column of a re-run
  dataset. S1's existing `P_*` columns were measured on the old window.

---

### 34. The dataset has no legend -- the column names are not readable on their own

- **Raised:** 16 Oct 2026, by the user, who could not find the peak strain
  and peak moment columns in the S1 CSV although they were there
- **Related step:** `make_csv.py`, `FEATURES_ilssimple.csv`
- **Status:** RULED, NOT YET IMPLEMENTED.

RULED: "Add a legend file explaining the meaning of columns."

TWO SEPARATE FAULTS MADE THE TARGETS INVISIBLE, and the legend only
answers the second.

1. THE HEADER IS NOT ON LINE 1. `make_csv` writes a `#` provenance banner
   first -- which shards, how many refusals -- and a spreadsheet takes that
   line as the header. Every real column name then sits one row down and
   the sheet reads as scrambled. The banner must move to the sidecar (the
   `.schema.json` already carries all of it) and the header must be line 1.
2. THE NAMES ARE CRYPTIC. `C_strain_pct` is the peak strain on the
   component body and `C_strain_x_OD` is where that peak is. Nothing in the
   name says "peak", "component" or "position". `P_` is the pipeline over
   the roller-bay window and `Pn_` the same over a fixed 10 D window, which
   no reader could infer.

THE LEGEND. A standalone file -- one row per column, in file order, with
the plain-English meaning, the unit and the sign convention -- written
beside the dataset by `make_csv` so it cannot drift from the columns it
describes. `FEATURES_ilssimple.csv` is the column CONTRACT and already
holds much of this text, but it is a design document ordered for the
designer, not a reader's key, and it is not shipped with the CSV.

RULED 16 Oct 2026 -- RENAME THE TARGET COLUMNS. The user asked for
`comp_peak_strain_pct`, `comp_peak_strain_x_OD`, `comp_peak_moment_kNm`,
`comp_peak_moment_x_OD` by name, could not find them, and ruled the rename
when told they existed as `C_strain_pct`, `C_strain_x_OD`, `C_moment_knm`
and `C_moment_x_OD`. The pipeline columns take the matching treatment; with
the `Pn_*` block dropped (item 36) there is one pipeline window to name, so
`pipe_peak_strain_pct`, `pipe_peak_strain_x_OD`, `pipe_peak_moment_kNm`,
`pipe_peak_moment_x_OD`. A legend makes cryptic names legible; plain names
make the legend a convenience rather than a necessity, and both are ruled.

THE RENAME REACHES FURTHER THAN THE CSV. The same names are written by
`run_ilssimple._targets`, read by `summarise_trial`, listed in
`FEATURES_ilssimple.csv`, and quoted throughout `RESULTS_S1.md` and
`README.md`. They must move together or the column contract check fails on
the first row of the re-run.

MUST STATE THE SIGN CONVENTION. Every `*_x_OD` is a signed distance in
diameters from the component centre, positive toward the vessel. The sign
is the only thing carrying WHICH END the peak is at, so a legend that omits
it loses half the information in the column.

---

### 32. `sweep.repose` at shift 0 does not reproduce what the sweep solved

- **Raised:** 15 Oct 2026
- **Related step:** `sweep.run` / `passage_model` / `repose`; the ILS-SIMPLE
  equilibrium column
- **Status:** Measured and bounded. It corrupts an EVIDENCE column, not a
  target. Not a blocker for the ILS-SIMPLE campaign; the exclusion it
  appeared to justify is switched OFF.

A vertical equilibrium residual computed by pairing a `sweep.repose`
problem with the sweep's own result reads 1.47e-01 (8 in), 1.39e-01 (16 in)
and 4.11e-01 (24 in) AT POSITION 0 ONLY, against 1.93e-07 to 3.44e-05 at
every later position of the same passage, with `seeded` False throughout.

**IT IS THE PAIRING, NOT THE SOLVE, and three measurements say so.**

1. The same GD-Simple through `slide.passage` -- which returns the
   per-position problems the solve actually used -- gives position 0 a
   residual of **4.25e-05**: applied 656.6 kN, slots -650.4, anchor -6.2.
   It balances.
2. Position 0's reactions are the TEXTBOOK conformed-arc values, not a
   degenerate set: SR3 = SR4 = SR5 = 102.2 kN against
   T.dtheta = 981 kN x (9/85) = 103.8 kN. It is the cleanest state in the
   passage.
3. The plain campaign measures its residual AT shift 0 on 1118 of its 1518
   rows (`equil_at_shift` = 0.0) with a median of 9.24e-4 and a maximum of
   2.27e-2, because it pairs `problems[gov.index]` with `gov.result` -- a
   result with its own problem.

So a reading of "position 0 is the unrelaxed start state and must be
excluded from the envelope" was WRONG, and the exclusion built on it is
disabled rather than shipped. Had it gone in, every case would have lost a
sound position on a bad measurement.

**WHAT IS NOT YET KNOWN** is why the re-pose and the solve disagree at
shift 0 and nowhere else. The re-posed model is consistent across shifts --
applied is 783.1 kN at every position -- so the difference is in what the
POSITION 0 RESULT reports: its reactions sum 115 kN short, 14.7% of
applied, with the same 11 stations engaged and `anchor_reactions` present.
One candidate worth checking first is load staging: if the first position's
result is the last converged increment of a ramped application rather than
the fully loaded state, reactions short by one increment is exactly the
shape of this. `sweep.run` solves position 0 from virgin state; later
positions continue from the one before (mode A).

**WHY IT IS NOT URGENT.** The TARGETS are unaffected. Strains and moments
come from `position.result`, the solve's own output; the re-posed problem
supplies only the element-index-to-s mapping, which is a property of the
MESH and identical at every shift. What was wrong is one evidence column,
`equil_resid_frac`, and only on rows whose envelope sits at shift 0 -- four
of the twenty in the trial.

**UNTIL IT IS FIXED**, `run_ilssimple.py` measures the residual at every
position and excludes none (`EQUIL_TOL = math.inf`), so the evidence lands
on the row and no reported number moves on an unsettled basis.

---

### 28. Coordinate system is LEFT-HANDED (x right, y down) -- consequences for the solver

- **Raised:** 22 Aug 2026, 13:47 +05:30
- **Related step:** item 26 (the y-down decision itself); solver design
- **Status:** Question raised, assessment below. NOT a blocker, but the
  specific risk areas must be checked when the solver is written.

With x positive to the RIGHT and y positive DOWN, `x_hat cross y_hat` points
INTO the page, so this is a LEFT-HANDED frame in the usual convention.

**Assessment: not a problem for 2D beam FEA, PROVIDED it is consistent.**
Local element stiffness matrices are derived in each element's OWN local
frame, and the local->global transform is built from direction cosines
computed from actual node coordinates -- both work regardless of global
handedness. Strong empirical support: the OLD code already worked in
y-down (`slay_overbend_v1_50.py` L494) and its results were validated
against Abaqus.

**Where it DOES bite -- check these explicitly when writing the solver:**
1. **Rotation / moment sign.** Positive rotation about +z now appears
   CLOCKWISE on screen rather than counter-clockwise. Any DOF ordering
   (ux, uy, theta) must state which sense theta is positive in.
2. **Borrowed formulas.** Any expression lifted from a textbook or paper
   assuming right-handed axes needs its signs checked, not copied.
3. **Cross-product-derived quantities.** Curvature sign, and anything
   using a 90-degree rotation such as `n = (-t_y, t_x)`, flips sense.
   NOTE this is already live: the outward normal used on the stinger is
   `n_hat = (-sin th, -cos th)`, which gives (0,-1) = toward the surface
   at th=0 -- correct ONLY because the tangent is taken pointing toward
   the stinger tip. Reverse the tangent and the normal silently inverts.
4. **Strain/stress extreme-fibre sign.** Which fibre is "top" flips.

**Mitigation:** state the rotation sense in the solver's own glossary
(item 17 already requires a glossary per module), and add a sign
regression test -- e.g. a simply-supported beam under known load, checking
the sag direction and moment sign come out as expected.

### 27. Plotter must consume model data, never generate geometry

- **Raised:** 22 Aug 2026, 13:47 +05:30
- **Related step:** the unified plotter; items 22/26
- **Status:** PRINCIPLE AGREED. Plotter rewrite deferred until more
  components are migrated.

**The rule:** the plotter takes NODAL COORDINATES, STRUCTURAL LINES and
GEOMETRY LINES from the modeller or solver and draws them. It does NOT
compute geometry of its own.

**The failure this rule exists to prevent, found 22 Aug 2026.**
`plot_stinger.py` drew the "pipe centreline" using the STINGER ARC
FORMULA (`-R*sin(th)`, `R*(1-cos(th))`) -- i.e. it ASSUMED the pipe
conforms perfectly to the arc and drew that. Nothing computed that shape:
there is no mesh and no solver yet. Worse, even a real analysis would not
give it, because the pipe spans BETWEEN rollers -- it bridges, sags and
lifts off, touching the arc only at contact points. Deviation between
supports is precisely what the model exists to capture. The same figure
also rotated GD-ST onto the local arc tangent, which is its
POST-DEFORMATION orientation, not its as-built one.

`build_geometry_model.py` had this right (straight model on an arc-length
axis, with the draped view explicitly labelled context); `plot_stinger.py`
is where the line was crossed.

**At the geometry stage the honest content is:** stinger arc = geometric
INPUT (roller locus); roller positions = known; pipeline UNDEFORMED =
straight; pipeline DEFORMED = UNKNOWN until the solver runs.

- **To do at rewrite:** relabel the arc as the roller locus / target
  configuration, keep the pipe straight, stop pre-rotating components onto
  the arc, and drive everything from `geometry_nodes()` /
  `structural_nodes()` / `geometry_lines()` / `structural_lines()` rather
  than from formulas held in the plotter.

### 26. SIGN CONVENTION CONFLICT -- component_spec was built y-UP, everything else is y-DOWN

- **Raised / decided:** 22 Aug 2026, 12:34 +05:30
- **Related step:** every component; the plotter; eventually the solver
- **Status:** DECIDED -- adopt y-POSITIVE-DOWN throughout. Fix
  `component_spec.py` to match, not the other way round.

**The conflict, verified before deciding:**

| source | convention |
|---|---|
| `SLAY_PLOT_STYLE_v2.md` (Coordinate System, CRITICAL) | y positive = DOWN (toward seabed) |
| `slay_overbend_v1_50.py` L494 | y positive = DOWN ("X positive LEFT; Y positive DOWN") |
| `component_spec.py` AS BUILT | y positive = UP |

Concretely: `OffsetShroud.contact_at().y = -0.4064` and
`BaseStructure.y_bottom = -0.72` -- both NEGATIVE for surfaces BELOW the
pipe. Under the plot-style convention those must be POSITIVE.

**Provenance -- this was an assistant error, not an inherited one.** The
y-UP convention was introduced in the GD-TP glossary early in the
dataclass work and carried through GD-TT, GD-SH and GD-ST without being
checked against the existing analysis code -- even though L494 had already
been read earlier in the same session, while unsuccessfully trying to
derive the `dn` formula. That failed derivation is plausibly connected.

**DECISION: y-positive-DOWN wins.** Reasons: it is what the validated
analysis code and all existing plotting infrastructure already use; it is
one file to change rather than two plus a document; and depth increasing
downward is natural for a stinger.

**ALSO DECIDED: build the stinger geometry directly in the target
coordinate system** rather than analysing in one system and flipping for
plots. The plot-style doc contains a worked example of why analyse-then-
flip is dangerous: a whole CRITICAL section warning that `roller_offsets`
must be NEGATIVE for a shroud, because the radial normal points mostly
downward so a positive offset pushes the pipe DOWN THROUGH the roller.
That warning exists only because a sign has to be reasoned about at the
point of use instead of falling out of the geometry.

**Scope of the change:** inverts `contact_at().y`, `y_near`/`y_far`,
`y_top`/`y_bottom`, the geometry-node y values, every glossary sign note,
and `render_geometry_line`'s overlay. Cheap now, at four components
migrated; expensive once the mesher and solver sit on top.

- **Blocks:** GD-ST merge; any further component migration; the unified
  plotter (a plotter cannot reconcile two opposite conventions -- the
  convention must be settled first, then the plotter simply draws it).

### 25. Named connection systems (F1/F2/F1D/F2D/PS/PSD) -- confirmed patterns + slot parameters

- **Raised / confirmed:** 22 Aug 2026, 11:58 +05:30
- **Related step:** item 11 (per-side connector lists), item 8 (connector
  stiffness), GD-ST and GD-SB dataclasses
- **Status:** Patterns CONFIRMED by user. Slot-position parameters agreed.
  Implemented in `connection_systems_proposal.py` (proposal, not merged).

**Slot order (Set 2):** 1 = outer-L, 2 = inner-L, 3 = centre,
4 = inner-R, 5 = outer-R.

| system | slot 1 | slot 2 | slot 3 | slot 4 | slot 5 | connectors |
|---|---|---|---|---|---|---|
| F1  | -- | -- | F | -- | -- | 1 |
| F2  | -- | F  | -- | F | -- | 2 |
| F1D | D  | -- | F | -- | D | 3 |
| F2D | D  | F  | -- | F | D | 4 |
| PS  | -- | P  | -- | S | -- | 2 |
| PSD | D  | P  | -- | S | D | 4 |

**Note on the D variants:** "D" adds TWO connectors, one at each OUTER
slot -- not one. So F1->F1D goes 1->3 connectors and F2->F2D goes 2->4.
That is a larger structural difference than the naming suggests, and F2D
has NOTHING at slot 3.

**Connector elements are 2-NODE elements.** The PIPE-side node is ALWAYS
Fixed. The EA-side node carries the type (F / P / S / D).

**Slot positions come from TWO parameters:**
- `P_c1` -- span between slot 2 and slot 4 (the interior pair)
- `P_c2` -- offset from slot 2 out to slot 1 (and slot 4 out to slot 5)

Slot 3 is the centre by definition; slots 1/5 are placed RELATIVE to 2/4
rather than independently, so symmetry holds by construction instead of
depending on the user entering four numbers that happen to be symmetric.

Defaults tied to frame width so they scale: `P_c1 = L_top/3`,
`P_c2 = L_top/6`. VERIFIED these reproduce item 11's
evenly-spaced-excluding-endpoints layout EXACTLY (identical to 1e-12), so
the named-system parameters and item 11's explicit list agree by default
and diverge only if deliberately set apart.

**CORRECTION recorded -- a false lead worth not repeating.** Before the
patterns were confirmed, `GDSB_DEFAULT_CONNECTION_SYSTEM =
(None,'P','S',None,None)` was read as evidence that it WAS the PS system.
It is not: real PS puts S at slot 4, GDSB_DEFAULT puts it at slot 3.
`GDSB_DEFAULT` is genuinely not one of the named systems -- exactly as its
own docstring already stated. The docstring should have been trusted over
the apparent pattern match.

**EA-SB USES THE SAME CONNECTOR CONVENTIONS** (user, 22 Aug 2026). The
table above, the 2-node element rule, and the `P_c1`/`P_c2` slot
parameters all apply to `BaseStructure` as well as `TopStructure`. NOT YET
APPLIED to EA-SB -- to be corrected when GD-SB is migrated. `GDSB_DEFAULT`
should be revisited at the same time, being an informal pattern that
predates these confirmed systems.

- **Blocks:** GD-ST merge (needs these systems wired in place of
  `ConnectorLocations`/`ConnectionSystem`); GD-SB migration.

### 23. Taper meshing needs GRADING -- and the graded zone does NOT fit inside the component

- **Raised / decided:** 21 Aug 2026, 17:23 +05:30
- **Related step:** mesher design; GD-TT dataclass
- **Status:** Mesh grading AGREED as the solution. The overrun finding
  below is quantified and must be honoured by the mesher.

**The problem, quantified.** GD-TT default: `L_taper = n*dr = 0.126 m`
against a default element of `2*OD = 0.8128 m`.

| t_comp | n | L_taper | vs elem | L/OD |
|---|---|---|---|---|
| 30 mm | 4 | 0.036 m | 0.04x | 0.08 |
| 52.5 mm (DEFAULT) | 4 | 0.126 m | 0.16x | 0.27 |
| 75 mm | 4 | 0.216 m | 0.27x | 0.42 |
| 100 mm | 8 | 0.632 m | 0.78x | 1.12 |

EVERY case in the range is shorter than one default element. The DEFAULT
case (0.126 m) sits BELOW the 0.184 m sliver the old code documents as
having "made one case fail to converge entirely, and shifted another
case's peak strain by +30% from pure numerical artefact".

Three distinct problems, not one:
1. Transverse stiffness scales as `EI/L^3`, so a 6.45:1 length ratio
   becomes a 268:1 stiffness ratio between adjacent elements. Standard
   grading guidance caps adjacent size ratios at 1.5-2.0.
2. At `L/OD = 0.27` the element is ~4x stubbier than the pipe is wide --
   well outside Euler-Bernoulli slenderness.
3. Worst exactly where accuracy matters most: `L_taper = n*dr`, so a THIN
   component at the MINIMUM code taper gives the SHORTEST taper, and the
   taper is the geometry the strain-concentration argument is about.

**Honest provenance:** this is partly CREATED by the rebuild being more
rigorous than the old code. Forcing mandatory nodes at all six GD-TT
stations is what produces the sliver; the old code snapped fewer points
and got coarser-but-better-conditioned elements. A trade-off surfaced by
the rebuild, not a pre-existing bug.

**DECISION: mesh grading.** Step element sizes gradually (<= 2x per step)
approaching the taper rather than dropping one short element between two
long ones.

**CRITICAL CONSEQUENCE -- the graded zone does not fit.** Grading from a
0.063 m taper element back to 0.813 m global at 2x per step needs
0.882 m of run-up PER SIDE (`0.063 -> 0.126 -> 0.252 -> 0.504 -> 0.813`):

| side | available | needed | result |
|---|---|---|---|
| outboard (NIB) | 0.250 m | 0.882 m | overruns 0.632 m PAST THE WELD into plain pipe |
| inboard (body half) | 0.508 m | 0.882 m | overruns 0.374 m PAST BODY CENTRE |

Total grading + taper zone = 2.016 m against a component only 1.768 m
long. The graded region NECESSARILY spills outside the component both
ways, and the two inboard zones overlap through the body centre -- so in
practice the whole GD-TT span plus ~0.63 m of plain pipe beyond each weld
ends up refined. That is acceptable (refining a whole component is normal
practice; element count stays small) but it means:

**THE MESHER MUST BE PERMITTED TO GRADE OUTSIDE A COMPONENT'S OWN
EXTENT.** A mesher treating component boundaries as hard limits on
refinement cannot satisfy both `min_elements` and `max_size_ratio`, and
will silently pick one -- reintroducing the sliver or smearing the taper,
with no error raised either way.

- **Blocks:** mesher design; the element-length policy when any tapered
  component is present.

### 24. Components carry MeshAdvice and ContactAdvice for the mesher/solver

- **Raised / agreed:** 21 Aug 2026, 17:23 +05:30
- **Related step:** item 23 (the case that motivated it), item 22
  (dataclass framework)
- **Status:** AGREED, implemented in
  `mesh_contact_advice_proposal.py` (proposal, not yet merged).

Components carry ADVISORY structures FOR the mesher and contact solver.
Advisory, not prescriptive -- `component_spec` still does not mesh
anything (the boundary held throughout this rebuild). The component
declares what it knows about ITSELF that the mesher would otherwise have
to infer or guess.

**`MeshAdvice`:** `min_elements`, `max_size_ratio` (default 2.0),
`target_elem_len`, `note`. The mesher may override any of it but SHOULD
LOG when it does -- silently ignoring a `min_elements` request is exactly
how item 23's taper problem reappears unnoticed.

**`ContactAdvice`:**
- `normal_is_collinear_with_offset` -- item 21's discriminator. Recorded
  as position-dependent WITHIN a component (GD-SH: True on the flat,
  False on the tapers), so it cannot be a single per-component constant.
- `requires_node_at_contact` -- almost always False, see below.
- `arm` is STILL RETURNED even when the moment is zero. User decision
  (21 Aug 2026): keep it unused for now, because if ROLLER FRICTION is
  added later the contact force is no longer purely normal, the
  collinearity argument breaks, and the arm becomes load-bearing.

**`NodePriority` (MANDATORY / PREFERRED) -- and the useful negative
finding behind it:** CONTACT DOES NOT REQUIRE A NODE AT THE CONTACT
POINT. The sliding formulation places contact at a VIRTUAL PARAMETRIC
POINT inside an element (`slide_coeffs_x`) and distributes the constraint
to the two bracketing nodes by shape functions, so a roller may sit
anywhere along an element and forcing a node there buys nothing.

Node placement is therefore driven ONLY by SECTION/SLOPE
DISCONTINUITIES, never by contact -- consistent with item 4 (only
section-changing components need snapping; a shroud does not, because its
contact offset is evaluated continuously).

- **Blocks:** nothing -- ready to fold into the dataclasses.

### 22. Node/line interface: DERIVED from parameters, not stored -- plus the per-component line table

- **Raised / agreed:** 21 Aug 2026, 14:48 +05:30
- **Related step:** supersedes/clarifies item 20's storage rule wording;
  implements item 15's four-list framework; feeds directly into the
  dataclass work
- **Status:** AGREED. Ready to build dataclass details against.

**CORE DECISION: parameters stay authoritative; nodes and lines are
DERIVED ACCESSORS, not stored fields.**

    component.geometry_nodes()      # derived from V/L1/L2, or OD_comp, ...
    component.structural_lines()    # derived, possibly multi-segment

Every consumer -- mesher, plotter, contact resolution -- sees the uniform
node/line interface. Change `t_comp` and the nodes change automatically,
with no possibility of drift.

Reason storing nodes as fields was rejected -- it would break four things
already established:
- **Validation:** `n >= 4`, `L_NIB >= NIB_min`, `V >= OD_pipe/2` are
  parameter-level rules. A raw node list cannot express them, so they
  would stop being enforceable at construction.
- **`default_for(pipe)`:** `2.5 * t_pipe` scales to a different pipe; a
  hardcoded node list does not.
- **FREE/DERIVED discipline:** nodes are coordinates, not design
  variables. Storing both allows `t_comp` and the node list to disagree.
- **Single source of truth:** the exact failure class eliminated three
  times already this rebuild (`STD_PIPELINE` vs `config.py`,
  `envelope_at` vs `contact_at`, item 20's geometry-line rule).

**CustomComponent -- the one genuine exception, as a SEPARATE CLASS.**
Where there are no parameters to derive from, nodes ARE the definition:

    class CustomComponent(Component):
        geometry_nodes: list[tuple[float, float]]   # STORED -- is the definition
        geometry_lines: list[...]                   # STORED
        structural_lines: list[...]                 # STORED

Kept a separate class rather than a mode/flag on the existing ones, so the
six GD- components never lose validation and scaling, while custom shapes
are fully supported. The type itself states which contract applies.

**Item 20 wording clarification.** Item 20's rule ("store a geometry line
only when the contacting shape is not concentric") is loose in light of
the above. More precisely: geometry lines are ALWAYS derived from
parameters. What varies is whether a component has its OWN DISTINCT
geometry line (GD-SH, GD-ST, GD-SB, from their own parameters) or SHARES
THE PIPELINE'S (GD-TP, GD-TT, GD-PIP, derived from the section already
stored). Intent unchanged; the wording should not imply GD-SH stores raw
coordinates.

**AGREED PER-COMPONENT TABLE:**

| component | geometry line | structural line | geom line owns contact? |
|---|---|---|---|
| Pipeline | own | own | yes |
| GD-TP / GD-TT / GD-PIP | shares pipeline's | shares pipeline's | yes (via pipeline) |
| GD-SH | OWN | PIPELINE'S | yes |
| GD-ST | own | own | NO -- shape only |
| GD-SB | own | own | yes (via connector) |
| CustomComponent | stored placeholders | stored placeholders | declared |

**Two corrections applied to the first draft of this table, both
important:**

1. **GD-SH is not "no structural line" -- it is "no structural line OF ITS
   OWN".** Its `structural_line_id` must be set EXPLICITLY to `pipeline`,
   not left empty/null. If null, the solver must ask "is this a shroud?
   then use the pipeline" -- reintroducing exactly the branching item 19
   exists to remove. Set explicitly, the shroud stops being a special
   case: three components (GD-TP/TT/PIP, GD-SH, GD-ST/SB) resolve through
   one uniform lookup with no conditionals.

2. **GD-ST's geometry line never owns contact.** Geometry lines serve TWO
   distinct purposes -- (a) bounding surface / drawing the shape, and
   (b) contact surface identification. GD-ST's rectangle serves only (a);
   `contact_at()` returns None always (Sec.6.3 -- it sits above the pipe).
   So GD-ST and GD-SB both HAVE geometry lines but they do different
   JOBS. This must be a QUERYABLE PROPERTY, not folklore -- otherwise
   something will eventually iterate all geometry lines looking for
   contact candidates and wrongly include GD-ST's.

- **Blocks:** nothing -- this is the agreed basis for the dataclass work.

### 21. Moment arm arises from NORMAL-vs-OFFSET collinearity, not from component type

- **Raised / reasoned:** 21 Aug 2026, 10:38 +05:30
- **Related step:** revises item 19's open sub-question about `load_path`;
  affects contact-load transfer for every component
- **Status:** FIRST-PRINCIPLES REASONING, NOT VERIFIED AGAINST WORKING
  CODE. See the caveat below before relying on this.

**IMPORTANT CAVEAT.** `arm` is computed for every component in
`component_spec.py` (`arm=abs(y)`, at L394, L496, L587, L859, L920) but is
CONSUMED NOWHERE -- grep of `slay_sliding_v0_5.py` finds only one mention,
inside a prose comment (L855). It is currently metadata only. So there is
no working implementation to check the reasoning below against; it is
design-stage analysis, not observed behaviour.

**The distinction that matters: geometric offset is NOT the same as a
moment.** A moment arises only when the contact force's LINE OF ACTION
does not pass through the structural line's neutral axis at that section.
If the force is collinear with the offset, `r x F = 0` and the moment is
zero regardless of how large the offset is.

**Why GD-TP / GD-TT need no arm (and adding one would be WRONG):** the
section is concentric, so the contact normal is radial -- along the line
from roller centre through pipe centre. That line passes THROUGH the
neutral axis. Geometric arm is `OD_comp/2`; moment is ZERO. Group 1 is
not "no arm because we ignore it", it is "no moment because the physics
gives zero". Second, independent reason for pipe-shaped components: the
beam element IS the pipe, and standard beam theory already accounts for
load at the outer fibre via the section properties -- an explicit arm
would double-count.

**Correction to an earlier statement made in the same session:** GD-SH was
described as uniformly "offset surface, arm applied at the pipe element".
That is too broad. On the shroud's FLAT deep section the same
collinearity argument applies (normal perpendicular to the flat bottom,
offset vertical, force passes through the centreline) -- so the moment is
zero there too. The genuinely non-zero case is the TAPERS, where the
surface is inclined, the normal tilts away from radial/vertical, the line
of action misses the neutral axis, and a real moment appears. GD-SH is
therefore position-dependent WITHIN one component: zero on the flat,
non-zero on the tapers.

**Where the arm is unavoidable -- GD-SB (and GD-ST):** force enters at the
trapezoid bottom and must route through connectors at discrete x
positions, offset by `P_vt + P_v`. There is no collinearity to cancel it.
This is the case `LoadPath.CONNECTOR` exists for, and where dropping the
arm loses the elevation effect the component exists to produce.

**Restated by CAUSE rather than by component:**

| situation | moment | examples |
|---|---|---|
| force collinear with offset | zero | pipeline, GD-TP, GD-TT, GD-PIP, GD-SH flat section |
| surface inclined, normal tilts | non-zero | GD-SH tapers |
| force routed through a connector | non-zero, mandatory | GD-ST, GD-SB |

**Consequence for item 19's open sub-question.** The discriminator for
whether an arm applies is NOT the component type, and NOT `load_path` as
currently valued -- it is whether the contact normal is collinear with the
offset AT THAT x. `load_path` cannot express this on its own, because
GD-SH is `PIPE_ELEMENT` throughout yet needs a moment on its tapers and
none on its flat. Any design that keys "apply arm?" off `load_path` alone
will get GD-SH wrong in one direction or the other.

- **Needs verification before coding:** the collinearity claims above are
  geometric reasoning, not measured. Worth a numerical check (e.g.
  compare a GD-TP case solved with and without an explicit arm -- if the
  reasoning holds, results should be identical, not merely close) before
  this is built into the rebuild.
- **Blocks:** the contact-load transfer rule; item 19's `load_path`
  decision.

### 20. GD-PIP outer pipe: concentric, with its own input parameters (closes the Sec.5.8 gap)

- **Raised / agreed:** 21 Aug 2026, 09:56 +05:30
- **Related step:** item 19 (contact ownership), item 15 (geometry vs
  structural lines), and the geometry-line storage rule agreed alongside
  this item (see below)
- **Status:** Agreed in principle, not yet coded.

**GEOMETRY-LINE STORAGE RULE agreed in the same discussion (applies to
ALL components, logged here as it is where it was settled):**

> Store an explicit geometry line ONLY when the contacting shape is not
> concentric with its structural line. Otherwise derive it.

| component | shape vs structural line | geometry line |
|---|---|---|
| Pipeline, GD-TP, GD-TT | concentric circle, radius `OD_comp/2` | DERIVED |
| GD-PIP (inner AND outer, per this item) | concentric | DERIVED |
| GD-SH | offset surface, own V/L1/L2 | STORED |
| GD-ST | own rectangle footprint | STORED |
| GD-SB | own trapezoid | STORED |

Rationale: for pipe-shaped components the outer surface is FULLY
determined by the section already stored (`y = -OD_comp/2`, and
`OD_comp` itself derives from `t_comp`). Storing a geometry line would be
storing a derivable quantity -- a second source of truth that drifts the
moment `t_comp` changes. GD-TT makes it concrete: its OD varies along the
tapers, so a stored line would have to track `n`, `dr`, `L_taper`, all
already stored. Storage differs by component; the INTERFACE does not --
`contact_at(x)` already answers uniformly for both kinds, so consumers
never branch. This also resolves item 15's Q3: not a shorthand flag for
"same", just ABSENCE, with the interface filling the gap.

**GD-PIP DECISION: the outer pipe IS concentric with the inner pipe.**
This closes the gap documented at Sec.5.8 (and recorded in
`component_spec_reference.md`) that the outer pipe's radial extent was
undefined and therefore could not claim contact ownership. Being
concentric, its geometry line is DERIVED like any other pipe-shaped
component -- no explicit storage needed.

**New input parameters required on `PipBulkhead`:**

| parameter | notes |
|---|---|
| outer pipe OD | new -- nothing equivalent exists today |
| outer pipe WT | new -- nothing equivalent exists today |
| outer pipe length | REPLACES the current derived `L_outer` |
| origin location | maps to existing `x_interior_R` / `x_interior_L` |
| direction | vessel side / catenary side / bi-directional |

**Changes to existing code this implies (verified against
`component_spec.py` L603-638):**
- `L_outer` is currently a DERIVED property fixed at `pipe.OD_pipe` (1D,
  Sec.5.2). It becomes a FREE input. This is a real behaviour change, not
  a rename -- any case relying on the fixed 1D length changes.
- `variant` is currently DERIVED ('R'/'L'/'B') from which of
  `x_interior_R`/`x_interior_L` is set. Direction now becomes an explicit
  input parameter, and should use the semantic names (vessel side /
  catenary side / bi-directional) rather than geometric R/L -- consistent
  with item 17's naming principle.
- Once `OD_outer` exists, the outer pipe CAN own contact where it is
  present (its surface at `-OD_outer/2` is deeper than the inner pipe's
  `-OD_comp/2`), so `contact_at()` must account for it. Today
  `PipBulkhead.contact_at()` covers the inner pipe only.

**UNVERIFIED -- needs confirmation before coding.** The mapping from the
existing R/L naming to the new semantic naming is INFERRED, not
confirmed: from `slay_overbend_v1_50.py` L493-494 ("Stinger on LEFT,
vessel deck on RIGHT", "X positive LEFT"), vessel rollers sit at positive
x and stinger/catenary at negative x, and `x_structural_R = centre_x +
x_interior + L_outer` advances positive. That implies R = vessel side,
L = catenary side. Confirm before relying on it -- a silent swap here
would place the outer pipe on the wrong side.

- **Blocks:** `PipBulkhead`'s field set; `PipBulkhead.contact_at()`
  extension to cover the outer pipe; regeneration of `detail_gd_pip-r.png`
  once coded.

### 19. Contact-point ownership must resolve to a STRUCTURAL LINE, not just a component

- **Raised / agreed:** 20 Aug 2026, 17:20 +05:30
- **Related step:** extends item 18 (envelope_at -> Assembly.contact_at);
  resolves part of item 15's Q1 (geometry<->structural line
  correspondence)
- **Status:** Design agreed, not yet coded.

**The gap.** `Contact` (verified, `component_spec.py` L211-222) already
carries:
- `y` -- offset from pipe C/L
- `owner` -- item code owning the surface (e.g. 'GD-SH', 'GD-TP', 'pipe')
- `load_path` -- PIPE_ELEMENT or CONNECTOR
- `arm` -- moment arm about the pipe C/L

So COMPONENT-level ownership already exists. What item 15's four-list
framework now additionally requires is the next level down: WHICH
GEOMETRY LINE of that component presents the surface, and WHICH
STRUCTURAL LINE that geometry line is paired to -- i.e. which structural
element actually receives the contact penalty. With multiple components
assembled at the same station and only one being lowest, "the pipe" is no
longer a sufficient answer.

**Where it belongs -- three questions, and they do NOT all share an
owner:**

| # | question | owner | status |
|---|---|---|---|
| 1 | which COMPONENT owns the surface at x? | `Assembly.contact_at()` | already done (`owner`) |
| 2 | which GEOMETRY LINE, and which STRUCTURAL LINE does it pair to? | same call -- component-internal fact | THE GAP |
| 3 | which mesh ELEMENT / DOFs at that x? | the mesher | correctly excluded |

**DECIDED: Q1 and Q2 together in the envelope/contact module; Q3 stays
out.**

Reason Q1+Q2 must stay together: both need the same ownership
resolution. Splitting them means two modules independently working out
"which component is lowest here" -- the exact duplication item 18 exists
to eliminate. Q2's answer is one lookup away from Q1's once the owner is
known.

Reason Q3 stays out: it needs mesh knowledge (element indices, DOF
numbering), and `component_spec.py`'s stated boundary is that it owns no
mesh or FEA-facing geometry. Putting element resolution there would
breach the separation held throughout this rebuild.

**PLANNED UPDATE to the envelope/contact module:** extend `Contact` with
two fields --

    geometry_line_id: str      # which geometry line of `owner` presents
                                # this surface
    structural_line_id: str    # which structural line receives its load
                                # (item 15 pairing)

Handoff then becomes clean: `contact_at(x)` answers WHAT surface, WHOSE,
WHICH STRUCTURAL LINE, WHAT ARM -- and the mesher takes
`structural_line_id` + x and resolves it to actual element DOFs, exactly
as `slide_coeffs_x` already does for the pipe today.

**Open sub-question this raises:** `load_path` becomes partly redundant
once the line pairing exists -- PIPE_ELEMENT would mean "structural line
IS the pipeline's own", CONNECTOR would mean "structural line belongs to
a component, reached via a connector". Decide whether `load_path` stays
as a convenience flag or is derived from the pairing. Not resolved.

- **Blocks:** `Contact`'s final field set; the mesher's contact-application
  interface; item 15's Q1 (this resolves the "how is correspondence
  stored" half -- explicit IDs on the Contact record, not parallel-indexed
  lists).

### 18. envelope_at should become a call into Assembly.contact_at(), not a parallel implementation

- **Raised:** 20 Aug 2026, 16:56 +05:30
- **Related step:** contact/penalty target assembly; relates to items 15
  (geometry vs structural lines) and 17 (naming)
- **Status:** Identified, not yet acted on.

**What `envelope_at` is (verified, `slay_sliding_v0_5.py` L1028-1041):**
returns the CENTRELINE LIFT above the plain-pipe-on-roller baseline at a
given material position -- a scalar OFFSET, not an absolute elevation.
The actual target only exists once added to the arc term:
`normal_disp_target_arc + envelope_at(...)`.

Contributions:
- thick body: flat `CL_thick = (OD_tc - D_o)/2`, only when `in_comp`
- shroud: `shroud_offset_at(...)` -- continuous profile including tapers
- EA-ST: contributes NOTHING (code cross-references `component_spec`'s
  `contact_at()` returning None -- the same rule derived independently
  in this rebuild)

**Sign convention note:** model y is +down (`slay_overbend_v1_50.py` L494:
"SR1 at origin (0,0); X positive LEFT; Y positive DOWN"), so a DEEPER
component bottom pushes the centreline HIGHER -- i.e. `max(contrib)` is
the LOWEST contact surface. Same rule as `Assembly.contact_at()`'s
`LOWEST` ownership policy.

**Version history, confirmed by direct comparison:**
- `slay_overbend_v1_50.py`: `envelope_at` does not exist at all
- `slay_sliding_v0_4.py` L592: no `envelope_at`; done inline and
  ADDITIVELY -- `dn + (CL_thick if in_comp else 0.0) + dn_sh`
- `slay_sliding_v0_5.py` L1028: extracted into `envelope_at`, default rule
  changed to `max` (labelled physical); `sum` retained ONLY to reproduce
  v0.4 for back-comparison

The extraction was not cosmetic -- inline, the `+` did the combining
implicitly and there was nowhere to state a rule at all. Additive
double-counts: where a thick body and shroud overlap, only the deeper
surface actually touches the roller.

**Also absent from v0.4:** any contact-surface treatment. Its `slot_geom`
(L562) is `(nx, ny, allc[s][1]*ny)` -- no `r_contact`, no
`R_eff = R + r_roller + r_pipe`. So v0.4 is implicitly always
'centreline' mode (pipe centreline driven onto the arc, not bottom
surface onto roller top). That whole treatment is a v0.5 addition.

**COORDINATE FRAME -- important, and easy to get wrong:** `x_mat` is a
REFERENCE/MATERIAL coordinate, NOT a deformed global position.
`x_mat = (1-s)*nodes[n_lo-1].x + s*nodes[n_hi-1].x`, and `nodes[].x` are
fixed at mesh construction, never updated during the solve (displacement
lives separately in `U`). It IS "global" in the sense of pipeline-wide
rather than component-local (`shroud_offset_at` takes both `x_mat` and
`ref_centre_x`, converting internally). It is NOT "global" in the sense of
current deformed position. This is the correct choice: the component
travels WITH the material, so "which component is at this point" must be
asked in material coordinates -- asking in deformed coordinates would
return the wrong component as the pipe slides.

**Design wart to fix in the rebuild:** `envelope_at(x_mat, in_comp)` takes
two arguments, but `in_comp` is derived from `x_mat` by the CALLER
(`in_comp = any(lo <= x_mat <= hi for (lo, hi) in ranges_eps)`). So it is
not purely a function of position, and the in-component test lives
outside the function that needs it. `Assembly.contact_at(x)` in
`component_spec.py` already does this properly -- one argument, ownership
resolved internally.

**ACTION:** in the rebuild, `envelope_at` should be a CALL INTO
`Assembly.contact_at()`, not a second implementation of the same physics.
Both currently implement the same lowest-surface-wins ownership rule,
arrived at independently in two places -- exactly the duplication the
single-source-of-truth approach exists to collapse. Carry forward
deliberately: (a) max, not sum; (b) effective radius, not per-target
offset (item 16 records the measured 10.5% artefact from offsetting
targets directly).

- **Blocks:** contact-target assembly in the rebuild; final scope of
  `component_spec.Assembly.contact_at()`.

### 17. Variable naming convention + program glossary

- **Raised / agreed:** 20 Aug 2026, 15:22 +05:30
- **Related step:** all -- applies across the rebuild
- **Status:** Names agreed, not yet applied (nothing coded uses these yet).

**Naming principle (the general rule, more important than any single
name): put the UNIT or FRAME in the name whenever a variable could
plausibly be confused for a different unit.** The sharpest example found
in the old code: `p` (fractional NODE-INDEX units) and `x_t` (METRES,
reference frame) both describe "where the contact is", and nothing in
either name distinguishes them. Renaming to `contact_ref_index` vs
`contact_x_ref` makes the mix-up impossible.

Same reasoning applies to item 16: if arc-length and rectangular
positions both exist in the rebuild, they must be named so they can never
be silently swapped -- e.g. `x_arc` vs `x_rect`, NEVER a bare `x`.

**Collision found in the old code, worth fixing regardless of any
rename:** `s` is used for two unrelated things in the same file --
`_build_geometry` L1861 `for s in range(nsp)` is a station/span INDEX
(int), while `slide_coeffs_x` L241 `s = (x_lo - x_target)/seg` is a
PARAMETRIC position (0-1 float). Same letter, different type, different
meaning.

**SECOND collision found (20 Aug 2026), same class:** `dn` also means two
different quantities depending on where you read it --
- `slot_geom` L997: `allc[s][1]*ny + r_contact` -- ARC GEOMETRY ONLY
- the solver's slot format (L318 docstring, unpacked as `_dn` at L332):
  ARC + COMPONENT LIFT, because `make_slots` passes
  `dn + envelope_at(x_mat, in_comp)`

One quantity is a component of the other, under the same name. Needs two
distinct names -- see solver table below.

**Agreed renames -- sliding / contact chain:**

| old | new | note |
|---|---|---|
| `bn` | `roller_base_node` | integer node index at zero shift |
| `p` | `contact_ref_index` | fractional node-index units, NOT metres |
| `x_t` | `contact_x_ref` | metres, reference frame |
| `s` | `elem_frac` | 0-1 within one element |
| `a` | `contact_coeffs` | shape-function x normal, per DOF |
| `x_mat` | `contact_x_material` | which material point is under the roller |

**Agreed renames -- solver / penalty:**

| old | new | note |
|---|---|---|
| `u_out` | `normal_disp` | current displacement, projected onto the normal |
| `dn` (solver / total) | `normal_disp_target` | the value `normal_disp` must reach -- arc PLUS component lift |
| `dn` (slot_geom / base) | `normal_disp_target_arc` | arc geometry alone, before component lift |
| `rn` | `normal_gap` | `target - current`; >=0 contact, <0 tension |
| `lam` | `load_factor` |  |
| `pen` | `penalty_stiffness` |  |
| `nx`, `ny` | `normal_x`, `normal_y` |  |

**Revision note (20 Aug 2026):** the first three supersede the earlier
`normal_target` / `disp_along_normal` suggestions in this item. Reasons:
(a) a shared `normal_*` prefix makes the trio's relationship visible at a
glance, since they are always used together as `gap = target - current`;
(b) bare "target" is ambiguous -- target POSITION? target FORCE? It is
neither, it is a DISPLACEMENT, so `_disp_` is load-bearing, not padding;
(c) the base/total split resolves the `dn` collision noted above.

With these names the assembly line in `make_slots` reads:

    normal_disp_target = normal_disp_target_arc + envelope_at(
                             contact_x_material, in_comp)

which states plainly what is currently implicit -- the solver's target is
the arc target plus the component's lift at whatever material point is
presently under that roller.

**Agreed renames -- mesh building:**

| old | new |
|---|---|
| `epe` | `elems_per_span` |
| `nsp` | `n_spans` |
| `s` (station loop) | `span_idx` |
| `rnid` | `roller_node_id` |
| `xs_span` | `span_node_xs` |
| `snaps` | `mandatory_xs` |
| `mi` | `mesh_idx` |
| `allc` | `roller_stations` (already agreed, tracker item resolved) |

**ALSO AGREED: every program module carries a GLOSSARY in its header
comments** -- listing each non-obvious variable with its meaning AND its
units/frame. Rationale: the renames above help at the point of use, but a
reader opening a module cold still needs one place that states, e.g.,
that `contact_ref_index` is in fractional node-index units while
`contact_x_ref` is in metres. The old code documented reasoning
extensively in prose comments but had no single variable reference, which
is why tracing `p`/`s`/`a`/`dn` in this session required reading several
functions in full.

- **Blocks:** nothing -- to be applied as each module is written.

### 16. Node positions on the straight pipeline: use ARC LENGTH, not rectangular x

- **Raised / decided:** 20 Aug 2026, 13:41 +05:30
- **Related step:** Step 2 (pipeline modelling); affects Step 1's output use
- **Status:** DECIDED in principle (arc length + free sliding), specifics
  below verified. Not yet coded.

**What the old code does (verified, `slay_overbend_v1_50.py` L1853-1867):**
stinger station x comes from `-R*sin(theta)` (rectangular), and mesh nodes
are interpolated between those rectangular values. No arc-length
conversion exists anywhere in the file.

**This was deliberate, not an oversight** -- two comments document it:
- L2801: "by SR6 the tangent is ~33 deg and material points slide ~1-2 m
  tangentially over the rollers (arc length vs chord); a uy-only
  constraint fights that slide and was measured in first validation to
  create a spurious ~2.4% strain concentration at SR6 (vs ~0.29%
  pure-arc bending)."
- L223: "the mesh is NOT uniform in x: element lengths here span
  0.62-0.82 m because SR-span chords shrink along the arc."

The old solution: keep rectangular positions, and let the
normal-direction-only penalty (free tangential slide) redistribute
material during the solve.

**Independently quantified (matches the code's own documented figures):**

| quantity | computed | code states |
|---|---|---|
| element length range (R=70) | 0.685-0.818 m | "0.62-0.82 m" |
| tangential slide at SR6 | 2.07 m (R=85), 3.04 m (R=70) | "~1-2 m" |

SR1->SR6 straight-mesh material = 42.93 m vs true arc 45.0 m -- short by
2.07 m at R=85 (3.04 m at R=70). Shortfall grows monotonically down the
stinger; zero at SR1.

**DECISION: arc length + free sliding.** Node reference positions on the
straight pipeline are set by arc length (`s_i = R*theta_i`, i.e. simply
`i * spacing` since spacing is already defined along the arc), NOT by
rectangular `-R*sin(theta)`. Free tangential sliding is RETAINED -- the
two are complementary, not alternatives.

Rationale: bending is inextensible to first order, so a material point
keeps its distance-along-pipe. Arc length is the quantity preserved
between straight and curved configurations; rectangular x is not.
Benefits: uniform element length everywhere (0.818 m) instead of
0.62-0.82 m varying down the stinger, so strain resolution is comparable
across rollers; material length correct by construction (no 2-3 m
shortfall to slide in); node<->material correspondence stays tight
(sliding becomes a small residual, not 3-4 elements of drift); free
sliding remains as the physical safety valve. Also strengthens the
invariant `slide_coeffs_x` depends on -- uniform node COUNT per span
becomes uniform count AND uniform length.

**HARD DEPENDENCY -- `dn` must change with it. Do not move node
positions without this.** The existing target formula
`dn = sr[sl][1] * ny` (i.e. `arc_y * ny`) is NOT a general projection --
it works only because rectangular positioning makes `ux = 0` at the
target, silently killing the `ux*nx` term of `u_out = ux*nx + uy*ny`.
(This also explains why that formula looked like an unexplained "multiply
y by ny" when first traced -- it is a full projection with one term
coincidentally zero.)

Under arc-length positioning `ux` is no longer zero (2.07 m at SR6), so
the term returns. Corrected target, verified in closed form against the
direct projection:

    dn = R * (1 - cos(theta) - theta * sin(theta))

Error if node positions were changed but the old `dn` kept:

| roller | SR3 | SR4 | SR5 | SR6 |
|---|---|---|---|---|
| target error | 0.03 m | 0.14 m | 0.44 m | 1.05 m |

A ~1 m target error at SR6 would produce plausible-looking but wrong
strains -- the silent-failure class this rebuild exists to eliminate.

**Vessel rollers unaffected:** the deck is straight, so arc length and
rectangular x coincide. This distinction only applies stinger-side.

- **Consequence, accepted:** all 53 previously validated cases were run on
  rectangular positioning; results will change (most at SR5/SR6, least at
  SR1). User confirmed 20 Aug 2026 this is acceptable -- the program is
  being rebuilt and all validation cases will be re-run later regardless.
- **Blocks:** Step 2's node-position formula; the penalty-target formula
  wherever it lands in the rebuild.

### 15. Universal geometry/structural node-and-line framework (generalizes item 9)

- **Raised:** 18 Aug 2026, 23:53 +05:30 (note: timezone differs from
  earlier entries in this file, which used +08:00 -- logged exactly as
  the time tool reported it, not corrected to match)
- **Related step:** generalizes item 9 (component Line entity, previously
  scoped to EA-ST/EA-SB only); also touches item 8 (connector stiffness)
  and item 12 (kT/kB per-element rule)
- **Status:** Proposed, not yet agreed in detail (four open questions
  below block finalizing it). Every component gets four lists, not just
  EA-ST/EA-SB:
  1. Geometry nodes
  2. Structural nodes
  3. Geometry lines
  4. Structural lines

  **Geometry** lines/nodes: find bounding surfaces, draw the component's
  shape, identify contact surfaces. **Structural** lines/nodes: used for
  FEA meshing with beam elements. Existing FREE/DERIVED parameters are
  unchanged -- this is additive, not a replacement. Node coordinates are
  parametric (defined in terms of the component's own dimensions, not
  absolute numbers), and every component's default origin is its own
  centre.

  Contact load on a geometry line transfers to its corresponding
  structural line -- this transfer itself needs calculating and
  assigning, not just the two line sets existing side by side. Structural
  line stiffness may be derived (from real section properties, like item
  13's GD-TP rule) or assigned (like item 12's kT/kB convention) depending
  on the component.

  **Likely resolves, pending confirmation:** item 9's open question about
  whether EA-SB's shape needs multiple line segments (the trapezoid can't
  be one straight line) -- under this framework the natural answer is
  yes, a structural line can be more than one segment (e.g. left slope /
  flat bottom / right slope for EA-SB), each with its own stiffness. Not
  yet explicitly confirmed as the intended reading.

- **Open questions, blocking finalization:**
  1. **How is the geometry-line <-> structural-line correspondence
     stored?** Parallel-indexed lists (index i in each list always
     corresponds)? Explicit ID references on each line? Always strictly
     1-to-1, or could one geometry line's contact load ever need
     splitting across more than one structural line (e.g. a contact patch
     straddling a structural node)?
  2. **The load-transfer rule needs to be general, not just GD-SB's
     specific case.** GD-SB's version is already worked out (force +
     moment, arm = `P_vt + P_v`, because the geometry line sits below the
     structural line -- tracker item covering `BaseStructure`'s
     `load_path=CONNECTOR`). Under this new universal rule, does GD-SH
     (currently zero structural effect -- `section_at` returns `None`)
     now also need its own transfer-to-the-pipe's-structural-line
     calculation? Leaning yes, but this is new physics to work out, not
     just new bookkeeping, if so.
  3. **Components where the two lines coincide exactly (GD-TP: geometry
     line = structural line = the 2-node pipe centreline from item 13)**
     -- stored as two genuinely redundant identical lists, or is there a
     shorthand/flag meaning "same, no transfer needed"?
  4. **Stiffness should likely be assigned per LINE, not per component**
     (given question 1's likely multi-segment answer for components like
     EA-SB) -- not yet explicitly stated as a rule, should be if
     confirmed.

- **Blocks:** any further `component_spec.py` Line-entity work (item 9);
  finalizing items 8/12's stiffness conventions as special cases of this
  more general rule, if this is adopted.

### 14. GD-SH L2 default correction (2.5D -> 5D)

- **Raised:** [timestamp tool failed, not logged]
- **Related step:** none directly -- straightforward parameter correction
- **Status:** Agreed, not yet coded (and deliberately kept that way --
  an earlier attempt in this same discussion edited `component_spec.py`
  directly before documentation was confirmed; that edit was reverted).
  `L2`'s multiplier changes from `2.5 x pipe.OD_pipe` to `5 x pipe.OD_pipe`
  -- a genuine doubling, confirmed by direct calculation: 1.016 m ->
  2.032 m at `STD_PIPELINE`. `V` (`1D`) and `L1` (`10D`) were
  re-confirmed in the same discussion and are unchanged.
- **Blocks:** `component_spec.py` code change to `OffsetShroud`
  (`L2`'s literal default and `default_for()`'s `L2` multiplier);
  regenerating `detail_gd_sh.png`, currently showing the old `1.016 m`
  value.

### 13. GD-TP defaults, shape line, and stiffness rule

- **Raised:** [timestamp tool failed, not logged]
- **Related step:** item 9 (component Line entity), item 12 (stiffness
  rules)
- **Status:** Agreed in words, not yet coded. Four pieces:
  1. `ID_comp = pipe.ID` -- confirmed already correct in current code, no
     change needed, just documented clearly.
  2. `t_comp` default changes to `2.5 * pipe.t_pipe` via a new
     `default_for(pipe)` classmethod (matching the established
     `OffsetShroud`/`TopStructure`/`BaseStructure` pattern). **Genuine
     numeric change, confirmed by direct calculation:** 0.0525 m at
     `STD_PIPELINE`, not the current hardcoded 0.065 m.
  3. `L_comp` default changes to `2.5 * pipe.OD_pipe`, same pattern.
     **Also a genuine numeric change:** 1.016 m at `STD_PIPELINE`, not the
     current hardcoded 1.2 m.
  4. Stiffness for the meshing module = real section-property `EI`
     (`E * pi/64 * (OD_comp**4 - ID_comp**4)`), same formula
     `BasePipeline.EI` already uses, just with this component's own
     `OD_comp`/`ID_comp`. No element-length floor needed, unlike `kT`
     (item 12) -- a real cross-sectional property isn't mesh-dependent.
  5. Shape line: 2 end nodes at `extent[0]`/`extent[1]`, both `y=0`
     (on the pipe centreline, no offset) -- matches the pipeline's own
     2-node convention (item 10), not EA-ST/EA-SB's 4-corner rectangle.
     Resolves part of item 9's open scope question: IW components DO get
     a Line concept, and it's this simple version.
- **Not yet decided:** whether `default_for()` for `t_comp`/`L_comp`
  should live on `ThickPipeBody` itself or be inherited by `TaperedThickBody`
  (which extends it) -- not addressed yet, `TaperedThickBody` still has its
  own separate fields (`n`, `L_NIB`) this doesn't touch.
- **Blocks:** `component_spec.py` code changes to `ThickPipeBody`
  (`default_for()` addition, defaults changing from literals to
  pipe-relative); regenerating the stale `detail_gd_tp.png` schematic once
  the code changes land.

### 12. Frame-line element stiffness (kT/kB) moves from a stored value to a mesher-applied rule

- **Raised:** 16 Aug 2026, 01:28 +08:00
- **Related step:** item 9 (component Line entity), item 8 (connector
  stiffness, distinct but related)
- **Status:** Agreed in words, not yet formalized as code or a numeric
  procedure. `kT` (and by the same principle, `kB` for EA-SB, and any
  future stiffness term a frame-line element carries) is no longer a
  single fixed value describing the whole frame. Once the load frame line
  is meshed, each element gets its own bending stiffness: 2.5x the
  bending stiffness of an equivalent-length section of the plain
  pipeline, using the element's own meshed length -- UNLESS that length
  is 1x pipe OD or shorter, in which case 1x pipe OD is used as the
  length instead (a floor, to avoid an artificially huge or
  ill-conditioned stiffness for very short elements).
- **Distinct from item 8:** item 8 (connector stiffness = preset, never
  length-derived) concerns the short/zero-length connector member. This
  item concerns the frame line's own elements, which have real, nonzero,
  mesh-dependent lengths -- a different structural role, not a
  contradiction.
- **Not yet decided:** the actual numeric procedure isn't specified here
  by design -- element length isn't known until the mesher runs, so this
  can only be resolved once meshing exists. Also open: whether
  `component_spec.py` keeps a `kT` field at all going forward (perhaps
  holding just the policy -- multiplier 2.5, floor 1xOD -- rather than a
  number), or whether this moves entirely into the meshing module with no
  trace left in `component_spec.py`.
- **Blocks:** finalizing `TopStructure`/`BaseStructure`'s stiffness
  fields; the meshing module's design once it exists.

### 2. Sweep buffer must be factored into pipeline length

- **Raised:** [timestamp tool failed, not logged]
- **Related step:** Step 2 (Pipeline modelling), X-extent decision
- **Status:** Confirmed from old code: `n_sr_total = n_sr + 1` (stinger side)
  plus a generously-sized `n_vr` (vessel side, later clipped for plotting)
  give a component's reference position room to shift across a sweep
  without running off the mesh edge. User has confirmed this must be
  factored into the fresh build's pipeline length decision.
- **Not yet decided:** the exact sizing rule (how much buffer, based on
  what), and whether this logic lives inside geometry-building itself or
  is a caller-supplied larger `n_sr`/`n_vr`.
- **Blocks:** finalizing Step 2's X-extent definition.

### 3. Roller diameter is missing from the contact-target calculation

- **Raised:** [timestamp tool failed, not logged]
- **Related step:** Step 2 (Pipeline modelling), deciding pipeline Y
- **Status:** Confirmed from old code: the `dn`/`CL_lift` formula that
  drives roller contact targets never includes roller radius anywhere
  (every use of `r_roller` in the file is plotting-only). This was
  harmless there because roller diameter was implicitly uniform across
  all rollers -- a uniform offset is a pure rigid-body shift that doesn't
  change bending strain. It stops being harmless now that Step 1 tracks
  per-roller diameter: different-sized rollers need different local
  standoff to stay physically tangent, and the old formula can't
  represent that.
- **Not yet decided:** two different ways to fix this --
  (A) keep initial node y=0 as a plain solver seed, fix only the per-roller
  penalty target formula to include roller radius + pipe/component radius;
  or (B) compute a genuine reference Y per station from contact-surface
  requirements (roller radius + pipe/component contact offset) before
  building nodes, so the starting geometry itself already respects roller
  elevation. Item 5's geometry-first architecture proposal (14 Aug 2026)
  operationalizes (B) directly ("determine the bottom contact surface...
  then decide the pipeline Y based on it") -- leaning strongly toward (B)
  now, but not yet formally closed out since item 5 itself is still under
  discussion.
- **Blocks:** finalizing Step 2's Y definition.

### 4. Mesh snapping is only needed for section-changing components

- **Raised:** [timestamp tool failed, not logged]
- **Related step:** Step 2 (Pipeline modelling); also affects
  `slay_geometry.py`'s already-agreed spec (Round 2)
- **Status:** Confirmed from old code: the snapped mesh rebuild only runs
  `if tc is not None` (thick/tapered component present). A shroud needs no
  snapping -- its comment states contact offset is evaluated continuously
  at any x, not tied to a discrete per-element section id. This means
  `slay_geometry.py`'s Round 2 spec, which said every component's extent
  should be forced as an exact node, is too broad and needs correcting:
  only components whose `section_at()` returns non-None need this.
- **Blocks:** correcting the already-agreed `slay_geometry.py` spec.
- **Related:** item 5's IW-split-vs-EA-connector distinction is the same
  rule restated as a geometry-construction choice, not just a
  mesh-snapping one.

### 5. Geometry-first architecture -- separate geometry from mesh

- **Raised:** 14 Aug 2026
- **Related step:** reshapes Steps 1-2 and introduces new steps; supersedes
  the "build nodes directly" approach traced from the old code
- **Status:** User-proposed sequence, reviewed, broadly agreed in
  principle: geometry (lines/nodes/shape, with bottom-surface definition
  per line) built first and separately from mesh (FEA discretization).
  Sequence: pipeline line (2 end nodes, length from roller drape + sweep
  buffer) -> component line(s), positioned per sweep target -> connector
  node identification -> IW components split the pipeline line in; EA-ST/
  EA-SB attach via connector lines instead. Full assembly then placed at
  the user-specified or default location.
- **Not yet decided:** item 9 (component Line entity) remains open below.
  Items 6-8, 10 (originally opened alongside this) are now resolved.
- **Blocks:** formalizing any of this into `SLAY_MODEL_BUILDING.md`.

### 9. Component "Line" entity needed for EA-ST/EA-SB in component_spec.py

- **Raised:** 14 Aug 2026
- **Refined:** 15 Aug 2026, 00:17 +08:00
- **Refined again:** [timestamp tool failed, not logged]
- **Related step:** item 5
- **Status:** Two distinct lines are needed, not one -- confirmed by
  discussion, correcting an earlier assumption (see below):
  - **Shape line** -- the structure's own physical footprint/outline.
    Genuinely new; nothing in `component_spec.py` currently returns this.
    EA-ST is straightforward (single straight line, `L_top` wide). EA-SB
    is NOT -- the trapezoid (flat bottom + two sloped sides) can't be a
    single straight line; needs either multiple segments or a deliberate
    simplification decision, not yet made.
  - **Load frame line** -- represents the actual structural load path.
    **Correction:** first guessed this was fully derivable from
    `ConnectorLocations.xs()` filtered to active `ConnectionSystem.types`
    slots (i.e. no new stored data needed). This was wrong -- the load
    frame line can extend beyond connector-to-connector, into other parts
    of the structure (supporting piping, connectors, etc.), so it is ALSO
    genuinely new geometry needing its own definition, not derivable from
    existing connector data alone.
- **Not yet decided:** EA-SB's shape-line segment structure; how the load
  frame line's "other parts" (supporting piping, connectors) get
  parameterized and stored; whether shape line and load frame line share
  any node numbering or are fully independent.
- **Scope note (carried from prior refinement, still standing):** both
  lines are scoped to EA-ST/EA-SB only. IW components (thick body, tapered
  transition) don't need either -- they become part of/replace a portion
  of the pipeline's own line via splitting rather than attaching
  alongside it. Not yet confirmed whether IW needs no Line concept at all
  or a different/simpler one.
- **Blocks:** designing the component Line representation before item 5's
  sequence can be built.

---

## Resolved

### 33. The ILS-SIMPLE component mesh over-refines short bodies into slivers

- **Raised:** 16 Oct 2026, by the user looking at `target_len_comp_m` and
  asking whether 0.03 m on a 219 mm pipe is a sliver
- **Related step:** item 30 (`MeshWindow`), item 23 (taper grading and the
  sliver convergence failure); the ILS-SIMPLE S1 dataset
- **Resolved:** 16 Oct 2026, by the user's ruling plus a direct
  convergence measurement. The component mesh is now
  `min(2 x OD, L_body / 2)` -- minimum 2 elements on the body, maximum
  element 2 x OD. The `/8` rule is withdrawn. Recorded as L138.

`run_ilssimple` meshes the component span at `min(2 x OD, L_body / 8)` --
eight elements over the body whatever its length -- so a 1 D body gets an
element of **0.125 x OD**, 27.4 mm on a 219.1 mm pipe. That is an eighth of
a diameter, and for a beam element it is well outside the slenderness the
formulation assumes.

**THREE PIECES OF EVIDENCE, all from the 3789-row S1 dataset.**

1. THE EQUILIBRIUM RESIDUAL DEGRADES AS THE MESH REFINES, which is
   backwards. Median `equil_resid_max` by component element length:

       0.625 x OD   1.59e-05
       0.313 x OD   1.06e-04
       0.125 x OD   2.80e-03

   176x worse at the finest mesh. Refining should IMPROVE equilibrium.
   Transverse stiffness goes as EI/L^3, so a 16x shorter element is some
   4000x stiffer in bending than its neighbours, and that is what
   ill-conditioning looks like from the outside.

2. THE REFUSALS CONCENTRATE ON THE FINEST MESH: 74 at L_body = 1 D, 22 at
   2.5 D, ZERO at 5 D. 74 of the 96 refusals in S1 sit on the shortest
   bodies. I had broken those refusals down by radius and EI_ratio and
   reported them as the program correctly declining states its material
   model does not describe -- but I never crossed them with L_body, which
   is where the gradient actually is. A 5292% strain is not a physical
   state the table fails to cover; it is a solve going bad.

3. ITEM 23 ALREADY DOCUMENTS THIS FAILURE AT A LARGER ELEMENT. A 0.184 m
   sliver on a 406.4 mm pipe -- 0.45 x OD -- made A2/R70 fail to converge
   outright and shifted A1/R70's peak by +30% on numerical artefact alone.
   0.125 x OD is well past that, and the gate at 1e-2 never complained
   because I set the threshold and then never looked at the trend inside
   it.

**WHY THE GATES MISSED IT.** `equil_resid_max` was checked against a fixed
1e-2 and every row passed. A fixed threshold cannot see a monotone
degradation underneath it, and a 176x drift between mesh levels is exactly
the thing a gate on the LEVEL will not catch.

**THE TENSION THAT HAS TO BE RESOLVED.** The located-peak targets need
elements across the body: at the ruled 2 x OD a body of any length to 10 D
gets two, and a peak over two elements has two places it can be (item 31).
Beam validity and conditioning need elements no shorter than roughly half a
diameter. For a 1 D body both cannot hold -- a component one diameter long
simply cannot carry a resolved internal strain DISTRIBUTION in a beam
model, and pretending to 0.125 D precision on its peak location is false
precision whatever the solver returns.

**THE RULING, 16 Oct 2026.** The component element is
`min(2 x OD, L_body / 2)`: at least two elements on the body, never finer
than needed to get them, and never coarser than the 2 x OD density used
everywhere else. That gives 0.50 x OD on a 1 D body (2 elements), 1.25 on
2.5 D (2), 2.00 on 4 D (2), 2.00 on 5 D (3), and 2.00 from there up (5 at
10 D, 20 at 40 D). It is coarser than the 0.5 x OD floor proposed above,
which is the point: the floor still refined 2.5 D and 5 D bodies past the
density the rest of the model uses, for resolution the convergence study
then showed was not there to be had.

**THE CONVERGENCE STUDY SETTLED THE DATA QUESTION.** Sweeping the component
element alone on a 1 D body (NPS 8, R = 85 m, 100 MT, 50 positions each):

    comp elem   n_el   C strain %   C x/D   P strain %   resid max
     1.000 x OD    2       1.3412   -0.25       0.4493    5.98e-06
     0.500 x OD    2       1.3412   -0.25       0.4493    5.98e-06
     0.250 x OD    4       1.3461   -0.37       0.4573    7.12e-05
     0.125 x OD    8       1.3480   -0.31       0.4617    5.16e-04

THE STRAIN WAS ALREADY CONVERGED AT TWO ELEMENTS. Refining 4x past the
ruled density moves C strain by 0.5% and P strain by 2.8%, and degrades
`equil_resid_max` by 86x. The `/8` refinement bought a half-percent on the
target and paid for it in conditioning -- which is the whole finding, and
it is the same trade item 23 records at 0.45 x OD.

The peak LOCATION does not converge the same way: -0.25 D at two elements
against -0.37 and -0.31 at four and eight. On a body one diameter long the
location is resolved to the element, and no mesh makes that honest. The
ruled density reports it at the resolution the model actually has rather
than inventing a figure.

**WHAT IT MEANS FOR S1's 3789 ROWS.** The strain magnitudes stand -- they
are within 0.5-3% of the refined answer, well inside what the campaign
claims. What does not stand is the LOCATION columns on the short bodies
(`C_strain_x_OD`, `C_moment_x_OD` and the strain-moment gap at L_body = 1 D
and 2.5 D), the 96 refusals (74 of them on 1 D bodies, which the study
shows to be conditioning rather than physics), and the `target_len_comp_m`
column itself. The user has called the re-run: S1 will be regenerated
under the ruled mesh, and the existing CSV is superseded, not patched.

**THE TRAP, WRITTEN DOWN.** A gate on a LEVEL cannot see a TREND
underneath it. `equil_resid_max` was checked against a fixed 1e-2, every
row passed, and a 176x monotone degradation ran underneath that check for
the whole campaign. Where a quantity is swept, the gate belongs on the
derivative too.

---

### 31. Region peaks must be LOCATED and owner-filtered -- `region_peaks` was neither

- **Raised:** 15 Oct 2026
- **Related step:** L132/L133 (owner filtering); item 30 (the mesh side of
  the same design); the ILS-SIMPLE target definitions
- **Status:** RESOLVED 15 Oct 2026. Implemented, measured, L137.

**OUTCOME.** `regions.located_peaks` is the measurement the ILS-SIMPLE
targets need: peak strain and peak moment on the component body and on the
pipeline, owner-filtered, each with WHERE it occurred, enveloped over the
whole passage. The location is signed ILS-local x in diameters from the
component centre -- `x_local = s_centre - s`, positive toward the vessel, the
sense `assemble.s_of` and `simple.body_extent` already use -- so the sign IS
the end and there is no "which end" column. The moment peak is its own
maximum, not the moment at the strain peak: past yield the M-kappa curve
flattens and the two separate, which is the separation
`strain_moment_gap_OD` exists to carry.

**THE OWNER FILTER IS KEYED ON `line_id`, NOT `owner`,** and that distinction
is the whole of `regions.on_pipeline`. A neutral GD-TP body owns its span, so
its elements carry `owner = 'BODY'` while still being pipeline; a frame
member carries its own line. The line says which piece of steel this is; the
owner says who is responsible for it. Both were already in
`Problem.elements` -- `(index, n1, n2, owner, line_id)` -- and simply not
read.

**BOTH DEFECTS FIXED IN BOTH PLACES.** `report.regions.region_peaks` and
`tools/study_f2.region_peaks` each classified by arc span alone and each
looked ends up with `ends.get(i, (0.0, 0.0))`, which placed an unknown
element at s = 0 and classified it by whatever lives there. The second hid
the first: a plausible number came back either way, which is how 74% of
elements were misclassified in the withdrawn mesh-ladder finding while the
numbers still looked reasonable. The lookup now RAISES.

`study_f2` is where it mattered: EA-SB F2 Case 1's frame line spans
s 1.904 to 8.000, directly over the pipeline run, 17 elements under owner
`SB` on line `SB:GD-SB@+0.0000:frame` -- and that function is where the
EA-SB X_c and X_e ledger numbers come from.

**THE RESIDUAL, carried deliberately.** A located peak over one or two
elements has nowhere to be located: it reports an element centre whatever
the field does, and at the ruled density a body of any length up to 10 D has
two elements (item 30). `n_elements` therefore travels with every peak, and
a two-element location must not be presented as a measured one. Item 30's
resolution target is what takes the ILS-SIMPLE bodies to eight.

Nine tests, `rebuild/tests/test_located_peaks.py`.

---

### 30. A study cannot refine the mesh over one span -- `build_model` takes one `target_len`

- **Raised:** 15 Oct 2026
- **Related step:** item 24 (components carry MeshAdvice), item 23 (taper
  grading); the ILS-SIMPLE training design
- **Status:** RESOLVED 15 Oct 2026. Implemented, measured, L136.

**OUTCOME.** `build_model(extra_segments=(MeshWindow(...),))`. A window is a
span in material arc coordinates carrying its own `target_elem_len`; its
ends are registered as header stations, which is what lets it claim anything
at all, since `_claiming_segment` wants containment between consecutive
mandatory stations. `sweep.run` takes it EXPLICITLY rather than through
`**problem_kw` -- that goes to `build_problem`, so a window passed there
would be swallowed and the solve would mesh differently from any
`passage_model` re-pose of it, re-indexing every element.

`component_spec.py` is untouched, which was the constraint: the window is a
caller's refinement, resolved by the same most-refined rule the mesher
already had, so a GD-TT taper asking for 0.063 m keeps it against a coarser
window.

**TWO NUMBERS IN THE DESIGN DOCS WERE WRONG, and the measurement is the
reason to have done this rather than reasoned about it.**

    body length    elements at the ruled 2 x OD    with min(2, L_body/8)
    1 D                    2                               8
    2.5 D                  2                               8
    5 D                    2                               8
    10 D                   2                               8
    40 D                  10                              20

The ruled density gives TWO elements over the body at every length up to
10 D, not the one the arithmetic suggests: the span is bounded by mandatory
stations and grading splits it once. So `min(2 x OD, L_body)`, written to
satisfy a one-element floor, is a NO-OP below 10 D -- it meets the floor and
reduces nothing. Two elements is enough for a peak magnitude and not for a
LOCATED one, which is what item 31's targets are, so the rule became the
resolution target `min(2 x OD, L_body / 8)`. Model growth, measured at all
three sections: 6.7% (S1), 6.9% (S2), 1.7% (S3). The same target applied
globally is the 238-to-1876 element case that cost 150 of the first
ILS-SIMPLE design's 243 core-hours.

The cap at 2 x OD is load-bearing: above 16 D, `L_body / 8` is COARSER than
the ruled density and an uncapped window would make a long body worse.

**THE TRAP, found while writing the gate rather than after.** A window
outside the scene is not a no-op -- it EXTENDS the model. At s = 1e6 its ends
were registered as header nodes, the pipeline chain took them in, and the
polyline reached out to them: a 1,000,049 m model with one dutifully refined
interval at the far end, no error, and a warning no reader would take as
fatal. The extent check now runs BEFORE `reg.add`.

Eight tests, `rebuild/tests/test_mesh_window.py`.

---

### 29. A roller bearing on an attached structure pushes the PIPE, not the structure

- **Raised:** 14 Oct 2026
- **Related step:** contact target construction; EA-ST and EA-SB families
- **Status:** RESOLVED 14 Oct 2026. Implemented, measured, L135.

**OUTCOME.** `contact.surface_nodes` returns the nodes that LIE ON the
contact surface -- not on the pipeline run, and at the depth the assembly
reports at that node's own position -- and `contact_targets` brackets a
structure-owned station in those. The target itself is unchanged
(`dn_arc + lift` either way), because the undeformed model already places
the structure's surface at its own depth: the change is which chain the
station is bracketed in, and nothing else.

    X_c vs the reference      before            after
    EA-SB F1 Case 1           0.889%  -61.3%    1.812%  -21.2%
    EA-SB F2 Case 1           1.222%  -45.4%    2.014%  -10.1%
    EA-SB F2 Case 2           2.053%  -14.4%    2.224%   -7.3%
    EA-SB F2 Case 3           1.447%  -42.8%    2.251%  -11.0%
    EA-ST  F2 Case 1          0.887%   -5.3%    0.887%   -5.3%   unchanged
    EA-ST  F2 Case 2          1.534%   +8.8%    1.534%   +8.8%   unchanged

The SCATTER is what moved: 47 points of spread across the four EA-SB cases
became 14. X_i went from +35.7%..+55.1% to -5.2%..+27.2%. The frame carries
215-367 kN.m while riding a roller where it carried 7.1 kN.m, its own
weight, before. The regression gate held -- plain pipe, GD-TP and GD-SH
bit-identical, EA-ST untouched, 845 tests pass.

**STILL OPEN, and it is now the clearest thread in the family.** X_e moved
the WRONG way, from -16.7%..-45.5% to a uniform -54.9%..-57.5%. Uniform
where it used to scatter points at the region BOUNDARY rather than the
physics: the ledger already carries X_e as "parked by instruction", its
boundary following Paper 2's figures rather than its prose, and records
that implementing the prose moved it from -10% to -45%. That is the next
item to raise.

**Not done here, and each is a decision rather than an oversight:** the
mesh on a contact-bearing body is still `min_elements=1, max_size_ratio=2`,
so the flat chord carries about two elements and the reaction lands in one
of them; the three coupled decisions below (top chord, kB per member,
P_vt = 0) are untouched; and `benchmarks.csv`, the validation ledger and
the paper still carry the pre-change EA-SB numbers.

**What the model does now.** `physics/contact.targets` brackets every
contact slot in `header_nodes(model)`, which returns PIPELINE-line nodes
only, and the docstring says so deliberately: "A roller bears on the pipe,
so the pipe's own line is what says which node that is." Where an attached
structure owns the contact surface, the structure's depth enters as a
scalar `lift` added to the arc target (`dn = dn_arc + lift`) and nothing
else. The structure's own nodes appear in no contact.

**Evidence it matters, EA-SB F1 Case 1, R 85 m, 9 m, 100 MT.** Solved
model, step 6 of 18, the position where the deep section's leading edge
sits on SR2:

    part_index   PIPE-LO 2 .. PIPE-HI 134 | GDSB-SB-scTL 135 .. sslot1 147
    SR2 contact  nodes [74, 75] -- both pipeline -- lift +0.6096 m
    SR2 reaction 394 kN,  arm to the connector 1.000 m,  R x arm 394 kN.m
    frame moment 7.1 kN.m at EVERY one of the 18 positions (self-weight)
    pipe moment  1185 kN.m at the connector, PEAKING 1366 kN.m at s 9.21
                 -- i.e. AT THE ROLLER, 1.2 m past the connector

So the reaction lands on the pipe under the roller, the lever arm has no
path, and the couple the reference's model delivers at the connector does
not exist here. Two corollaries, both measured:

* `kB_ratio` has ZERO effect on F1 -- X_c 0.9349% at kB 0.05, 0.5, 1.0,
  3.2 and 10.0, identical to four decimals. A frame that carries no load
  cannot have a stiffness that matters.
* On the project's own M-kappa curve for 406.4 x 21 in j2, adding the
  missing 394 kN.m to the measured 1185 takes the section from 0.302% to
  2.624% strain -- an 8.7x amplification, because past yield the curve is
  flat. The published X_c is 2.30% and ours is 0.889%. One modelling
  choice is the right SIZE to explain the whole -61.3%.

**The change, by layer.**

1. **Contact binding.** Where the resolved contact surface at a station is
   owned by a body that has its OWN structural lines and connectors, the
   target brackets that body's nodes instead of the pipeline's. The
   selection belongs beside `header_nodes`, keyed on `line_id` as that
   function already is, and must name the rule rather than test a code.
2. **Target geometry.** With the constraint on the structure's own node,
   `lift` disappears for that station: the node is already at its true
   depth, so the target is the roller-surface arc and nothing is added.
   `dn = dn_arc + lift` becomes `dn = dn_arc` with the arc computed for
   the surface being touched. `lift` stays for a SURFACE-ONLY owner.
3. **Which owners qualify.** GD-SH (shroud) has no structural lines -- it
   is a contact surface and nothing else, so it keeps today's behaviour.
   GD-TP REPLACES the pipe, so its elements are already the ones bearing.
   Only GD-ST and GD-SB change. The rule is a property of the body
   ("declares structural_lines AND connectors"), never a list of codes.
4. **Mesh.** The frame currently carries about two elements per edge
   (`MeshAdvice(min_elements=1, max_size_ratio=2.0)`). A roller may bear
   anywhere along the flat, so the bottom chord needs enough nodes for
   `_bracket` to interpolate meaningfully, and the element the reaction
   lands in is the one whose moment is read. Expect a mesh rule change for
   bodies that take contact, and expect it to move element counts.
5. **Connectors.** No change needed: `solve.kernel.problem_connectors`
   already assembles type F as a stiff 6-DOF link, so the path from frame
   to pipe exists the moment the load is put on the frame.

**What must NOT move.** Plain pipe, GD-TP (thick pipe) and GD-SH (shroud)
are bit-identical before and after -- 43 of the 57 ledger comparisons.
That is the regression gate and it should be written as a test before the
change, not after.

**Three deferred decisions become live.** They were parked because the
frame carried nothing; once it carries the reaction they change answers:

* the frame's TOP CHORD lies along the pipe axis and is absent from the
  reference's analysis model (Fig. 39/43);
* `kB_ratio` is applied PER MEMBER, so the assembled two-chord frame is
  about 61 x EI_pipe where the label says 3.1 x -- a factor of 19.7;
* `P_vt = 0` in the archetype puts the frame's top plane through the pipe
  centreline and makes the connector zero-length, so it transmits force
  with no arm of its own.

**Validation.** Re-run `study_easb_cases.py` (F1 Case 1, F2 Cases 1-3) and
`study_f2.py` (EA-ST F2 Cases 1-2), then the six paper profiles. EA-SB X_c
should RISE toward the published 2.24-2.53% and X_i should FALL from its
current +36-73%; EA-ST, which already agrees on X_c to -5.3% and +8.8%,
is the case that could be made WORSE, and is therefore the one that
decides whether the change is right.

**Tests to add.** (a) the contact at a structure-owned station brackets
that structure's nodes, and a shroud station still brackets the pipe's;
(b) the frame's own moment is R x arm to within the element resolution,
which is the physical statement this whole item is about; (c) the three
unaffected families reproduce their ledger values unchanged.

**Risks.** Convergence -- the EA-SB cases are already the fragile ones and
contact on a stiff frame with two connectors is harder, not easier.
Reporting -- `contact_lift`, `station_reactions` and the `mesh`/`lift`
columns in the component dataset change meaning for these families.

**Blocked on nothing.** The work is a day of model change plus a day of
re-validation and documentation, dominated by the re-runs.

---


### 11. Connector node placement -- replaces the fixed 5-slot P_c1/P_c2 scheme

- **Raised:** 16 Aug 2026, 00:51 +08:00
- **Resolved:** 16 Aug 2026, 00:51 +08:00
- **Related step:** item 9 (component Line entity)
- **Supersedes:** `ConnectorLocations`'s `P_c1`/`P_c2` fixed 5-slot pattern
  (bottom edge only) as currently built in `component_spec.py`. That
  scheme, and `ConnectionSystem.types` (a tuple of exactly 5, one per
  slot), are both built assuming a fixed count -- both need reworking, not
  just extending.
- **Outcome:**
  - Connector nodes get their own explicit position list, per side of the
    shape line (bottom, top, left, right) -- e.g. `bottom_connector_x:
    list[float]`, and similarly for the other three sides.
  - Count is never stored as its own field once the list exists --
    `len(list)` is the only source of truth, so count and positions can
    never disagree. A connector-count input is used only at construction
    time, to size the placeholder list.
  - Default placeholder positions: evenly spaced along that side,
    EXCLUDING the exact endpoints/corners -- chosen specifically to avoid
    two adjacent sides both generating a placeholder at the same shared
    corner (a duplicate-node problem, not just cosmetic).
  - Default counts: bottom = 5, top = 1, left = 1, right = 1.
  - **Explicitly flagged and confirmed:** bottom's default 5 positions do
    NOT numerically match the old `P_c1`/`P_c2` pattern. Old scheme:
    `P_c1=0.5*L_top` (interior span), `P_c2=0.2*L_top` (interior-to-outer)
    -- a non-uniform arrangement. New scheme: 5 points evenly spaced
    excluding endpoints = 1/6, 2/6, 3/6, 4/6, 5/6 of the side's length --
    uniform. Same count, different positions -- confirmed this is
    intended, not an oversight.
  - For n=1 (top/left/right defaults): evenly spaced excluding endpoints
    with a single point = the midpoint of that side.
- **Also affected, not yet done:** `gdst_frame_connectors.png` and
  `gdst_frame_xy.png` (generated earlier this session) show the OLD
  5-slot bottom-only pattern with `P_c1`/`P_c2` lettered as E/F -- stale
  relative to this decision. Regenerate before reusing either.
- **Blocks:** `component_spec.py` code changes to `ConnectorLocations`/
  `ConnectionSystem` (not yet made -- this is a documented decision, not
  an implemented one); completing item 9's Line entity design now that
  node placement on all four sides has a rule.

### 10. Confirm "2 nodes at ends only" means endpoint positioning, not splitting

- **Raised:** 14 Aug 2026
- **Resolved:** 15 Aug 2026, 00:17 +08:00
- **Outcome:** Confirmed -- end nodes, positioning only.

### 6. GD-SH (shroud) has no assigned category in item 5's sequence

- **Raised:** 14 Aug 2026
- **Resolved:** 15 Aug 2026, 00:17 +08:00
- **Outcome:** Confirmed as a third case: no topology change, just an
  override on the pipeline line's own bottom-surface definition over the
  shroud's extent.

### 7. VR buffer sizing rule doesn't generalize past one spacing

- **Raised:** 14 Aug 2026
- **Resolved:** 15 Aug 2026, 00:17 +08:00
- **Outcome:** Confirmed: `ceil(sweep_length / spacing)` extra VRs.

### 8. Connector line length -- zero-length shared node, or real length?

- **Raised:** 14 Aug 2026
- **Resolved:** 15 Aug 2026, 00:17 +08:00
- **Outcome:** Both are valid -- a connector line can be zero-length or a
  specific length, context-dependent. Separate, important standing rule
  attached to this: **connector stiffness must never be derived from the
  connector's own member length** (i.e. no EA/L or 12EI/L^3-style
  formula) -- it has to be a preset stiff value, matching the existing
  `kT`/`kB` convention already in `component_spec.py` (fixed values, not
  computed from any member geometry). Worth remembering specifically when
  connector lines get implemented, since a length-based stiffness formula
  is the natural default a general FEA connector element would use.

### 1. Step 1 output -- what does `y` represent? (in the OLD code)

- **Raised:** 14 Aug 2026
- **Resolved:** 14 Aug 2026
- **Outcome:** Traced end-to-end. `dn_map` (built from this `y`) is
  confirmed dead -- written once, never read again anywhere in the file
  except inside a plotting comment. Separately confirmed: mesh nodes are
  always created with `y=0.0`, regardless of station. So in the OLD code,
  `y` in the station data was never actually used to position anything.
  Superseded by items 2-4 above, which cover how the FRESH build should
  handle pipeline Y and X -- this old-code finding is historical
  background for that decision, not the fresh build's answer.

### `allc` needs a proper name

- **Raised:** 13 Aug 2026
- **Resolved:** 14 Aug 2026
- **Outcome:** renamed to `roller_stations`.
