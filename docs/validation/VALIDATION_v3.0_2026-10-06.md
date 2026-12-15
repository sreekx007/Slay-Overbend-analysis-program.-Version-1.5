# SLAY Overbend — Validation ledger v3.0

> ## 14 Oct 2026 — a roller bearing on an attached structure pushed the PIPE
>
> `contact_targets` bracketed every contact station in the PIPELINE's nodes,
> and an attached structure's depth entered the solve only as a scalar
> `lift` added to the arc target. The structure's own nodes appeared in no
> contact constraint, so a roller bearing on an EA-SB frame put its
> reaction on the pipe directly underneath itself: the lever arm from the
> bearing point to the connector had no path, and the frame carried nothing
> but its own weight. Measured on F1 Case 1 — SR2 at 394 kN with a 1.000 m
> arm, R × arm = 394 kN·m, and the frame's own moment 7.1 kN·m at every one
> of the 18 swept positions. `kB` had no effect whatever: X_c identical to
> four decimals from kB 0.05 to 10.
>
> **L135 / tracker item 29.** A station whose contact surface a structure
> owns now bears on that structure's nodes, selected by geometry — the
> nodes that LIE ON the surface the assembly reports — so the load crosses
> the frame as bending and enters the pipe at the connectors.
>
> | | X_c before | X_c after | published |
> |---|---|---|---|
> | EA-SB F1 Case 1 | 0.889% −61.3% | **1.812% −21.2%** | 2.30% |
> | EA-SB F2 Case 1 | 1.222% −45.4% | **2.014% −10.1%** | 2.24% |
> | EA-SB F2 Case 2 | 2.053% −14.4% | **2.224% −7.3%** | 2.40% |
> | EA-SB F2 Case 3 | 1.447% −42.8% | **2.251% −11.0%** | 2.53% |
> | EA-ST F2 Case 1 | 0.887% −5.3% | unchanged | 0.936% |
> | EA-ST F2 Case 2 | 1.534% +8.8% | unchanged | 1.410% |
>
> **The campaign split moves with it**: strain median 14.1% → **13.1%**,
> 39% → **40%** inside 10%, over the same 57 comparisons. Moment is
> untouched at a median 2.3% with 91% inside 10%, because Reference Study 2
> publishes no moment for this family.
>
> **What did NOT move, which is the gate.** Plain pipe, thick pipe and
> shroud are bit-identical — they take no contact on a structure — and
> EA-ST is untouched because a top structure is never contacted at all.
> That is 53 of the 57 comparisons unchanged, and the full suite passes at
> 845. The regression tests were written BEFORE the change and pass on both
> sides of it.
>
> **X_e moved the wrong way**, from −16.7%…−45.5% to a uniform
> −54.9%…−57.5%. See §5: a disagreement the same size on four geometries
> is a boundary definition, not a physics error.
>
> **EVERY OTHER EA-SB NUMBER IN THIS FILE PREDATES THIS CHANGE** — the
> 7 Oct tension study, the simplified-model comparison and the kB
> sensitivity table all quote the old values as their inputs and have not
> been re-run. They are history and are left as measured; §5 is the
> current statement.

> ## 7 Oct 2026 — four sweep defects fixed, a wrong lay tension found, and the whole ledger re-run
>
> Between them, L101, L105, L106 and the strain guard changed what a passage
> *is*, so every number below was re-run. The four, in the order they were
> found:
>
> | | |
> |---|---|
> | **L101** | five of seven TABLE XXXII passages had been truncating between 6.3% and 38.4% of their travel, and were compared to the paper anyway. Nothing in the artifact said so. |
> | **L105** | `lay_tension` took no `shift`, so the lay tension stayed bolted to one piece of steel for a whole passage while the terminal contact walked inboard — a free cantilever of travel-length with 100 MT on its unsupported tip. |
> | **L106** | nothing cut back the TRAVEL between positions. `solve` cuts back `lam`, which scales contact targets alone, so a formed plastic hinge stopped four of six shroud cases. |
> | **guard** | with the travel cutback in, S2-8 converged to a 96.7% strain and reported COMPLETE. A converged position whose strain runs past the end of the material table is now refused. |
>
> **And then a fifth, from outside the program.** Paper 2 was supplied later
> the same day. Its case tables audit clean, but its parameter block states
> `Pipeline Tension 100 mT` and both Paper 2 runners defaulted to **120** —
> `L107`. Every §5 figure, twelve in all, has been re-run at 100 MT. Unlike
> the four above, nothing in the repository could have caught this one: the
> paper it contradicted was not in the repository. Both papers are now cited
> in full under *How to read this*.
>
> **What moved, and what did not.** The blast radius is narrower than the
> defect list suggests, and the reason is worth stating: where a passage
> converged all the way, the frozen lay tension acted at the **stinger tip**,
> which `report.passage.zone` already cuts out of the reporting band. The
> reported peaks never saw it. It is the cases that **truncated** that moved.
>
> | table | verdict |
> |---|---|
> | **XI** diameter and tension | unchanged to four decimals; all six now confirmed at 100% of travel |
> | **XXIII / XXIV** component length | unchanged to four decimals (0.8470 against 0.8471, and so on); all six at 100% |
> | **XX / XXI** component wall | unchanged — strains under 1% of themselves, moments under 6 kN·m; all nine at 100% |
> | **X** stinger configuration | **moved**, +1.8% on config A — one of Paper 1's two 120 MT studies, and its highest tension |
> | **XXXI / XXXIV** shroud offset V | **moved hard** in configuration C: −39.9 … −73.4% became −5.4 … −22.1%. Configuration A's X3/X4 at the deep offsets had been *falling* with V, which is the wrong direction; they are now monotonic |
> | **XXXII / XXXIII** shroud L1 and L2 | **moved hard** — five of seven had been truncating; the dual-roller trend changed sign |
>
> Two things were found by the re-run itself, not by the fixes. `slide.passage`
> sweeps plain pipe over `4 × OD` with **no lead clearance**, while
> `completion`'s default is `L_comp + 1 + 1`; four study tools used the
> default, and a 20 in passage that had swept every metre reported **102%**
> and voided all six TABLE XI rows. `completion` now takes an explicit total
> and `slide.passage` returns the one it used. A **false VOID is as damaging
> as a false result**, and this ledger would have carried six of them.

> ## L100 — a roller could not bear on an in-line component. Now fixed.
>
> **6 Oct 2026.** `contact.header_nodes` chose the nodes a roller may bear
> on by `owner == 'pipeline'`, and a thick component's elements carry
> `owner='TP'`. The node chain had a hole exactly where the body sat,
> `_bracket` spanned it, and the body's interior nodes were held by **no
> contact constraint at all** — 19 of 21 nodes on the 40 D case. The
> component could not engage a roller it was sitting on.
>
> Keyed on `line_id` instead (an in-line body *is* the pipeline there), the
> affected cases were re-run. **Every result below is post-fix.** What it
> moved, against Paper 1:
>
> | | before | after |
> |---|---|---|
> | TABLE XX/XXI moment (9 cases, ≈2.5 D) | −2.4 … +6.7% | **−2.4 … +6.7%** (unchanged) |
> | TABLE XXIII/XXIV moment (6 cases, 2.5–40 D) | −2.3 … **−47.3%** | **−7.7 … +12.8%** |
> | TABLE XXIII/XXIV strain | +8.6 … **+62.2%** | **−31.6 … +8.6%** |
> | TABLE XXXIX moment | −6.5, −12.1% | **−5.3, −3.2%** |
>
> **The short-component table did not move at all**, and that is the
> strongest check on the diagnosis rather than a disappointment: at 2.5 D the
> old bracket was 1.25× an element, so there was almost nothing to fix. The
> error scaled with length — 20× an element at 40 D — and so did the
> correction.
>
> Two conclusions recorded here earlier are **withdrawn**: that
> long-component moments read 28–47% low (they read −7.7 to +12.8%), and the
> 608 mm bridging reading and the figures drawn from it. A third is
> **substantially changed** — see the saturation discussion in §2.
>
> `VALIDATION_v1.0` and `v2.0` are untouched and still carry the pre-fix
> numbers for comparison.

**The rebuild against the published results, table by table.**

Organised on the **papers' own table numbering**, so a row here can be
checked against the source without translation. One table per published
table: the paper's value and ours side by side, with the delta.

Peak strain **and peak bending moment** are reported for every case we have
run, whether or not the paper publishes a moment for it.

*6 Oct 2026. Branch `claude/program-rebuild-status-bya72s`. Supersedes
`VALIDATION_v2.0_2026-10-06.md`, which carried the same results spread over
more tables and mixed in two comparisons that are not rebuild-against-paper:
the original `run_slay` toolchain, and v1.0's superseded numbers. Both are
still in their own files.*

---

## How to read this

### The two sources

Both papers are by the same authors and the second continues the first. Cited
here in full because for most of this ledger's life they were not: §5 was
validated against transcribed case tables with no citation recorded, and
L107 is what that cost.

* **Paper 1** — Sreekanth Manakkattil Sivaraman and Jagannatha Venkataramana
  Reddy, *Toward AI-Assisted Conceptual Design of Subsea Inline Structures:
  Classification and Strain Behaviour of Inline Components during S-Lay
  Installation*. IJRASET, ISSN 2321-9653, **Vol. 14 Issue VII, July 2026**,
  p. 1127. doi [10.22214/ijraset.2026.84268](https://doi.org/10.22214/ijraset.2026.84268).
  Source of §§1–4: TABLE X, XI, XX, XXI, XXIII, XXIV, XXVI, XXXI, XXXII,
  XXXIII, XXXIV, XXXIX, XLI.
* **Paper 2** — same authors, *Advancing AI Assisted Conceptual Design of
  Subsea Inline Structures: Mechanical Behaviour of Pipeline-Mounted
  Structural Assemblies during S-Lay Installation*. IJRASET, **Vol. 14 Issue
  VIII, Aug 2026**, p. 394. doi [10.22214/ijraset.2026.84577](https://doi.org/10.22214/ijraset.2026.84577).
  Source of §5: the EA-ST and EA-SB case tables, and the X_c/X_i/X_e region
  scheme of its Fig. 38.

**Two conventions are the papers' own**, quoted rather than inferred, both
from Paper 2:

* *"Nominal Strains at element integration points are reported here."* This
  settles what the reference quantity is; see §8 item 2 for why it does not
  close the gap.
* *"Bulkheads and thick inline components required to physically anchor
  structures to the pipeline are intentionally NOT modelled… Reported strains
  are for relative comparison (pattern recognition), not absolute code
  compliance."* The paper itself does not claim its EA magnitudes are
  absolute, which is the frame to read §5's deltas in.

**Configuration is part of every number.** Unless a table says otherwise:
406.4 × 21 mm pipe, **9 m roller spacing** (the paper's, stated once in its
model description), 2 × OD element length (the paper's mesh), J2 plasticity,
and the pipe centreline riding at `R + r_roller + OD/2` — the physical
contact surface, with `r_roller` = 0.3 m.

**The steel is DNV Grade 450**, API 5L X65-equivalent: SMYS 450 MPa,
certificate 448 MPa, E = 207 GPa, Ramberg-Osgood n = 20.59. We run its
incremental J2 form, a table from 360 to 530 MPa over 0 to 5.26% plastic
strain at E = 210 GPa. The 360 MPa is where the round-house curve leaves the
elastic line — 0.800 × 450 — **not** a grade SMYS.

**We report a passage envelope; the papers report a single analysis.** An
envelope is a maximum over the whole travel and cannot be *below* a single
position of the same case, so this offset explains us reading high and never
low. Measured directly on a thick-pipe case: the envelope is **24.6% above**
a single-position solve at the start.

**Two known offsets besides that**, both documented and neither a bug:

* *The R-trend divergence.* Abaqus amplification rises with stinger radius
  and the Python toolchain's falls; they cross near R = 80 m. A delta that
  is high at R = 70 and low at R = 105 is the signature, not noise.
* *Mesh.* No component case is converged at 2 × OD, and refinement moves the
  answer. Where a region holds one or two elements the figure is reporting a
  mesh rather than a strain field, and the element count is given.

**§6 is not validation.** Every other section compares this build against a
published number. §6 reduces a layout to a simplified stand-in and compares
it against §2's own rows, because neither paper defines the component. It is
kept in this file because it is measured on the same build and would
otherwise have nowhere honest to live, not because it carries the same
weight.

**A dash means not measured, never zero.** A region that holds no elements
at a given mesh is shown `—`.

---

## 1. Plain pipe — Paper 1 TABLE X and XI

### TABLE X — peak strain by stinger configuration

*16 in pipeline, 120 MT. Paper's governing phase: Phase 1.*

*`tools/study_table_x.py`. All three sweep 100% of their travel.*

| Config | R | Paper 1 strain | ours | Δ | ours BM | Paper BM |
|---|---|---|---|---|---|---|
| A | 70 m | 0.46% | 0.5468% | **+18.9%** | 1258 kN·m | not published |
| B | 85 m | 0.38% | 0.4070% | **+7.1%** | 1185 kN·m | not published |
| C | 105 m | 0.32% | 0.2965% | **−7.3%** | 1072 kN·m | not published |

*Re-run 7 Oct. This is Paper 1's **120 MT** table — one of two, with the
S1 shroud series behind TABLE XXXI configuration B — and the only one whose
values moved: config A from 0.5373% to 0.5468%, about +1.8%. B and
C moved under 1%. Whether that is L105 or the step size this runner uses is
not established — the earlier numbers were produced ad hoc and the step was
not recorded — so it is reported as a change, not attributed.*

Monotonic high-to-low across the radii — the R-trend divergence, crossing
between 85 and 105 m, with best agreement at R = 85 where the two curves
cross.

### TABLE XI — diameter and tension at R = 70

*`tools/study_table_xi.py`. Re-run 7 Oct: **unchanged to four decimals**, and all six now confirmed at 100% of their travel (they first came back VOID on a false completion check — see the banner). **All six converged**, zero-tension rows
included — the stated risk that a one-sided roller cannot pull did not
materialise.*

| Pipe | T | Paper FEA | ours | Δ | `D/2R` | ours vs `D/2R` | **paper vs `D/2R`** | ours BM |
|---|---|---|---|---|---|---|---|---|
| 6" (168 × 21) | 0 MT | 0.13% | 0.1428% | +9.9% | 0.120% | **+18.8%** | **+8%** | 94 kN·m |
| 6" | 100 MT | 0.29% | 0.3391% | +16.9% | — | — | — | 137 kN·m |
| 16" (406 × 21) | 0 MT | 0.33% | 0.3536% | **+7.2%** | 0.290% | **+21.8%** | **+14%** | 1207 kN·m |
| 16" | 100 MT | 0.42% | 0.5280% | +25.7% | — | — | — | 1258 kN·m |
| 20" (508 × 21) | 0 MT | 0.42% | 0.4888% | +16.4% | 0.363% | **+34.7%** | **+17%** | 2033 kN·m |
| 20" | 100 MT | 0.54% | 0.6352% | +17.6% | — | — | — | 2075 kN·m |

**This is the only block in either paper that checks against something other
than an FEA.** At zero tension the pipe is bent to the stinger arc and
nothing else, so `ε = D/2R` is exact with no solver in it. Our closed form
reproduces the paper's own analytical column to under 1% at all three
diameters (0.120 / 0.290 / 0.363 against its 0.12 / 0.29 / 0.36), which pins
the reference axis before any result is read against it.

**The qualitative finding is reproduced: the FEA-to-analytical gap widens
with diameter.** Paper 1 reports +8 → +14 → +17%; we read +18.8 → +21.8 →
+34.7%. Both rise monotonically, so the mechanism the paper identifies —
discrete roller supports concentrating curvature above the pure-bending
value, more so as the pipe stiffens — is present in our model too.

**But our gap is roughly double the paper's at every diameter, and that is
the most load-bearing disagreement in this file.** Everywhere else a
disagreement could be a shared modelling choice cancelling differently on
the two sides. Here one side is arithmetic. Our excess over pure bending is
+18.8 / +21.8 / +34.7% where Abaqus reads +8 / +14 / +17%, so we concentrate
roughly twice as much strain at a roller as the benchmark does, measured
against a reference neither model can argue with.

That is consistent with — and independent evidence for — the two offsets
already recorded: the envelope-versus-single-position offset (we take a
maximum over the travel and cannot read low), and extreme-fibre strain
against the papers' nominal strain at integration points. Both inflate a
local peak at a contact point without touching the section force, and §2's
bending moments agreeing to a few percent while strains disagree by 10–17%
is the same pattern.

**Bending moment is unpublished for this table**, so these are predictions.
They scale as expected: 94 → 1207 → 2033 kN·m at zero tension, close to the
`I/c` ratio of the three sections.

---

## 2. Thick pipe — Paper 1 TABLE XX, XXI, XXIII, XXIV, XXVI

### TABLE XX and XXI — wall thickness variation

*L = 1000 mm (≈2.5 D), 100 MT. Constant bore, `OD_comp = ID + 2t` — the
paper's own convention; our 53 mm case computes OD 470.4 mm and I/Ip = 3.248
against its stated 471 mm and ~3.2×. Paper's peak location: pipe-to-component
junction at the 2nd stinger roller, Phase 1.*

**Bending moment is read ON THE COMPONENT BODY**, which is where TABLE XXI
reports it — its location column says "near component midspan, at the
instant a roller is below midspan". The pipeline's own maximum is given
beside it because the two are close and it is the quantity an unqualified
"peak moment" would return.

*`tools/study_table_xx.py`. Re-run 7 Oct; all nine sweep 100% of their
travel.*

| Case | t | R | Paper strain | ours | Δ | Paper BM | ours, body | Δ | ours, pipe |
|---|---|---|---|---|---|---|---|---|---|
| A1 | 32 mm | 70 m | 0.562% | 0.6358% | +13.1% | 1311 kN·m | 1299.2 kN·m | **−0.9%** | 1284.6 |
| A1 | | 85 m | 0.473% | 0.4804% | **+1.6%** | 1251 kN·m | 1247.1 | **−0.3%** | 1236.0 |
| A1 | | 100 m | 0.339% | 0.3771% | +11.2% | 1131 kN·m | 1182.7 | +4.6% | 1174.5 |
| A2 | 42 mm | 70 m | 0.647% | 0.7015% | +8.4% | 1347 kN·m | 1320.6 | **−2.0%** | 1304.4 |
| A2 | | 85 m | 0.508% | 0.5452% | +7.3% | 1288 kN·m | 1276.1 | **−0.9%** | 1263.0 |
| A2 | | 100 m | 0.358% | 0.4183% | +16.8% | 1144 kN·m | 1212.7 | +6.0% | 1204.3 |
| A3 | 53 mm | 70 m | 0.727% | 0.7701% | **+5.9%** | 1366 kN·m | 1337.5 | **−2.1%** | 1320.0 |
| A3 | | 85 m | 0.556% | 0.6127% | +10.2% | 1311 kN·m | 1297.0 | **−1.1%** | 1284.0 |
| A3 | | 100 m | 0.395% | 0.4487% | +13.6% | 1184 kN·m | 1230.8 | +4.0% | 1220.9 |

*Essentially unchanged by the re-run — strains moved under 1% of themselves
(0.6298 → 0.6358, 0.4815 → 0.4804, and so on) and the body moments by under
6 kN·m. These are 2.5 D components whose passages already completed, so they
are in the same class as TABLE XXIII/XXIV: the frozen lay tension acted at
the stinger tip, outside the reporting band.*

**The moment agreement is the strongest in the ledger** — eight of nine
within 6%, six of nine within 2.1% — and it is one-sided by radius: negative
at R = 70 and 85, positive at R = 100. The strain is high against the paper
in every one of the nine.
| A3 | | 100 m | 0.425% | 0.4489% | **+5.6%** | 1150 kN·m | 1228 kN·m | +6.7% | 1221 |

**Bending moment agrees far better than strain: −2.4% to +6.7%, against
+1.8% to +17.0%.** That is the most useful single result in this file.

Moment is a section force — an integral over the section, set by the
curvature the rollers impose. Strain is a local extreme-fibre quantity read
off one element, and it carries the envelope offset, the mesh, and wherever
the peak happens to land. The two agreeing to different degrees says the
**global mechanics are right and the local strain reporting is where the
disagreement lives**, which is a much narrower place to look than "the model
reads high".

The moment delta also flips sign with radius — negative at R = 70 and 85,
positive at R = 100 — which is the R-trend divergence again, visible in a
quantity that is otherwise in good agreement.

*The component body carries 0.3 to 1.0% more moment than the pipeline
either side of it, consistently, which is what a locally stiffer section in
a displacement-controlled bend should do. The distinction is small here and
is kept because it is not small everywhere: on the long components of
TABLE XXIII it is the difference between answering the paper's question and
a different one.*

### TABLE XXIII and XXIV — component length

*`tools/study_table_xxiii.py`. 100 MT. **The wall thickness is not constant
across radii** — TABLE XXII specifies 65 mm (3.1×) at R = 70 and 53 mm
(2.5×) at R = 85, so the two radii are different components, not one
component at two radii. All six converged.*

*Moment on the **component body**, as TABLE XXIV reports it ("component
midspan / roller below midspan"), with the pipeline's own maximum beside it.*

| R | Length | t | Paper strain | ours | Δ | Paper BM | ours, body | Δ | ours, pipe |
|---|---|---|---|---|---|---|---|---|---|
| 70 m | 2.5 D | 65 mm | 0.780% | 0.8471% | **+8.6%** | 1384 kN·m | 1352 kN·m | **−2.3%** | 1333 |
| 70 m | 10 D | 65 mm | 1.499% | 1.4161% | **−5.5%** | 1650 kN·m | 1604 kN·m | **−2.8%** | 1393 |
| 70 m | 20 D | 65 mm | 2.514% | 1.9763% | −21.4% | 2223 kN·m | 2053 kN·m | **−7.7%** | 1428 |
| 85 m | 10 D | 53 mm | 1.104% | 0.9267% | −16.1% | 1581 kN·m | 1494 kN·m | **−5.5%** | 1344 |
| 85 m | 20 D | 53 mm | 1.861% | 1.2728% | −31.6% | 1977 kN·m | 1848 kN·m | **−6.5%** | 1382 |
| 85 m | 40 D | 53 mm | 1.914% | 1.6413% | −14.2% | 2883 kN·m | 3253 kN·m | +12.8% | 1409 |

*Figures redrawn 6 Oct at profile schema 1.4.0, which put the reported pipe
on the roller TOPS rather than through the axles (L099). The strain and
moment are unchanged — the lift is a rigid translation — and so is every
`off_arc` figure below, which was always measured relative to contact.*

**Re-run 7 Oct after L105 and L106, and nothing material changed** — 0.8470
against 0.8471, 1.4156 against 1.4161, 1.9757 against 1.9763, 0.9265 against
0.9267, 1.2724 against 1.2728, 1.6418 against 1.6413; the 40 D moment moved
from +12.8% to +13.0%. All six are now confirmed at 100% of their travel
(11/11, 18/18, 29/29, 18/18, 30/30, 50/50 positions).

*That is a result, not a non-event.* It is what bounds the blast radius of
those two defects to passages that **truncated**: where one converged all
the way, the frozen lay tension acted at the stinger tip, which
`report.passage.zone` already cuts out of the reporting band. The saturation
reading is unchanged too — ours +29.0% strain and +76.3% moment from 20 D to
40 D, against the paper's +2.8% and +45.8%.

**Drawn at the governing step**, both cases, from the profile artifacts:
`docs/diagrams/tp_L20D_R85_maxBM.png` and `tp_L40D_R85_maxBM.png` — the step
at which the **component body** carries its maximum moment, which is what
TABLE XXIV reports. *Post-L100; the governing step itself moved, from 9 to
15 and from 43 to 49.*

| | 20 D, step 15 | 40 D, step 49 |
|---|---|---|
| shift | 5.283 m | 18.256 m |
| body moment | 1848 kN·m | 3253 kN·m |
| pipeline moment at that step | 1196 kN·m | 1350 kN·m |
| **body / pipeline** | **+54.5%** | **+141.0%** |
| component spans | x −13.3 … −5.2 | x −26.0 … −10.1 |
| lift outboard of its catenary end | 133 mm | 254 mm |
| lift on the component | 31 … 122 mm | 2 … 240 mm |
| its deflection off its own chord | −44 mm | −292 mm |

**The body now takes the load into itself, and that is the whole finding.**
Before L100 the component carried 1–3% more moment than the pipeline either
side of it; it now carries 54% and 141% more. That is a stiffer section doing
what a stiffer section should in a displacement-controlled bend, and it could
not happen while the body's interior nodes were held by no contact.

**So the reading recorded here before is withdrawn, and it was exactly
backwards.** The 1–3% separation was offered as "the first positive evidence"
that our component never engaged a second roller the way the reference's
does. It was evidence of the defect that prevented it. The 608 mm bridging
figure goes with it: the leading-end lift is now 254 mm at 40 D, and the
component's own deflection — 292 mm off its chord, which the old drawing
could not show at all — is most of what that number was measuring.

*What the figures are good for now:* the component visibly bends, rests on
the rollers it spans, and separates from the pipeline in moment. What they
are not: a settled account of the remaining strain shortfall, which is
−14.2% at 40 D and −31.6% at 20 D with the moments inside 7.7%.

the component were doing what the paper's saturation describes — spanning
two rollers and taking the extra stiffness into its own section — the body
would be pulling away from the pipeline as it lengthens, far more than this.
It barely separates, which is the same story the moment deltas tell from the
other side.

> ### The double-roller saturation — now half reproduced
>
> The paper's finding is that past a certain length the component spans two
> rollers, so extra stiffness is carried by a second support rather than by
> curvature in the pipe: **strain flattens while the moment keeps climbing**.
>
> | R = 85, 20 D → 40 D | strain | moment |
> |---|---|---|
> | Paper 1 | **+2.8%** | **+45.8%** |
> | ours, before L100 | +121.5% | +7.4% |
> | ours, after L100 | **+29.0%** | **+76.0%** |
>
> **Before the fix we produced the opposite of both halves.** Strain rose
> seventeen times faster than moment; the paper has moment rising sixteen
> times faster than strain. That inversion is now gone: moment climbs 2.6×
> faster than strain, which is the paper's qualitative behaviour and not
> ours.
>
> That it moved this way is a result in itself. The paper attributes the
> saturation to a component **engaging a second roller** — precisely the
> mechanism `header_nodes` denied the model. Fixing the cause moved the
> symptom, which is the kind of agreement between diagnosis and correction
> that a tuned parameter cannot produce.
>
> **It is reproduced in character, not in degree.** Our strain still rises
> 29% where the paper's rises 2.8%, so the plateau is softer than published.
> What remains is a real disagreement, no longer an inverted one.
>
> *The moment now overshoots* at 40 D — +12.8% against the paper, where
> every other length reads 2.3 to 7.7% low. 40 D is 16.3 m against a 9 m
> roller spacing, so the body spans nearly two full bays; whether the
> overshoot is the contact now engaging too readily, or the paper's own
> model letting go, is not settled here.

**Moment now agrees across the whole length range** — −7.7% to +12.8%,
against −2.3% to −47.3% before the fix. The claim recorded here earlier,
that TABLE XXI's good moment agreement was *specific to short components*,
is withdrawn: it was specific to components whose contact worked.

**Strain still falls away with length**, −5.5% at 10 D to −31.6% at 20 D,
and that is now the clean statement of what is left. It is one-sided LOW,
which is the opposite direction to every other strain disagreement in this
file, and it cannot be the envelope offset — an envelope cannot read low.

That it is strain-only, with the moments right, points back at §8's
local-strain-recovery question rather than away from it. A section force
that is correct while the extreme-fibre strain derived from it is 20–30% low
over long stiff bodies is what a recovery convention mismatch looks like —
and it is now the single open item that would explain the most rows.

### TABLE XXVI — two components, spacing

*`tools/study_table_xxvi.py`. Two 2.5 D bodies at 65 mm wall, R = 70 m,
100 MT. All three sweep 100% of their travel.*

| Case | Spacing | assembly span | Paper strain | ours | Δ | Paper BM | ours, body | Δ |
|---|---|---|---|---|---|---|---|---|
| C1 | 2.5 D | 3.048 m | 0.771% | 0.9253% | +20.0% | 1384 kN·m | 1369.8 kN·m | **−1.0%** |
| C2 | 10 D | 6.096 m | 0.760% | 0.8671% | +14.1% | 1371 kN·m | 1382.4 | **+0.8%** |
| C3 | 20 D | 10.160 m | 0.751% | 0.8362% | +11.3% | 1365 kN·m | 1352.1 | **−0.9%** |

**The sign agrees and the magnitude does not.** Both fall with spacing — the
paper 0.771 → 0.751%, a spread of 2.6%, and ours 0.9253 → 0.8362%, a spread
of 9.6%. The paper's conclusion is that the spacing is *negligible*; at 3.7×
its spread, ours is not. The moment is within 1% on all three, which is the
tightest agreement anywhere in this ledger.

**The configuration is inferred, and the inference is stated rather than
buried.** TABLE XXVI names no radius, tension or component. But its C1 row
reads 0.771% and **1384 kN·m**, and TABLE XXIII's B1 — R = 70 m, 100 MT, a
2.5 D body at 65 mm — reads 0.780% and the **same 1384 kN·m**. A shared
moment to four figures across two tables is not a coincidence, so C1 is read
as B1 with a second body added. If that reading is wrong the three rows move
together and the *trend*, which is what the table is about, survives it.

*The earlier note here — "it needs a two-component assembly we have not
built" — was wrong. `ils_builder` takes a list of components and has always
iterated over it; what was missing was a spec with two entries in it, which
is data. Checked before the runner was written: the archetype with a second
GD-TP at a distinct `id` and `centre_x` builds at all three spacings and
reports the spans those gaps imply.*

---

## 3. Shroud — Paper 1 TABLE XXXI, XXXIV, XXXII, XXXIII

Strain is reported by **region**, after TABLE XXIX: X1 catenary taper and
the pipe beyond it, X2/X3/X4 the deep section in thirds from the catenary
side, X5 the vessel taper and beyond. X2 is the paper's peak in every case
it ran. The five are a partition, so every element belongs to exactly one.

### TABLE XXXI and XXXIV — offset depth V

*All cases Phase 2 in the paper. `n` is the number of elements in X2 at this
mesh.*

*`tools/study_table_xxxi.py`. Re-run 7 Oct; all twelve sweep 100% of their
travel.*

| Config | V | Paper X2 | ours X2 | Δ | Paper X3 | ours X3 | Paper X4 | ours X4 | ours BM |
|---|---|---|---|---|---|---|---|---|---|
| R=85, 100 MT | 0.75 D | 0.62% | 0.5239% | −15.5% | 0.42% | 0.4773% | 0.35% | 0.4443% | 1247.5 kN·m |
| L1=10D, L2=2.5D | 1.00 D | 0.70% | 0.5973% | −14.7% | 0.55% | 0.5167% | 0.43% | 0.4584% | 1274.0 |
| | 1.50 D | 0.95% | 0.7332% | −22.8% | 0.75% | 0.5912% | 0.58% | 0.5066% | 1303.3 |
| | 2.00 D | 1.20% | 0.8820% | −26.5% | 0.88% | 0.6667% | 0.58% | 0.5560% | 1329.0 |
| | 2.50 D | 1.51% | 1.0338% | −31.5% | 1.07% | 0.7387% | 0.62% | 0.6043% | 1351.6 |
| | 3.00 D | 1.80% | 1.1852% | −34.2% | 1.20% | 0.8118% | 0.67% | 0.6391% | 1368.9 |
| R=70, 120 MT | 1.00 D | 0.808% | 0.8685% | **+7.5%** | — | — | — | 0.6675% | 1332.9 |
| L1=5D, L2=2.5D | 1.50 D | 0.970% | 0.9822% | **+1.3%** | — | — | — | 0.7308% | 1358.0 |
| | 2.00 D | 1.15% | 1.1410% | **−0.8%** | — | — | — | 0.8378% | 1372.3 |
| R=70, 100 MT | 1.00 D | 0.76% | 0.7187% | **−5.4%** | — | 0.5567% | — | 0.5386% | 1317.6 |
| L1=10D, L2=5D | 1.50 D | 1.03% | 0.8389% | −18.6% | — | 0.6084% | — | 0.5874% | 1335.0 |
| | 2.00 D | 1.23% | 0.9580% | −22.1% | — | 0.6699% | — | 0.6403% | 1352.6 |

**Configuration C is where the sweep defects were hiding**, and the change is
the largest in the ledger:

| V | before | after |
|---|---|---|
| 1.00 D | −39.9% | **−5.4%** |
| 1.50 D | −20.5% | −18.6% |
| 2.00 D | −73.4% | **−22.1%** |

Those three rows are the same geometry as TABLE XXXII's S2-3 and S2-6, run by
a different tool, and the two agree to four decimals — 0.7187% and 0.9580%
from both. That cross-check is kept deliberately: two tools, one answer.

**Configuration A's X3 and X4 moved at the deep offsets.** At V = 2.50 D and
3.00 D they had read 0.4538 / 0.4840% and 0.2451 / 0.2501% — *lower* than the
shallower offsets, which is the wrong direction and was visible in the old
table as a non-monotonicity nobody chased. They now read 0.7387 / 0.8118% and
0.6043 / 0.6391%, monotonic in V like every other column. The X2 column barely
moved (−33.6 → −31.5%, −35.7 → −34.2%), so this was a truncation eating the
deep-section tail, not a change in the peak.

**What did not change is the finding.** X2 is still monotonic in V and the
rate is still under-amplified against the paper in configuration A — −15.5%
at 0.75 D widening to −34.2% at 3.00 D. Configuration B, the shortest shroud
at the highest tension, agrees within 7.5%.

*X3 and X4 are published only for the R = 85 configuration (TABLE XXXIV).
The `—` in our X3 column at R = 70 / 120 MT is a region holding **no
elements**: L1 = 5 D makes each third 0.677 m against an 0.813 m element.*

**Reproduced: X2 rises monotonically with V in every configuration.** Offset
depth is the dominant parameter, which is this study's finding.

**Not reproduced: the amplification rate.** At R = 85 our X2 rises at a
constant 0.35% per diameter while the paper's rate climbs (0.32 → 0.62), so
the delta fans out from −15.5% to −35.7%. This is the clearest structural
disagreement in the file and it survived the contact-surface change
untouched.

**Read the element count before the delta.** X2 holds **one element** in
nine of these twelve cases. The closest agreement here — the R = 70 / 120 MT
rows at +5.0 / −0.3 / −0.7% — is also single-element, and whether it is
physics or two coarse-mesh errors cancelling is not established.

**Bending moment is remarkably flat** — 1248 to 1373 kN·m across a fourfold
range of offset depth, 10% from end to end, while X2 more than doubles. The
rollers impose the curvature and the shroud redistributes *where* the strain
appears without much changing the section force. The paper publishes no
moment for these cases, so this is a prediction rather than a comparison.

**X3 and X4 collapse past a depth threshold.** Between V = 1.5 D and 2.5 D at
R = 85, X3 goes 0.5914 → 0.4538% and X4 0.5068 → 0.2451%, where the paper has
X3 *rising* and X4 *plateauing*. A plateau and a collapse are different
mechanisms, and the paper's X4 plateau is one of its stated design insights.

> **One hypothesis would account for the rate, the collapse, and the peak
> migrating onto the taper at R = 70, all at once**: beyond a threshold depth
> our deep section lifts clear of the rollers, so the midspan and vessel
> thirds unload while the catenary-side edge takes everything. **Unverified.**
> The check is the station contact state at V = 1.5 D against V = 2.0 D, and
> the profile artifacts already hold it.

### Mesh — the dimensionally-matched case

*V = 1.0 D, L1 = 10 D, L2 = 2.5 D, R = 85, 100 MT. The `ILS-SH` archetype is
exactly this published case, so it is the one point where dimensions match
without re-dimensioning anything.*

| Mesh | Paper X2 0.70% | Δ | Paper X3 0.55% | Δ | Paper X4 0.43% | Δ | BM |
|---|---|---|---|---|---|---|---|
| 2 × OD | 0.5976% | −14.6% | 0.5170% | −6.0% | 0.4586% | +6.7% | 1274 kN·m |
| 1 × OD | 0.6668% | −4.7% | 0.5513% | **+0.2%** | 0.4778% | +11.1% | 1300 kN·m |
| 0.5 × OD | 0.7271% | **+3.9%** | 0.5381% | −2.2% | 0.5092% | +18.4% | 1315 kN·m |

**Refinement carries X2 through the published value**, crossing it between
1 × OD and 0.5 × OD, and **X3 agrees to 0.2%** at 1 × OD. X4 stays 7–18% high
and drifts *up* with refinement — the opposite of converging — and X4 is the
region the paper says plateaus.

**The X3/X2 ratio, settled from the source.** The paper's prose generalises
it as "typically 65–75%" (TABLE XXIX) and "approximately 65–70%", but its own
TABLE XXXIV gives 79% for this case and 68 / 79 / 79 / 73 / 71 / 67% across
the six — the generalisation does not contain its own V = 1.0 D entry. Ours
is 76.6% at the finest mesh, **−3.0%** against the case value. *Compare case
against case, never case against the prose summarising a spread of cases.*

### TABLE XXXII and XXXIII — deep-section and taper length

*R = 70 m, 100 MT, 9 m spacing. S2-4 is TABLE XXXIII; the rest are XXXII.
Strain is the X2 region peak, the quantity the paper tabulates.*

| case | L1 | L2 | V | rebuild X2 | paper | Δ | peak region | BM kN·m |
|------|-----|-----|-----|-----------|-------|-----|-----|---------|
| S2-1 | 2.5 D | 2.0 D | 1.0 D | 0.8911% | 0.78% | **+14.2%** | X2 | 1327.1 |
| S2-2 | 4.0 D | 5.0 D | 1.0 D | 0.7353% | 0.75% | **−2.0%** | X1 | 1317.5 |
| S2-3 | 10.0 D | 5.0 D | 1.0 D | 0.7187% | 0.76% | **−5.4%** | X1 | 1317.6 |
| S2-4 | 10.0 D | 1.0 D | 1.0 D | 0.9089% | 0.79% | **+15.1%** | X2 | 1345.1 |
| S2-6 | 10.0 D | 5.0 D | 2.0 D | 0.9580% | 1.23% | **−22.1%** | X1 | 1352.6 |
| S2-7 | 25.0 D | 2.0 D | 2.0 D | 1.0960% | 0.66% | **+66.1%** | X2 | 1342.4 |
| S2-8 | 50.0 D | 2.0 D | 2.0 D | 0.8553% | 0.59% | **+45.0%** | X1 | 1336.1 |

All seven sweep their full travel. Bending moment sits in a 2.7% band
(1317.5 – 1352.6 kN·m) across a 20-fold change in L1, which is its own
result: the moment is set by the stinger, not by the shroud.

**The two trends.**

*Control, V = 1 D, L1 2.5 → 10 D.* The paper finds this flat — 0.78 / 0.75 /
0.76, a spread of 3.8%. The rebuild gives 0.891 / 0.735 / 0.719, a spread of
19.4%. Not flat, and the disagreement is concentrated in S2-1, the shortest
shroud, which is also the only one of the three whose peak sits in X2 rather
than X1.

*Dual-roller, V = 2 D, L1 10 → 25 → 50 D.* The paper finds a 52% drop as the
shroud grows long enough to span two roller bays. The rebuild gives 0.958 /
1.096 / 0.855 — a drop of 10.7% from 10 D to 50 D. **The direction is now
reproduced**; the magnitude is not. Before the sweep defects below were
fixed, the same comparison read **+160%**, i.e. the opposite sign, so this is
the first version of this table in which the mechanism appears at all.

**Read this table against what it cost to get.** Every number here is
post-L101 and post-L105/L106, and the history is the reason to treat the two
remaining outliers (S2-7 +66.1%, S2-1 +14.2%) as open questions rather than
settled disagreements:

| | |
|---|---|
| L101 | five of the seven passages had been truncating between 6.3% and 38.4% of their travel, and were tabulated against the paper anyway |
| L105 | the lay tension stayed bolted to one piece of steel for a whole passage, leaving a free cantilever of travel-length with 100 MT on its tip |
| L106 | nothing cut back the TRAVEL between positions, so a formed plastic hinge stopped four of six cases |
| guard | with the travel cutback in, S2-8 converged to a 96.7% strain and reported COMPLETE; a converged position whose strain runs off the material table is now refused |

S2-8 is the clearest illustration: it has read 0.8511% (truncated at 10% of
travel), 22.4324% (complete, and nonsense), and 0.8553% (complete, guarded)
within a day. Only the last is a result.

---

## 4. Shroud with a thick pipe inside it — Paper 1 TABLE XXXIX and XLI

*R = 85, 100 MT. Shroud fixed at L1 = 10 D, L2 = 2.5 D, V = 1 D; the thick
pipe's length varies. Compared against the shroud-only baseline, which is the
`V = 1.0 D` row of §3 — the same geometry, so X2 means the same steel in
both.*

### TABLE XXXIX — thick pipe length

*`tools/study_table_xxxix.py`. Re-run 7 Oct; all three sweep 100% of their
travel.*

| Case | Thick pipe | Paper peak | ours X2 | overall | Δ | where ours peaks | Paper BM | ours, body | Δ |
|---|---|---|---|---|---|---|---|---|---|
| baseline | shroud only | 0.70% | 0.5973% | 0.6525% | −14.7% | **X1** | — | 1274.0 kN·m | — |
| 1 | 5 D | 0.952% | 0.8220% | 0.8220% | **−13.7%** | X2 | 1405 kN·m | 1314.1 | **−6.5%** |
| 2 | 10 D | 1.26% | *empty* | 1.2052% | **−4.3%** | **X1** | 1555 kN·m | 1365.0 | −12.2% |

*Post-L100. The moments improved from −6.5% and −12.1%; the strains moved
under 1.5%. The shroud-only baseline is unaffected by L100 — it steps no
section — so the amplification below is a changed numerator over an
unchanged denominator.*

**Case 2 needs its region label read carefully, and the paper's own wording
is the reason.** It calls Case 2's peak the "pipe-to-component junction at
X2". At 10 D the thick body is exactly as long as the deep section, so its
catenary-side junction sits at s = 6.983 — **precisely our X1/X2 boundary**.
Our peak lands 0.4 m outboard of it at s = 7.39, which our partition counts
as X1 and the paper counts as X2. It is the same piece of pipe and the same
mechanical feature; only the boundary convention differs, so 1.2204% against
1.26% is the like-for-like comparison and the X2-column value for that case
(0.1085%) is not. Case 1's 5 D body puts its junction inside X2 and needs no
such care.

That X2 column reading 0.1085% is itself informative rather than wrong: at
10 D the body fills the whole deep section, so X2, X3 and X4 all sit on stiff
pipe and read 0.10–0.11%. The strain leaves the deep section entirely and
concentrates at the junctions.

**The amplification over the shroud-only baseline is what this study is
about**, and it is reproduced in both cases:

| Case | Paper vs baseline | ours vs baseline |
|---|---|---|
| 1 (5 D) | +36.0% | **+37.6%** |
| 2 (10 D) | +80.0% | **+101.8%** |

Case 1 lands within 2 points of the published amplification. Case 2
overstates it, and the arithmetic says why: our absolute values agree far
better at the junction (−3.1%) than at the shroud-only baseline (−14.6%), so
the ratio between them inherits the baseline's shortfall.

Bending moment rises 1274 → 1314 → 1367 kN·m against the paper's
— / 1405 / 1555: the direction is reproduced and the magnitude understated,
by −6.5% and −12.1%.

### TABLE XLI — thick pipe location

*A 2.5 D body moved along the deep section. `tools/study_table_xxxix.py
--table XLI`; all four sweep 100% of their travel.*

| Case | Thick pipe at | Paper X2 | ours X2 | overall | Δ | Paper X4 | ours X4 | Paper BM | ours, body | Δ |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | shroud only | 0.70% | 0.5973% | 0.6525% | −14.7% | 0.35% | 0.4584% | — | 1274.0 kN·m | — |
| 1 | X2, catenary third | 0.901% | *empty* | 0.8132% | **−9.7%** | 0.49% | 0.4838% | 1362 kN·m | 1307.5 | **−4.0%** |
| 2 | X3, midspan | 0.744% | 0.6714% | 0.6714% | **−9.8%** | 0.59% | 0.5483% | 1310 kN·m | 1302.9 | **−0.5%** |
| 3 | X4, vessel third | 0.744% | 0.6811% | 0.6811% | **−8.4%** | 0.57% | *empty* | 1271 kN·m | 1287.5 | **+1.3%** |

**The paper's finding is reproduced.** It says peak strain stays at X2
wherever the body sits, and that putting the body *at* X2 is the worst case
because the stiffness discontinuity lands where curvature is highest. Our
overall peaks are 0.8132 / 0.6714 / 0.6811% — the catenary third is the worst
by 19%, and the other two are within 1.5% of each other, exactly as the paper
has them identical at 0.744%.

The strain is low by 8.4–9.8% across all three and the **moment is within 4%**,
tightening to −0.5% and +1.3% for the two mid-and-vessel positions.

*Two rows have an **empty** X2 or X4, and that is a partition boundary rather
than a measurement.* Where the thick body's junction lands within a
centimetre of one of our region boundaries, the region on the far side holds
no elements at this mesh. The difference is then taken on the **overall
peak** — the same steel and the same mechanical feature, counted into a
different region by a boundary that falls elsewhere. This is the same
ambiguity TABLE XXXIX's 10 D case carries, and the reason the region a peak
is *labelled* with is reported beside its value rather than instead of it.

---

## 5. External attached structures — Paper 2

*R = 85 m, **100 MT**. Strain reported by fastening, after Paper 2's Fig. 38:
**X_c** within 2 × pipe OD either side of a connector, **X_i** the interior
between two connectors, **X_e** outboard from X_c to the far field. F1 has
one connector and therefore no interior, and the paper tabulates none.*

*Re-run twice on 7 Oct: first after L105 and L106, then again at the correct
lay tension. **All six sweep 100% of their travel.** Everything below is from
the second run.*

> **L107 — these cases had been running at 120 MT, and Paper 2 says 100.**
> The paper states `Pipeline Tension 100 mT` in all three of its parameter
> blocks (Sec. VII.A for EA-ST, Sec. VIII.A for EA-SB, and the branch study;
> PDF pp. 24, 31, 39). Both runners defaulted to `120.0`, carried over from
> the Paper 1 runners they were written from — and Paper 1's TABLE X *is*
> 120 MT, so the number was not wrong in the file it came from. It was
> unfalsifiable here because the paper itself was not in the repository: only
> its case tables had been transcribed, and a per-case table is precisely
> what omits the parameter block every case shares.
>
> **What the correction moved.** EA-ST **tightened**, from (−3.5, +13.5) to
> (−5.3, +8.8). All four EA-SB cases moved 2–5 points further low. The
> scatter that §8 item 1 is about is **unchanged in character** — −14.4%
> beside −45.4%, −42.8% and −61.3% — so the tension was never its cause.
>
> | | X_c at 120 MT | X_c at 100 MT |
> |---|---|---|
> | EA-ST Case 1 | −3.5% | **−5.3%** |
> | EA-ST Case 2 | +13.5% | **+8.8%** |
> | EA-SB F1 Case 1 | −59.1% | **−61.3%** |
> | EA-SB F2 Case 1 | −42.4% | **−45.4%** |
> | EA-SB F2 Case 2 | −9.6% | **−14.4%** |
> | EA-SB F2 Case 3 | −40.4% | **−42.8%** |
>
> The 120 MT column is kept because it is the only evidence that tension does
> not explain the scatter, and because every §5 figure published in this
> ledger before 7 Oct 2026 came from it.

**The case tables were audited against the paper and are correct.** Every
dimension and every published value in §5 was checked against the PDF once it
was supplied: EA-ST F2 (P_c1 10 D / 20 D, kT 2.22 / 2.85, published
0.936 / 0.043 / 0.732 and 1.410 / 0.075 / 1.021), EA-SB F1 Case 1 (P_l1 5 D,
P_l2 2.5 D, P_v 2 D, kB 3.20, published 2.30 / 1.41) and EA-SB F2 Cases 1–3
(2.24 / 0.086 / 1.45, 2.40 / 0.086 / 1.52, 2.53 / 0.085 / 1.60) all match.
**So transcription is eliminated as the cause of the EA-SB scatter**, which
was §8 item 2 and was the candidate it named first.

| Case | Paper X_c | ours | Δ | Paper X_i | ours | Δ | Paper X_e | ours | Δ |
|---|---|---|---|---|---|---|---|---|---|
| EA-ST F2 Case 1 | 0.936% | 0.887% | **−5.3%** | 0.043% | 0.074% | +73.2% | 0.732% | 0.519% | −29.2% |
| EA-ST F2 Case 2 | 1.410% | 1.534% | **+8.8%** | 0.075% | 0.118% | +57.6% | 1.021% | 0.669% | −34.5% |
| EA-SB F1 Case 1 | 2.30% | 1.812% | **−21.2%** | — | — | — | 1.41% | 0.633% | −55.1% |
| EA-SB F2 Case 1 | 2.24% | 2.014% | **−10.1%** | 0.086% | 0.109% | +27.2% | 1.45% | 0.654% | −54.9% |
| EA-SB F2 Case 2 | 2.40% | 2.224% | **−7.3%** | 0.086% | 0.082% | −4.8% | 1.52% | 0.682% | −55.1% |
| EA-SB F2 Case 3 | 2.53% | 2.251% | **−11.0%** | 0.085% | 0.081% | −5.2% | 1.60% | 0.680% | −57.5% |

**Reproduced: the ordering X_c > X_e ≫ X_i, in five of the six cases.** That
is Paper 2's actual finding and the reason the scheme exists — a frame bolted
on at points concentrates strain at its fastenings, leaves the pipe between
them almost unstrained, and the pipe outboard reads the plain overbend.
X_c ≫ X_i holds in all five cases that have an interior, by factors of 9.2
to 17.5.

**The exception is EA-SB F1 Case 1, which inverts**: X_e 1.053% above X_c
0.889%, where the paper has 1.41% below 2.30%. It is the one single-connector
case in the set, so it is also the one case with no interior to be quiet and
nothing to share the fastening load with — and it is the worst X_c
disagreement in the ledger at −61.3%. **The inversion is not new and was
recorded here as holding "in all six cases" through two earlier revisions;
that was wrong at 120 MT too** (0.941 against 1.117%), and is corrected here.
Whatever is suppressing EA-SB's X_c is strongest exactly where the structure
has one attachment point, which is a sharper statement of §8 item 1 than
"connector placement" and the reason the placement sweep should start with
F1.

**The magnitudes, after the 14 Oct correction.** EA-ST agrees on X_c to
−5.3% and +8.8% and is untouched by it. **EA-SB now reads −7.3% to −21.2%**,
where it read −14.4% to −61.3% before, and the SCATTER is what moved: 47
points of spread across the four cases became 14. X_i, high by 36–73% on
every case that has one, is now −5.2% to +27.2%. Both are what a single
mechanism being wrong by a geometry-dependent amount looks like once it is
corrected, and neither is a tuning: nothing in the model was fitted to these
numbers.

**Four candidate causes for EA-SB were eliminated and the fifth was the
cause.** Not truncation (L105/L106 — all six sweep their full travel), not
the lay tension (L107 — correcting it left the scatter intact), not
transcription (audited against the PDF above), and not the frame's stiffness
`kB` (X_c identical to four decimals across kB 0.05 to 10 on F1 Case 1,
because a frame carrying no load cannot have a stiffness that matters). The
cause was the LOAD PATH: a roller bearing on the structure pushed the pipe
directly under itself instead of pushing the structure, so the lever arm to
the connector had no path and the frame carried nothing but its own weight —
7.1 kN·m at every one of 18 swept positions, against an R × arm of 394 kN·m.
L135, tracker item 29, fixed 14 Oct 2026.

**X_e is parked by instruction, and the 14 Oct correction sharpened the
question.** Its boundary follows Paper 2's *figures*, not its prose: the text
says "pipeline outside the structures" while Figs 27 and 38 draw X_e running
up to where X_c begins. Implementing the prose moved X_e from −10% to −45%.
*That comparison was measured at 120 MT and has not been re-run; it is a
comparison between two boundary definitions on the same model, so L107 moves
both sides of it.* **What changed on 14 Oct is that EA-SB's X_e went from
scattering, −16.7% to −45.5%, to sitting at a uniform −54.9% to −57.5% on
all four cases.** A disagreement that is the same size on four different
geometries is a definition, not a physics error, which is the strongest
evidence yet that the boundary — not the model — is what is wrong here. It
is the next thread.

**F1D and F2D are refused, not approximated.** A `D` connector is a deadband
and needs an active set as well as a co-rotating frame; with the frame alone
it would behave as an always-shut `S`, a different joint silently answering a
different question.

### PS layouts — prediction, not validation

**Paper 2 publishes F1 and F2 only**, so nothing below has a published
counterpart. `PS` is `(None, 'P', None, 'S', None)` — a pin at slot 2 and a
*skewed* roller at slot 4 — and these are the **same case dimensions** as the
F2 rows above, so the honest comparison is against our own F2 numbers.

*Run 7 Oct at **100 MT**, the same correction as the published cases above
(L107); all six sweep 100% of their travel. Both columns are from the same
tension, so the comparison is internal and the correction largely cancels out
of it — the X_c fall moved from 26–77% to 26.4–76.7% and no conclusion below
changed. The one thing that did move is worth having: under F2 at 120 MT,
EA-ST's X_i reached X_c exactly; at 100 MT it **passes** it in Case 2. The
earlier note that EA-SB "truncates at 20% of its travel and its values are
lower bounds" no longer holds — that was L105 and L106, and both are fixed.*

| Case | X_c, F2 | X_c, PS | | X_i, F2 | X_i, PS |
|---|---|---|---|---|---|
| EA-ST Case 1 | 0.887% | 0.357% | **−59.8%** | 0.074% | **0.355%** |
| EA-ST Case 2 | 1.534% | 0.358% | **−76.7%** | 0.118% | **0.361%** |
| EA-SB F1 Case 1 | 0.889% | 1.029% | +15.7% | — | — |
| EA-SB F2 Case 1 | 1.222% | 0.900% | −26.4% | 0.133% | **0.616%** |
| EA-SB F2 Case 2 | 2.053% | 1.033% | −49.7% | 0.117% | **0.722%** |
| EA-SB F2 Case 3 | 1.447% | 0.909% | −37.2% | 0.121% | **0.595%** |

> **RE-RUN 15 Oct 2026, after item 29.** The rows above compare the stand-in
> against the detailed model as it was BEFORE the contact load path was
> corrected, and are kept as history. Against the corrected detail the same
> stand-in — unchanged, and checked to be unchanged — reads:
>
> | | GD-Simple | detail, now | Δ | Δ on 8 Oct |
> |---|---|---|---|---|
> | EA-SB F2 Case 1 | 1.3470% | 2.014% | **−33.1%** | +10.2% |
> | EA-SB F2 Case 2 | 2.1857% | 2.224% | **−1.7%** | +6.5% |
> | EA-SB F2 Case 3 | 1.5679% | 2.251% | **−30.3%** | +8.4% |
>
> The stand-in went from over-predicting by a mean +8.4% in a 3.7-point band
> to under-predicting by a mean −21.7% in a 31.4-point band. The mechanism
> is the one the 8 Oct study named as a candidate: the detailed model now
> concentrates the roller reaction at two connectors while the stand-in
> still spreads it over a 13.7 or 18.7 D shroud footprint, and a spread load
> under-predicts a concentrated peak. **The agreement on 8 Oct was two
> models being wrong in the same direction.**
> `ils_simple_studies/2026-10_reduction_checks/RESULTS_EASB_F2_2026-10-15.txt`; `tools/study_easb_simple.py`.

**One mechanism, in both archetypes.** A pin and a skewed roller cannot carry
the moment an F connector carries, so they *relieve the fastening* — X_c
falls, by 26–77% in five of the six cases. What they cannot do is shield the
pipe between them, so the interior stops being quiet: X_i rises by a factor
of 4.6–6.2 in all three EA-SB F2 cases and, in EA-ST, **catches X_c
outright** — 0.357 against 0.355% in Case 1, and 0.358 against 0.361% in
Case 2, where the interior is now the higher of the two.

That second half is the part worth noticing. Under F2 the design question is
"how bad is it at the fastening"; under PS the peak is no longer at the
fastening at all, and the X_c/X_i/X_e partition — which exists because the
paper found X_c ≫ X_i — stops carrying the information it was built to
carry. EA-SB F1 is the one case where X_c *rises*, and it has a single
connector, so there is no interior for the load to move into.

**The earlier figures recorded here, X_c 0.601 / 0.357% for F2 / PS, are
withdrawn.** They came from truncated passages on a frozen lay tension, and
the 120 MT figures that replaced them are superseded in turn by L107. The
qualitative reading all three supported — the connector is relieved and the
shielding is lost — has survived every one of those corrections, and is now
stronger than when it was first recorded: a 41% fall became 59–77%, and "X_i
rises to equal X_c" became, in EA-ST Case 2, X_i *above* X_c.

**F1D and F2D are refused, not approximated.** A `D` connector is a deadband
and needs an active set as well as a co-rotating frame; with the frame alone
it would behave as an always-shut `S`, a different joint silently answering a
different question.

*The `S` in a PS layout is itself refused by the mesher under G9 and is
emitted only through `emit_unenforced_conn_types={'S'}` — the narrow opt-in
where the mesher emits the joint and the caller takes on enforcing it.
Checked before these runs rather than assumed: one skewed row is resolved and
one applied, every Newton iteration, in a co-rotating frame. Had it resolved
none, the opt-in would have deleted the constraint and these numbers would be
a G9 violation routed around rather than respected.*

---

## 6. Simplified models — GD-Simple

*New 8 Oct 2026. **Nothing in this section is validation.** Neither paper
defines a GD-Simple, so there is no published counterpart and no delta
against a reference. What the "GD-TP" column holds is **our own earlier
result** for the layout each case was reduced from — §2's numbers, produced
by this same build — so every comparison here is internal.*

### What a simplified model is for

A real inline structure is a specific piece of hardware: a wall thickness, a
bore, an outside diameter, a taper, sometimes a frame. Most of that detail
never reaches the overbend answer, which responds to three things — how
**stiff** the assembly is, how **long** it is, and how far it holds the pipe
**off** the rollers. A simplified model states those three directly and
nothing else, so a layout can be explored before its hardware exists.

**GD-Simple** is that model: a bounded length of pipe carrying the
**pipeline's own section**, whose elastic modulus is a free parameter and
which never yields, riding an offset shroud that takes the roller contact.

    real layout             measured              ILS-SIMPLE
    --------------------    ------------------    -------------------------
    GD-TP, t 53 mm, 20 D    EI / EI_pipe 3.248    body: E 682 GPa, pipe
    OD_comp 470.4 mm        L    8.128 m          section, fully elastic
                            depth 235.2 mm        shroud: V 235.2 mm,
                                                  L1 + 2·L2 = 8.128 m

**It is a composite, not a mirrored component.** There is no `GD-Simple`
class and there must not be one here: `component_spec.py`, `ils_builder.py`
*and* `fixtures/standard_ils_layouts.json` are all mirrored and hashed (G7).
It is assembled in `slay/define/simple.py` out of two codes the mirror
already has — a **neutral `GD-TP`** (`t_comp == t_pipe` exactly, so no
section step, legal since the 5 Sep 2026 relaxation) over a **`GD-SH`** —
and handed to the mirrored builder, which stays the author of what a
component *is*.

### The reduction, rule by rule

`slay/define/simplify.py` measures a layout and derives the five parameters;
`tools/simplify_ils.py` is the command line and writes
`ils_simple_studies/2026-10_reduction_checks/<case>.json`; `tools/plot_simple_ils.py` reads that file and
draws the two components together. Same generator/reader split as the
profile pair (G13) — the reduction is written down, and the figure reads it
rather than re-deriving it.

**Everything is measured off the built assembly, never read from the spec.**
`section_at` gives the section and its owner at any station; `contact_at`
gives the surface a roller would touch. This is the rule `report.regions`
already follows, and for the same reason: `ils_builder` is the author of what
a component *is*, so a reduction computed from the definition would describe
the component we asked for rather than the one the builder made. The payoff
is concrete — **the depth rule needs no formula.** `contact_at` returns
235.2 mm for the 53 mm wall, which *is* `OD_comp/2`, without the module ever
writing that down. The same code therefore reduces whatever was actually
built.

| Quantity | Rule | Holds? |
|---|---|---|
| **Length** | the body spans what the original spanned, and the shroud's **total** footprint `L1 + 2·L2` matches it too | **exact** |
| **Depth** | the shroud's bottom flat goes where the original's own contact surface was, so the roller sees the same elevation | **exact** |
| **Bending** | `E = E_steel · I_comp / I_pipe` reproduces `EI` on the pipeline section | **exact** |
| **Axial** | `EA` then comes out as `E · A_pipe` | **no** |

**`EA` cannot be matched as well, and that is arithmetic rather than a
defect.** One modulus on a fixed section cannot satisfy two stiffnesses at
once, because `A_comp/A_pipe` and `I_comp/I_pipe` are different ratios. `EI`
is the one chosen because the overbend is displacement-controlled bending.
The error is carried on the result (`EA_error`) rather than left to be
discovered, and it **grows with the wall** — area grows faster than the
second moment that sets `E_equiv`:

| wall | `I_comp/I_pipe` | `A_comp/A_pipe` | `EA` error |
|---|---|---|---|
| 32 mm | 1.664 | 1.567 | **+6.2%** |
| 42 mm | 2.363 | 2.109 | +12.0% |
| 53 mm | 3.248 | 2.733 | **+18.8%** |
| 65 mm | 4.366 | 3.449 | **+26.6%** |

**Two further differences are deliberate, not errors.** The stand-in keeps
the **pipeline's** extreme-fibre distance (203.2 mm, not `OD_comp/2`), so the
same curvature gives a lower strain than the original's section would; and
the body is **elastic** where the original is J2. Both are what make the
model simple: stiffness is the only thing that moved.

**`L2 = 0` is unbuildable.** The exact equivalent of a GD-TP's abrupt step is
a shroud with no taper, and the mirrored `OffsetShroud.validate` refuses it —
*"GD-SH: V, L1 and L2 must be positive"*. Checked against the mirror
directly: `L2 = 0` raises, `L2 = 1e-9` is accepted. `TAPER_MIN` is **0.1 mm**,
reusing `regions.FLAT_TOL` rather than choosing a second number for the same
job; `simple_geometry` measures such a shroud as all-flat, which is the
intent. A true zero taper needs raising upstream (L111).

**A sharp taper raises no contact problem, and this was measured rather than
assumed.** The contact normal comes from the *station* —
`to_model_frame(st.normal)`, the roller's arc normal — and the component
contributes only a scalar `lift = contact_at(x).y − OD/2` to the target.
`ContactAdvice`, the thing that says a taper's normal tilts, has **no
consumers anywhere in the codebase**. Across the 0.1 mm taper the lift ramps
linearly and continuously (0 → 8 → 16 → 24 → 32 mm), and the GD-TP it
replaces is **sharper still** — a true step, 32 mm at the end and 0 mm one
micron later. GD-SH's geometry nodes are `PREFERRED`, not `MANDATORY`, so no
node is forced at the tip and none is needed.

**Refused rather than approximated**, each by name and with the missing rule
stated: a tapered body (GD-TT carries 1005 diameters over its span, and which
average is right depends on where the curvature is); two section-owning
bodies (combining stiffnesses in series has no implemented rule); a layout
with no section owner (a bare GD-SH, an EA structure — nothing to reduce);
and a body that owns a section but no contact (ILS-SHTP's thick pipe sits
*inside* a shroud, so its depth is not what a roller touches).

### Regions — Xb and Xe

Two regions, and the boundary is the **body's** extent, not the shroud's:

* **Xb** — inside the body of the component: the elastic span, carrying the
  pipeline section at the body modulus.
* **Xe** — outside it: the pipeline either side. **Two spans, not one** — it
  is the complement of Xb, so no single interval names it and `region_peaks`
  carries both in `spans`.

Drawn on the body because `L_body` and the shroud's `L1`/`L2` are
independent by construction; keying Xb on the shroud would report the elastic
span as whatever the shroud happened to be. `SimpleGeometry` subclasses
`OffsetGeometry` so the inherited `s_*` fields stay the **shroud** footprint
that `body_peaks` and `peak_on_shroud` already read, and only `bounds`
differs. `body_covers_shroud` says whether Xb contains the whole elevated
zone; where it is false, part of the lift sits in Xe and the two regions stop
being "component" and "pipeline". **Checked on all ten cases below: true for every one**, which the `match='total'` reduction rule guarantees by construction and the check confirms rather than assumes.

### The control, and why the obvious control is wrong

At `E = E_steel` the body differs from plain pipe in exactly one way — it
cannot yield — so **where nothing yields it must be indistinguishable**.
Measured at R = 250 m: **Xb 0.2031% against Xe 0.2031%, ratio 1.000.** That
single figure verifies the whole chain at once: the modulus override landed,
the elastic law landed, and the region boundary is where the body is.

The same case at R = 85 m gives Xb 0.3161% against Xe 1.1110%, ratio 0.285 —
and that is a **result, not a defect**. The pipe either side is plastic at
1.1% with its tangent collapsed to `E·H/(E+H)`; the body cannot yield, stays
on the full 210 GPa, becomes the far stiffer member and sheds curvature
outboard while taking more moment. Against a bare shroud of the same V, L1
and L2, which peaks at 0.8223%, inserting a non-yielding body of the
pipeline's *own* section makes the adjacent pipe **35% worse**.

### The ten GD-TP cases

Selected from §2 to span the axes and, in the second five, to **close three
sweeps** rather than add scattered points: length 2.5 → 40 D on two
different walls, and radius 70/85/100 at a fixed wall and length. B3 carries
the worst strain disagreement in the ledger and B4 the only moment
overshoot, so both open items in §2 are represented.

| Case | Table | R | L | wall | `EI/EI_p` | body **E** | V | lift |
|---|---|---|---|---|---|---|---|---|
| **B1** | XXIII | 70 m | 2.5 D | 65 mm | 4.366 | 917 GPa | 0.608 D | 44.0 mm |
| **B2** | XXIII | 70 m | 10 D | 65 mm | 4.366 | 917 GPa | 0.608 D | 44.0 mm |
| **B3_R70** | XXIII | 70 m | 20 D | 65 mm | 4.366 | 917 GPa | 0.608 D | 44.0 mm |
| **A3_R85** | XX | 85 m | 2.5 D | 53 mm | 3.248 | 682 GPa | 0.579 D | 32.0 mm |
| **B2_R85** | XXIII | 85 m | 10 D | 53 mm | 3.248 | 682 GPa | 0.579 D | 32.0 mm |
| **B3** | XXIII | 85 m | 20 D | 53 mm | 3.248 | 682 GPa | 0.579 D | 32.0 mm |
| **B4** | XXIII | 85 m | 40 D | 53 mm | 3.248 | 682 GPa | 0.579 D | 32.0 mm |
| **A1_R70** | XX | 70 m | 2.5 D | 32 mm | 1.664 | 349 GPa | 0.527 D | 11.0 mm |
| **A1_R85** | XX | 85 m | 2.5 D | 32 mm | 1.664 | 349 GPa | 0.527 D | 11.0 mm |
| **A1** | XX | 100 m | 2.5 D | 32 mm | 1.664 | 349 GPa | 0.527 D | 11.0 mm |

*The first five keys do not carry a radius and the second five do. Renaming
would orphan the artifacts and figures already drawn from them, so the
inconsistency is recorded rather than tidied: `B2` is R = 70 at 10 D / 65 mm
while `B2_R85` is R = 85 at 10 D / 53 mm — different wall as well as
radius, because TABLE XXII specifies 65 mm at R = 70 and 53 mm at R = 85, so
the two radii are different components and not one component at two radii.*

*Figures: `docs/diagrams/simple_<case>.png` — the original GD-TP dashed over
the stand-in filled, so the claim is visual: they start and stop together and
reach the same depth, and what they do not share is the wall.*

### Results

*`tools/study_simple.py --from-artifacts`, 8 Oct 2026. Step 1 × OD, matching
`study_table_xxiii.py`'s own default — the GD-TP numbers were swept at that
advance, and a different one would move the envelope before any physics did.
Mesh at the ruled 2 × OD. The five parameters come out of the reduction
artifacts verbatim, so the figure, the artifact and the result are the same
component. **All ten sweep 100% of their travel.***

| Case | R | L | **E** | **Xb** | **Xe** | Xb/Xe | GD-TP | **Xe / GD-TP** | Xb moment | **ΔM** |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 70 m | 2.5 D | 917 | 0.0683% | 0.8191% | 0.083 | 0.8471% | **96.7%** | 1363 kN·m | **+0.8%** |
| B2 | 70 m | 10 D | 917 | 0.0795% | 1.4025% | 0.057 | 1.4161% | **99.0%** | 1603 kN·m | **−0.1%** |
| B3_R70 | 70 m | 20 D | 917 | 0.0998% | 1.9229% | 0.052 | 1.9763% | **97.3%** | 2035 kN·m | **−0.9%** |
| A3_R85 | 85 m | 2.5 D | 682 | 0.0883% | 0.5943% | 0.149 | 0.6127% | **97.0%** | 1307 kN·m | **+0.8%** |
| B2_R85 | 85 m | 10 D | 682 | 0.1001% | 0.9149% | 0.109 | 0.9267% | **98.7%** | 1496 kN·m | **+0.1%** |
| B3 | 85 m | 20 D | 682 | 0.1216% | 1.2491% | 0.097 | 1.2728% | **98.1%** | 1837 kN·m | **−0.6%** |
| B4 | 85 m | 40 D | 682 | 0.2089% | 1.7962% | 0.116 | 1.6413% | **109.4%** | 3219 kN·m | **−1.0%** |
| A1_R70 | 70 m | 2.5 D | 349 | 0.1721% | 0.6239% | 0.276 | 0.6358% | **98.1%** | 1306 kN·m | **+0.5%** |
| A1_R85 | 85 m | 2.5 D | 349 | 0.1655% | 0.4706% | 0.352 | 0.4804% | **98.0%** | 1252 kN·m | **+0.4%** |
| A1 | 100 m | 2.5 D | 349 | 0.1575% | 0.3682% | 0.428 | 0.3771% | **97.6%** | 1188 kN·m | **+0.4%** |

*`E` in GPa; `ΔM` is the Xb moment against §2's GD-TP **body** moment, which
is where TABLE XXI and XXIV report it. A1_R70 was swept before that column
existed and its +0.5% is computed from the printed 1306 against 1299.2.*

### Actual GD-TP simulation against the simplified model

*Both columns are runs of this build: **actual** is the real GD-TP layout
swept as §2 records it, **simplified** is the ILS-SIMPLE stand-in reduced
from that same layout. **Peak against peak** — the simplified model's overall
peak is its Xe in all ten, so no region is being chosen to flatter it.
Moment against moment on the **component body**, where TABLE XXI and XXIV
report it.*

| | | | | **peak strain** | | | **body moment** | | |
|---|---|---|---|---|---|---|---|---|---|
| Case | R | L | wall | actual | simplified | **Δ** | actual | simplified | **Δ** |
| B1 | 70 m | 2.5 D | 65 mm | 0.8471% | 0.8191% | **−3.3%** | 1352.0 | 1363 | **+0.8%** |
| B2 | 70 m | 10 D | 65 mm | 1.4161% | 1.4025% | **−1.0%** | 1604.0 | 1603 | **−0.1%** |
| B3_R70 | 70 m | 20 D | 65 mm | 1.9763% | 1.9229% | **−2.7%** | 2053.0 | 2035 | **−0.9%** |
| A3_R85 | 85 m | 2.5 D | 53 mm | 0.6127% | 0.5943% | **−3.0%** | 1297.0 | 1307 | **+0.8%** |
| B2_R85 | 85 m | 10 D | 53 mm | 0.9267% | 0.9149% | **−1.3%** | 1494.0 | 1496 | **+0.1%** |
| B3 | 85 m | 20 D | 53 mm | 1.2728% | 1.2491% | **−1.9%** | 1848.0 | 1837 | **−0.6%** |
| B4 | 85 m | 40 D | 53 mm | 1.6413% | 1.7962% | **+9.4%** | 3253.0 | 3219 | **−1.0%** |
| A1_R70 | 70 m | 2.5 D | 32 mm | 0.6358% | 0.6239% | **−1.9%** | 1299.2 | 1306 | **+0.5%** |
| A1_R85 | 85 m | 2.5 D | 32 mm | 0.4804% | 0.4706% | **−2.0%** | 1247.1 | 1252 | **+0.4%** |
| A1 | 100 m | 2.5 D | 32 mm | 0.3771% | 0.3682% | **−2.4%** | 1182.7 | 1188 | **+0.4%** |

*Moments in kN·m.*

**The two columns behave differently, and that is the most useful thing in
the table.**

| | moment | strain |
|---|---|---|
| band | −1.0 to +0.8% | −1.0 to −3.3% (nine of ten) |
| mean | **+0.05%** | **−2.15%** |
| signs | 6 high, 4 low | **9 of 9 low** |
| reading | **scatter about zero** | **a systematic offset** |

**The moment is unbiased.** Scatter about zero is the signature of a quantity
being reproduced, with the residual being mesh and discretisation rather than
a modelling difference.

**The strain is biased low.** A band as tight as 2.3 points with every one of
the nine on the same side is one cause, not ten. B4 is the only case on the
other side, at +9.4%.

So the simplification **reproduces the moment outright and the strain with a
roughly 2% shortfall that has a cause worth finding.** Nothing here
identifies that cause, and the obvious candidate — the stand-in keeping the
pipeline's extreme-fibre distance — **does not explain it**: the peak sits in
pipeline-section steel in both models, where the fibre distance is the same.

### The three sweeps, and what they isolate

| sweep | held fixed | result |
|---|---|---|
| **length** | R = 70, 65 mm | 2.5 D **96.7%** · 10 D **99.0%** · 20 D **97.3%** |
| **length** | R = 85, 53 mm | 2.5 D **97.0%** · 10 D **98.7%** · 20 D **98.1%** · 40 D **109.4%** |
| **radius** | 32 mm, 2.5 D | R70 **98.1%** · R85 **98.0%** · R100 **97.6%** |

**Radius does not move the agreement** — 97.6 to 98.1% across 70, 85 and
100 m. **Length does not move it up to 20 D**, on either wall. The single
departure is B4 at 40 D. Two independent length sweeps agreeing to 20 D and
one breaking at 40 D **isolates the departure to that case rather than to
the method**, which three scattered points could not have done.

### What the results say

**Moment is reproduced within 1.0% on all ten.** That is the headline, and it
is EI matching doing precisely what it was set up to do: the one equivalence
the reduction claims to hold exactly is the one that holds. It holds across
the whole range — 1188 to 3253 kN·m, three moduli, four lengths and three
radii — so it is not a coincidence of one configuration.

**Adjacent-pipe strain lands within 3.3% on nine of ten**, the whole of 96.7
to 99.0%. B4 is the single exception at +9.4%, and B4 is already the outlier
inside the GD-TP set itself: it carries the only moment overshoot in Paper 1
(+13.0%, §8 item 6) and spans nearly two roller bays. With both length
sweeps now closed to 20 D, the anomaly is pinned to that case rather than to
a trend with length.

**Xb is far below the GD-TP peak, and that is a change of location rather
than a shortfall.** A GD-TP's governing strain sits at the
**pipe-to-component junction** — §2's TABLE XX note says so in as many words
— which is outboard of the body and therefore in Xe's territory, not Xb's.
Quoting Xb against it compares two different pieces of steel; the runner did
exactly that when first written and read as a 90% shortfall, which is why the
column now prints `Xe/GDTP`. Xb being low is construction: a 917 GPa body
that cannot yield barely bends and sheds its curvature outboard, which is the
same mechanism the control measures and the reason **Xb/Xe falls as the
modulus ratio rises** — 0.28–0.43 at 349 GPa, 0.10–0.15 at 682, 0.05–0.08 at
917. Ten cases make that a trend rather than two points.

**So what the simplification reproduces is the quantity that governs.** The
strain that decides a design sits in the pipe beside the component, not in
the component, and that is the one the stand-in gets right to within 3.3%
while matching the moment to 1%.

### EA-ST F2 — a second family, and a different reduction

*8 Oct 2026. The EA-ST column is §5's own row for the full model on this
build; the paper column is Paper 2's published value.*

**An EA structure cannot be reduced the way a GD-TP is**, and
`simplify.equivalent` refuses it by name: its stiffness is in a **frame** tied
to the pipe at two connectors, and `section_at` returns the plain pipeline
everywhere along it. There is no section to read EI off. It is **measured**
instead, by `tools/stiffness_rig.py`: pure bending over the span between the
two pipeline-side connector nodes, equal and opposite token moments,
rigid-body restraint only, gravity off, no lay tension, linear elastic. The
span carries constant M, so `EI_eq = M·L/Δθ` **in closed form** — no search,
and none is done.

| Case | `P_c1` | kT | L | `EI_eq` | `EI/EI_p` | **E_eq** | lin | bnd | ctrl |
|---|---|---|---|---|---|---|---|---|---|
| F2 case 1 | 10 D | 2.22 | 4.064 m | 836.7 MN·m² | 8.415 | **1767 GPa** | −0.029% | −0.000% | +0.0000% |
| F2 case 2 | 20 D | 2.85 | 8.128 m | 1209.9 MN·m² | 12.168 | **2555 GPa** | −0.073% | −0.000% | +0.0000% |

*`lin` is EI at 2M against EI at M — connectors slipping would show there.
`bnd` is a clamped end against the self-equilibrating pair. `ctrl` is plain
pipe through the same rig against analytic `E·I`.*

**The quadrature is not the default, and the obvious correction is wrong.**
`solve`'s default polar scheme reads the plain-pipe control **0.2955% low**, a
fixed bias independent of length and mesh. Self-calibrating it away — taking
the ILS stiffness as a ratio to the rig's own plain-pipe figure —
**over-corrects**, giving 8.436 where the truth is 8.415, because the frame
members are not the pipe section and do not carry the same bias. A bias
cancels in a ratio only when it is *common* to both terms. The extraction
uses `polar=False, n_fibres=20`, which reads the control to +0.0002%.

**It needs no shroud**, measured rather than assumed: `contact_at` on an
ILS-EAST returns the plain pipe 0.2032 m, owner `pipe`, at every station. A
top structure changes nothing a roller touches. `define.simple` and
`report.regions` both gained a body-only path, and V/L1/L2 are now
all-three-or-none.

| Case | **E** | L | Xb | Xe = **peak** | EA-ST | **Δ** | vs paper |
|---|---|---|---|---|---|---|---|
| F2 case 1 | 1767 GPa | 10 D | 0.0394% | **0.9204%** | 0.887% | **+3.8%** | 98.3% |
| F2 case 2 | 2555 GPa | 20 D | 0.0344% | **1.5214%** | 1.534% | **−0.8%** | 107.9% |

Both sweep 100% of their travel. **The peak lands in the right place** —
`s_material +8.4097` in both, against a body end at `+8.0000`: about one OD
outboard, at the stiffness discontinuity, which is where EA-ST's `X_c` is
defined. Same location, same mechanism. **Xb is negligible** (0.034–0.039%):
at 8.4× and 12.2×, elastic, the body carries almost nothing and sheds it all
outboard.

### EA-SB F2 — the first genuinely combined reduction

*8 Oct 2026. EA-ST needed a measured stiffness and no shroud. EA-SB needs
**both**: its stiffness is in a frame tied at two connectors, **and** it lifts
the pipe. Measured, not assumed — `contact_at` on an ILS-EASB returns `y = P_v`
with owner `GD-SB` over the base, against the plain 0.2032 m outside.*

| Case | `P_c1` | `P_l1` | kB | span | `EI/EI_p` | **E_eq** | V | lift | shroud total |
|---|---|---|---|---|---|---|---|---|---|
| F2 Case 1 | 5 D | 10 D | 2.50 | 2.032 m | 4.183 | **878 GPa** | 2.000 D | 609.6 mm | 13.747 D |
| F2 Case 2 | 10 D | 10 D | 3.10 | 4.064 m | 7.870 | **1653 GPa** | 2.000 D | 609.6 mm | 13.747 D |
| F2 Case 3 | 10 D | 15 D | 3.10 | 4.064 m | 6.289 | **1321 GPa** | 2.000 D | 609.6 mm | 18.740 D |

Case 3 is **less** stiff than Case 2 (6.289 against 7.870) at the same
connector span and the same kB, because its base is longer and that is a
different frame. The rig picks that up without being told. Linearity ran
+0.011 to +0.032% and the boundary check −0.000% on all three.

**The shroud is reproduced as measured, not forced to the body length.** For a
GD-TP the two coincide by construction; here they are genuinely independent —
the stiffened span is 5–10 D while the lifted footprint is 13.7 or 18.7 D. So
`body_covers_shroud` is **False** in all three, the first time that flag has
fired on real geometry and exactly what it was built to report.

| Case | **E** | `L_body` | Xb | Xe = **peak** | EA-SB | **Δ** | vs paper |
|---|---|---|---|---|---|---|---|
| F2 Case 1 | 878 GPa | 5 D | 0.0719% | **1.3463%** | 1.222% | **+10.2%** | 60.1% |
| F2 Case 2 | 1653 GPa | 10 D | 0.0444% | **2.1855%** | 2.053% | **+6.5%** | 91.1% |
| F2 Case 3 | 1321 GPa | 10 D | 0.0547% | **1.5681%** | 1.447% | **+8.4%** | 62.0% |

All three sweep 100% of their travel.

### What fifteen cases say, across three families

| family | shroud? | n | mean Δ | band | one sign? |
|---|---|---|---|---|---|
| **GD-TP** | yes, `covers=True` | 9 | **−2.17%** | −3.3 to −1.0 | **yes** |
| **EA-ST** | **no** | 2 | +1.50% | −0.8 to +3.8 | no |
| **EA-SB** | yes, `covers=False` | 3 | **+8.37%** | +6.5 to +10.2 | **yes** |

*(GD-TP's B4 excluded as the 40 D outlier; stiffness ratios run 1.664 to
12.168 across the set.)*

**Accuracy does not degrade with stiffness ratio.** Over a factor of seven in
EI the peak error stays inside ±4% for GD-TP and EA-ST. That was the obvious
thing to fear of a one-parameter reduction, and it is not what is happening.

**But each family has its own signature, and they do not share one.** A tight
one-signed band within a family says there is one mechanism *in that family*;
it says nothing about which, and nothing that carries across.

**The shroud hypothesis is refuted.** The previous revision proposed that
GD-TP's −2% came from the shroud — a flat standing in for the original's
cylinder at matched depth — on the evidence that the two shroud-less EA-ST
cases straddled zero. **EA-SB has a shroud and biases +8.4%, the opposite way
from GD-TP's −2.2%.** One mechanism in the shroud cannot be negative in one
family and positive in another. Recorded as withdrawn in L113 rather than
quietly dropped; L114 carries what replaced it.

**Three candidates have been stated for this family and two more have now
been eliminated, leaving one.** *The shroud* — refuted by L114, since EA-SB
has one and biases the opposite way from GD-TP. *The offset depth* —
eliminated below: swept sevenfold, the bias does not move. *The stiffened
span*, that the reduction stiffens only between the connectors while a real
base bears along its whole length — eliminated below **as a sole cause**: the
bias survives on the matched line where there is no base beyond the
connectors at all, and it does not order by the overhang either. What is left
is *the load path*: the real roller bears on the **frame** and reaches the
pipe only at the two connectors, while the stand-in's shroud is clamped and
transfers roller load **continuously** over 8.7 to 23.7 D. **Being the last
candidate standing is a statement about the list, not about the mechanism**,
and it is not written down as a cause anywhere in this ledger.

**What is usable now** is the per-family correction, and the two go opposite
ways: a simplified **GD-TP** peak runs about **2% low**, a simplified
**EA-SB** peak about **8% high**, and **EA-ST** needs none.

### The P_v sweep — the lift is not the mechanism

**Prediction on both sides but one.** Paper 2 publishes `P_v = 2 D` only, so
every other row is a prediction of the full model as much as of the simplified
one. The comparison is internal and that is the point: it asks whether the
**size of the reduction's error** depends on how deep the structure is.

Case 2's layout is held exactly — `P_l1 = 10 D`, `P_l2 = 2.5 D`,
`P_c1 = 10 D`, `kB = 3.1`, F2 — and only `P_v` moves, 1 D to 4 D. `P_v` is
measured from the pipe **centreline**, so the lift is `P_v − OD/2`: **0.5 D to
3.5 D, a factor of seven.** `BaseStructure`'s shipped default is the 4 D row;
the published case is the 2 D row. Four runs per row — the stiffness rig and
the contact profile on the real ILS, then a full passage on each of the real
and the simplified model. The real side goes through
`study_easb_cases.run_case` unchanged, so the reference column is the code
path §5's table came from. All twelve passages complete 100% of their travel.

| `P_v`/D | lift/D | EI/EI<sub>p</sub> | `E_eq` | real X_c | real X_i | real X_e | sim Xb | sim Xe | **ratio** |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.5 | 7.177 | 1507 G | 1.305% | 0.1131% | 0.584% | 0.0465% | 1.3809% | **105.8%** |
| 1.5 | 1.0 | 7.675 | 1612 G | 1.652% | 0.1145% | 0.738% | 0.0452% | 1.7567% | **106.3%** |
| **2.0** | **1.5** | **7.870** | **1653 G** | **2.053%** | 0.1167% | 0.828% | 0.0444% | **2.1854%** | **106.4%** |
| 2.5 | 2.0 | 7.913 | 1662 G | 2.462% | 0.1192% | 0.917% | 0.0453% | 2.6098% | **106.0%** |
| 3.0 | 2.5 | 7.881 | 1655 G | 2.800% | 0.1203% | 1.001% | 0.0457% | 2.9675% | **106.0%** |
| 4.0 | 3.5 | 7.725 | 1622 G | 3.390% | 0.1244% | 1.164% | 0.0468% | 3.5864% | **105.8%** |

*(Bold row = the published case, reproduced as a control. Rig checks clean on
every row: linearity under +0.05%, boundary exact, plain-pipe control
+0.0000%. `body_covers_shroud` false throughout.)*

**The bias is flat: +5.8% to +6.4%, a band of 0.6 points.** Over the same
sweep the quantity being predicted moves by a factor of **2.60** — real X_c
1.305% → 3.390%, simplified peak 1.3809% → 3.5864%, the two multiplying by
2.598 and 2.597. The reduction tracks a 160% change in the answer and holds
its error constant to within half a point.

**What that eliminates** is any mechanism whose magnitude scales with the
offset depth, the lift, the taper severity, or the lifted footprint. All four
move substantially here — lift ×7, taper footprint `L2` 1.249 → 2.187 D
(+75%), total footprint 12.494 → 14.370 D — and the bias does not. The
contact geometry over the lifted span in particular cannot be the driver: a
flat standing in for a cylinder is a fixed geometric difference, but its
*consequence* would have to grow with how much pipe is sitting on it.

**What it does not touch** is either surviving candidate. Both are about
*where* load enters the pipe, not how deep the structure is, and neither
predicts any `P_v` dependence — so a flat bias is **consistent with** them and
is not evidence **for** them. Separating those two needs `P_c1` swept against
`P_l1`, which has not been run.

**Two side findings, both from instruments that were not asked the question.**
The rig reads the frame stiffness as **not monotonic** in `P_v`: it peaks at
2.5 D (7.913) and falls off both ways, because `P_l2` is fixed at 2.5 D while
the depth the taper must climb grows, so past about 2.5 D the frame pays more
in taper angle than it gains in depth. The range is only +10% low-to-peak,
which is what makes the table above readable as a lift sweep at near-constant
stiffness. And **X_i moves +10% while X_c moves +160%** — the pipe between the
connectors is nearly indifferent to the structure's depth, which is what
"shielded by the frame" should mean and is the first time it has been measured
across a depth range.

**The control's last digit.** The 2 D row prints a simplified 2.1854% against
2.1855% on record. That is the **inputs**, not the code: the recorded row was
run from the measurement table's printed values, this sweep from the
measurement's own floats. Both ways on this build — rounded 2.185482%,
measured 2.185435%, a difference of 4.7 × 10⁻⁵ points, `E` low by 0.386 GPa.
`sweep.repose` landed one commit earlier and a re-pose refactor can move a
number quietly, so it was ruled out rather than assumed.

Full record: `ils_simple_studies/2026-10_reduction_checks/RESULTS_EASB_PV_SWEEP_2026-10-09.txt`.

### The P_c1 × P_l1 grid — the stiffened span goes, the load path survives

**The discriminator.** Both surviving candidates are about where roller load
enters the pipe, so both show up as a dependence on how far the base reaches
beyond the connectors. They differ at one place: **when `P_c1 = P_l1` there is
no base beyond the connectors**, so the stiffened-span candidate predicts the
bias **goes away** on that line, while the load-path candidate — the
stand-in's clamped shroud transferring continuously against two discrete
connectors — predicts it **survives**.

Three lines crossing at the published Case 2, with `P_l2 = 2.5 D`,
`P_v = 2 D`, `kB = 3.1` and F2 held throughout. `kB` is a *ratio*, so the
measured EI is not constant along any line and each row takes its own
measured value. All eighteen passages sweep 100% of their travel; rig
linearity +0.009% to +0.089%, boundary −0.000% throughout.

| line | `P_c1` | `P_l1` | c/l | EI/EI<sub>p</sub> | real X_c | real X_i | real X_e | real peak | sim peak | **v peak** |
|---|---|---|---|---|---|---|---|---|---|---|
| ratio | 5.0 | 10.0 | 0.50 | 5.015 | 1.228% | 0.1270% | 1.211% | 1.228% X_c | 1.3571% | **110.5%** |
| ratio | 7.5 | 10.0 | 0.75 | 6.127 | 1.676% | 0.1174% | 1.080% | 1.676% X_c | 1.7609% | **105.1%** |
| **cross** | **10.0** | **10.0** | **1.00** | **7.870** | **2.053%** | 0.1167% | 0.828% | 2.053% X_c | **2.1854%** | **106.4%** |
| base | 10.0 | 12.5 | 0.80 | 6.880 | 1.801% | 0.1194% | 1.131% | 1.801% X_c | 1.8844% | **104.6%** |
| base | 10.0 | 15.0 | 0.67 | 6.289 | 1.447% | 0.1214% | 1.321% | 1.447% X_c | 1.5680% | **108.4%** |
| base | 10.0 | 20.0 | 0.50 | 5.616 | 1.173% | 0.1212% | **1.203%** | **1.203% X_e** | 1.2076% | **100.4%** |
| match | 5.0 | 5.0 | 1.00 | 5.855 | 1.736% | 0.1276% | 0.736% | 1.736% X_c | 1.7994% | **103.7%** |
| match | 16.0 | 16.0 | 1.00 | 9.586 | 2.317% | 0.1361% | 0.908% | 2.317% X_c | 2.4658% | **106.4%** |
| match | 20.0 | 20.0 | 1.00 | 9.269 | 2.792% | 0.1563% | 0.894% | 2.792% X_c | 2.8613% | **102.5%** |

| set | mean | band | spread |
|---|---|---|---|
| all nine, against the real peak | **+5.3%** | +0.4 to +10.5 | 10.1 points |
| all nine, against X_c | +5.6% | +2.5 to +10.5 | 8.0 points |
| the matched line, c/l = 1.00 | **+4.8%** | +2.5 to +6.4 | 4.0 points |

**The bias survives on the matched line.** Four lengths at c/l = 1.00 — 5, 10,
16, 20 D — give **+3.7, +6.4, +6.4 and +2.5%**, and not one point is near
zero. Where P_c1 = P_l1 there is no base outboard of the connectors for the
reduction to have mis-stiffened, and the reduction is still high by about 5%.
**The stiffened span is eliminated as the sole cause** — not as a contributor
to the scatter, but it cannot produce the offset, because the offset is there
when the thing it blames is absent by construction.

**And the bias does not track c/l either.** Ratio line, c/l 1.00 → 0.75 →
0.50: +6.4, +5.1, +10.5. Base line, 1.00 → 0.80 → 0.67 → 0.50: +6.4, +4.6,
+8.4, +0.4. Neither monotone, and the two disagree about which end is worse.
The overhang is not an ordering variable for this error — a second,
independent strike against the same explanation.

**The real peak migrates, once.** At (10 D, 20 D) the full model's peak
**leaves the connector**: X_e 1.203% against X_c 1.173%, a 2.5% margin. It is
the first point in the EA-SB set where X_c is not the peak, and it moves the
quoted figure from +2.9% against X_c to **+0.4%** against the real peak. The
methodology point is the one that matters: *peak against peak* has to mean the
maximum over regions on the real side, and until this grid the two were the
same number everywhere, so nothing distinguished them. Both columns are
carried above rather than one being chosen silently.

**Secondary: the measured stiffness is not ordered by `kB`.** It is held at
3.1 everywhere and the rig reads EI/EI<sub>p</sub> from 5.015 to 9.586 —
nearly a factor of two. Rising with `P_c1` at fixed `P_l1`, falling with
`P_l1` at fixed `P_c1`, and non-monotone on the matched line (it turns over
between 16 and 20 D). Same character as `P_v`'s non-monotonicity and the same
cause: `kB` specifies a ratio per member, and the frame's geometry decides
what that is worth in bending across the span. **X_i rises with the matched
length** (0.1276 → 0.1167 → 0.1361 → 0.1563%): the shielded interior is nearly
indifferent to depth but not to length.

**The 15 D hole.** `P_c1 = P_l1 = 15 D` is refused by the mesher —
`AssemblyError`, frame nodes of degree > 2 — on an exact coincidence in the
mirrored `BaseStructure`: the outer connector slot sits at
`P_c1/2 + P_c2 = (2/3)·P_c1` (because `P_c2 = P_c1/6`) and the frame's top
corner at `P_l1/2 + P_l2`. Those are the same point when
`(2/3)·P_c1 = P_l1/2 + P_l2`, which on the matched line at `P_l2 = 2.5 D` is
`P = 6·P_l2 = 15 D` exactly. Two frame nodes land on one position, the closed
outline acquires a node where three members meet, and `assemble._chains`
cannot order it. **The refusal is correct** and it is a coincidence of this
grid, not of the matched line: (10 D, 15 D) is Case 3's own layout and runs
fine, its outer slot being at 6.667 D against a corner at 10 D. The band has
width, since nodes merge within `parts.MERGE_TOL` = 0.01 m: refused at 14.9,
15.0 and 15.1 D, clean at 14.8 and 15.2 D, so **P ∈ (14.852, 15.148) D**,
width 0.295 D. 16 D was used instead; nothing was nudged.

Full record: `ils_simple_studies/2026-10_reduction_checks/RESULTS_EASB_PCPL_SWEEP_2026-10-09.txt`.

### Limits of this section

1. **The mesh check was run on B1, and it found the opposite of what this
   entry first claimed.** The worry was that A1 and B1 carry only two
   elements in Xb at the ruled mesh, so their body strain would be
   reporting a mesh rather than a strain field (§8 item 8's complaint in a
   new place). **Xb turns out to be the mesh-insensitive one**, and Xe the
   sensitive one:

   | mesh | Xb | Xb elements | Xe | GD-TP peak | **Xe / GD-TP** |
   |---|---|---|---|---|---|
   | ruled 2 × OD | 0.0683% | 2 | 0.8191% | 0.8470% | **96.7%** |
   | 1 × OD | 0.0683% | 2 | 0.9501% | — | — |
   | 0.5 × OD | 0.0695% | 6 | 1.0399% | 1.0852% | **95.8%** |

   Xb moves **+1.8%** across a four-fold refinement and its moment moves the
   same +1.8% (1363 → 1388 kN·m), so two elements were enough: a body that
   is nearly rigid and cannot yield has little for a finer mesh to resolve.
   Xe moves **+27%** — it is nowhere near converged, which is what *How to
   read this* already says of every component case at 2 × OD.

   **The agreement survives anyway, because both sides move together.** The
   GD-TP this is compared against was refined too, and rises +28.1% against
   Xe's +27.0%, so `Xe / GD-TP` holds at **96.7% → 95.8%** — one point
   across a 4 × refinement. That is the useful statement: the ledger's
   convention of comparing two un-converged numbers at the same density is
   sound here, and the simplification's agreement is a property of the
   method rather than of the mesh it was measured on. *Both GD-TP figures
   are fresh runs; the 2 × OD one came back 0.8470% against §2's recorded
   0.8471% from a different tool, which is the cross-check that they are the
   same case.*
2. **Only GD-TP is reducible today.** Four other layout classes are refused
   by name, and the rules that would admit them do not exist yet.
3. **The axial stiffness is wrong by +6.2 to +26.6%** and nothing here
   measures what that costs. It does not show up in these results because
   the overbend is bending-governed, which is an argument rather than a
   measurement.
4. **No case here has a published counterpart**, so none of it bears on the
   scorecard in §7 and none of it closes anything in §8.
5. **Each family carries its own bias and they do not share a cause.**
   GD-TP runs ~2% low, EA-SB ~8% high, EA-ST neither. The shroud explanation
   is refuted (L113/L114) and nothing has replaced it. Until one of the two
   remaining candidates is tested, apply the **per-family** correction above
   and do not generalise it to a family that has not been run.
6. **TABLE XXVI's three two-component cases are not reducible** and are the
   only published GD-TP rows absent from the ten. A layout with two
   section-owning bodies is refused by name, so the ten are every single-body
   GD-TP case in Paper 1 that this method can express — not a selection from
   a larger reducible set.

---

## 7. Scorecard

*Every row below was produced by the current program on 7 Oct 2026. Before
that date the ledger mixed results from four different builds, which is the
condition L101 was written about.*

| Published table | Cases | Status |
|---|---|---|
| **X** plain pipe by stinger config | 3 | **re-run 7 Oct** — +18.9 / +7.1 / −7.3%; moved ~1.8% on config A |
| **XI** diameter and tension | 6 | **re-run 7 Oct, unchanged** — strain +7.2 to +25.7%; *gap over `D/2R` roughly 2× the paper's* |
| **XX / XXI** thick pipe wall thickness | 9 | **re-run 7 Oct, unchanged** — strain +1.6 to +16.8%, **BM −2.1 to +6.0%** (component body) |
| **XXIII / XXIV** thick pipe length | 6 | **re-run 7 Oct, unchanged** — moment −7.7 … +13.0%; saturation still not reproduced, strain −31.6% at 20 D |
| **XXVI** two components, spacing | 3 | **run 7 Oct** — strain +11.3 to +20.0%, **BM within 1%**; the fall with spacing agrees in sign, 3.7× in magnitude |
| **XXXI / XXXIV** shroud offset depth | 12 | **re-run 7 Oct** — config C from −39.9 … −73.4% to −5.4 … −22.1%, the largest change in the ledger; A's X3/X4 now monotonic in V; X2 still under-amplified |
| **XXXII / XXXIII** shroud L1 and L2 | 7 | **run, all seven complete** — −22.1% to +66.1%; the dual-roller drop is reproduced in direction (−10.7% against the paper's −52%) for the first time |
| **XXXIX** shroud + thick pipe length | 2 | **re-run 7 Oct** — strain −13.7% and −4.3%; BM −6.5% and −12.2% |
| **XLI** shroud + thick pipe location | 3 | **run 7 Oct** — strain −8.4 to −9.8%, **BM −4.0 to +1.3%**; the paper's worst-case position is reproduced |
| **Paper 2** EA F1 / F2 | 6 | **re-run twice 7 Oct**, the second time at the paper's 100 MT (L107) — ordering reproduced in **five of six**, all at 100% of travel; EA-SB F1 Case 1 inverts X_c and X_e. EA-ST X_c now −5.3% and +8.8%; **EA-SB −14.4 to −61.3%**, scatter unexplained |
| **Paper 2** EA PS (prediction) | 6 | **re-run 7 Oct at 100 MT** — no published counterpart. X_c falls 26–77% against our own F2 at the same tension; X_i rises 4.6–6.2× and in EA-ST overtakes X_c |
| **Paper 2** EA F1D / F2D | — | refused under G9, needs the `D` active set |

**50 of 50 published cases have a rebuild number, and every one of them was
produced by the current program at the tension its own paper states.** Paper 1
and Paper 2 are both complete, and both papers are now cited in full under
*How to read this* — for most of this ledger's life Paper 2 was not, which is
what L107 cost. Six PS cases are run as prediction, having no published
counterpart; F1D and F2D remain refused under G9.

*§6's GD-Simple cases are NOT in this table and must not be added to it.
They have no published counterpart, so they cannot be scored against one;
the comparisons there are against §2's own rows. The count below is of
PUBLISHED cases and is unchanged by them.*

*Tensions are per-table and were audited against both PDFs on 7 Oct, not
assumed: Paper 1's TABLE X is 120 MT and its S1 shroud series is 120 MT,
while its component, spacing and S2 series are 100 MT; all of Paper 2 is
100 MT. The Paper 1 runners each carried the right one. The two Paper 2
runners did not — L107.*

*Also checked, because L107 invites the question: the shroud runners' `--V`,
`--L1` and `--L2` flags **stopped reaching the model** for two and a half
hours on 7 Oct — `L108`, a case-sensitivity slip — and `emit` answers a
dropped dimension with the archetype's default, silently. **No number here
is affected.** TABLE XXXI and XXXII, the two that ask for non-default
dimensions, were both run before the slip; the only campaign inside the
window was TABLE XXXIX and XLI, whose shroud is held at exactly the
ILS-SH default (V 1 D, L1 10 D, L2 2.5 D), and the two code paths the
slip chooses between were built side by side and agree on every field.
That is a coincidence, not a safeguard, which is why it has three tests
now.*

## 8. What is not settled

*Rewritten 7 Oct, after the re-run campaign, and again the same day after
Paper 2 was supplied. **Six** entries from the previous lists are closed and
are recorded at the foot of this section rather than deleted, because what
closed them is the useful part — and in one case because it closed the
opposite way to how it was written.*

### Still open, in the order worth attacking

1. **EA-SB reads 14.4–61.3% low on X_c**, and the scatter is the problem
   rather than the magnitude: F2 Case 2 agrees to −14.4% while F2 Case 1 and
   F2 Case 3 of the same family and the same study are out by −45.4% and
   −42.8%. A systematic modelling difference would not pick three cases out
   of four. **Three candidates are now eliminated** — truncation (L105,
   L106), lay tension (L107, which moved every case by 2–5 points and left
   the spread intact) and transcription (the case tables were audited against
   Paper 2 directly; see §5). **Connector placement is what is left**, and it
   is the quantity X_c is by construction most sensitive to: X_c is defined
   as the band within 2 × OD either side of a connector, so where the
   connector sits decides which elements are even in the region. **Start the
   placement sweep at F1 Case 1**, not at F2: it is the only
   single-connector case, the only one that inverts X_c and X_e (1.053%
   against 0.889%, where the paper has 1.41% below 2.30%), and the worst
   disagreement in the ledger at −61.3%. Whatever suppresses EA-SB's X_c is
   strongest where the structure has exactly one attachment point, which is
   a sharper handle than "connector placement" on its own. Then move P_c1 by
   ±1 element on F2 Case 1 and see whether −45% can be walked to −14%.

2. **We report extreme-fibre strain per element; the papers report "nominal
   strains at element integration points."** Paper 2 states the convention in
   so many words — *"Nominal Strains at element integration points are
   reported here"* — so what the reference quantity *is* is now settled; what
   is not is our strain against the kernel's integration points. The reading
   has *changed direction* and that is worth stating:
   `slay_sliding_v0_5` shows the reference's own comparison basis is
   `_strain_profile_b31`, an Abaqus-B31 convention that collapses each
   element to one value and then averages across neighbours — a convention
   its own docstring says **under-reports a peak at a point support and
   converges to it from below**. We report `max(|eps_top|, |eps_bot|)`, an
   upper-bracket quantity. So our strains sit on the more generous
   convention and are *still* low against the paper in most of the ledger,
   which means the convention cannot be the explanation for the shortfall —
   closing it would widen the gap, not shrink it. The earlier claim that
   this was "the single most promising open item" is **withdrawn**.

3. **Strain falls away with component length while the moment does not** —
   TABLE XXIII/XXIV, −5.6% at 10 D to −31.6% at 20 D with moments inside
   7.7%. Survived the whole re-run campaign untouched (the values moved in
   the fourth decimal), so it is not a sweep artefact. One-sided LOW, so it
   is not an envelope offset either. The clearest remaining pointer at a real
   modelling difference.

4. **The dual-roller saturation is reproduced in direction but not in
   degree.** TABLE XXXII now gives −10.7% from 10 D to 50 D against the
   paper's −52%; TABLE XXIII/XXIV gives strain +29.0% and moment +76.3% from
   20 D to 40 D against +2.8% and +45.8%. The sign is right in both, which
   it was not before L105 and L106; the plateau is still much softer than
   published.

5. **TABLE XXVI finds a spacing dependence the paper calls negligible** —
   9.6% spread against 2.6%, a factor of 3.7. Its configuration is inferred
   from a shared 1384 kN·m with TABLE XXIII's B1, so the inference is a
   candidate cause. The moments agree within 1%, which argues the geometry
   is right and the strain reporting is not.

6. **The 40 D moment overshoots** at +13.0% where every other length reads
   low. That body spans nearly two full roller bays; whether the overshoot is
   our contact engaging too readily or the reference's letting go is
   unsettled.

7. **Whether our envelope and the paper's "Phase 2" are the same mechanical
   state** sits under every shroud and combined row. Phase 2 carries residual
   plastic curvature from Phase 1 over the mid-stinger rollers; our envelope
   is a maximum over the travel we solve. Now that every passage sweeps its
   full travel this is testable in a way it was not before.

8. **X2 holds one or two elements at 2 × OD** in most shroud cases, including
   the closest agreements in §3. A ratio computed over two elements is
   reporting a mesh as much as a strain field.

9. **Region boundaries disagree with the paper's by centimetres**, and in
   four rows across TABLE XXXIX, XLI and XXXII that is enough to empty a
   region or move a peak across a boundary. Handled by reporting the overall
   peak and the region label together, which is a presentation fix and not a
   resolution.

10. **F1D and F2D are refused**, not approximated. A `D` is a deadband
   needing an active set as well as a co-rotating frame. Six published
   Paper 2 cases are therefore compared and two families are not.

### Closed by the 7 Oct campaign

| was | closed by |
|---|---|
| "`ILS-EASB` truncates at 20% of its passage — the only capability regression from the contact-surface change, undiagnosed" | **L105 and L106.** It was not a contact-surface regression at all: the lay tension was frozen to one piece of steel, and nothing cut back the travel between positions. All six EA cases now sweep 100% |
| "the lift-off hypothesis in §3 is unverified and would explain three disagreements at once" | **Superseded.** The three disagreements it was invented to explain were truncated passages. TABLE XXXI config C went from −39.9…−73.4% to −5.4…−22.1% with no change to contact |
| "the double-roller saturation is reproduced in character but not in degree — the inversion is gone" | **Partly, and restated as 4.** The inversion in TABLE XXXII was real and was L105/L106; the residual softness is not |
| "extreme-fibre strain is the single most promising open item" | **Withdrawn, as 2.** The reference's own convention under-reports where ours over-reports, so it cannot explain a one-sided low |
| "**Paper 2 has no citation in this repo** — its case tables were transcribed from supplied figures, so every number in §5 is checked against a transcription rather than a source. This is cheap to close and nothing else should be concluded about EA-SB until it is" | **Closed, and it closed the wrong way round.** The paper was supplied and the tables audited against it: every EA-ST and EA-SB dimension and published value matches. So transcription is *eliminated* as the cause of the EA-SB scatter rather than confirmed as it. What the paper did carry was a parameter block nobody here had seen — `Pipeline Tension 100 mT`, against the 120 both runners defaulted to. **The item was right that the missing citation mattered and wrong about what it was hiding** |
| *(not on the previous list, because nothing here could see it)* "every Paper 2 number was run at 120 MT" | **L107, found by reading the paper.** Twelve figures — six published cases and six PS predictions — re-run at 100 MT. EA-ST tightened to (−5.3, +8.8); EA-SB moved 2–5 points further low with the scatter intact. Both runners now default to 100.0 with the three parameter-block locations beside them |

### A note on how much of this list was the program

Of the nine entries in the version before this one, four were artefacts of
four sweep defects — L101's silent truncation, L105's frozen lay tension,
L106's missing travel cutback, and the strain guard that followed. None of
the four was visible as a wrong number; three of them produced *no* number
and the fourth produced a 96.7% strain that reported as COMPLETE. The lesson
the register already carries (L101) is the one to keep: **a result that does
not exist is more dangerous than a result that is wrong**, because nothing
about it looks wrong.

**L107 is the first entry on this list that no amount of looking at the
program would have found.** The other six closures came from measuring the
code against itself — a mesh sweep, a bisection, a monkeypatch, a
re-posed equilibrium. This one came from reading a sentence in a PDF. The
input was a plain number in a runner, the code around it was correct, every
test passed, and the result it produced was plausible enough to have been
published in this ledger three times. **Nothing inside a repository can
check a figure that only exists outside it**, which is why both papers are
now cited in full at the top of this file and why L107's rule is about
sourcing a parameter rather than about validating one.

---

## Version history

| Version | Date | What |
|---|---|---|
| **3.10** | 9 Oct 2026 | **`P_c1` × `P_l1` swept on EA-SB F2 Case 2 — the stiffened span is eliminated as a sole cause.** Three lines, nine points. **The bias survives on the matched line** (c/l = 1.00 at 5, 10, 16, 20 D: +3.7, +6.4, +6.4, +2.5%) where there is no base beyond the connectors at all, and it **does not order by c/l** on either line. Of the three candidates stated for this family, only **the load path** is left standing — recorded as the last candidate, not as a cause. Also: the real peak **migrates out of X_c into X_e** at (10 D, 20 D), the first time in the EA-SB set, which pins down what *peak against peak* must mean; the measured EI spans a factor of two at fixed `kB`; and `P_c1 = P_l1 = 15 D` is correctly refused by the mesher on an exact frame-node coincidence |
| **3.9** | 9 Oct 2026 | **`P_v` swept on EA-SB F2 Case 2 — the lift is eliminated as the mechanism.** Offset depth 1 D to 4 D, a **sevenfold** change in lift, with the rest of Case 2 held exactly. The quantity predicted moves by a factor of **2.60**; the bias stays **+5.8 to +6.4%**, a band of **0.6 points**. That rules out anything scaling with depth, lift, taper severity or lifted footprint, and leaves the two load-path candidates untouched — neither predicts a `P_v` dependence, so a flat bias is consistent with them and is not evidence for them. Side findings: frame stiffness is **not monotonic** in `P_v` (peaks at 2.5 D), and X_i moves +10% while X_c moves +160% |
| **3.8** | 8 Oct 2026 | **EA-SB F2 reduced and run — the first genuinely combined case** (measured stiffness AND a measured lift, with `body_covers_shroud` False for the first time on real geometry). Peak **+10.2 / +6.5 / +8.4%**. **The shroud hypothesis from v3.7 is refuted**: EA-SB has a shroud and biases the opposite way from GD-TP. Fifteen cases, three families, three signatures; the usable output is a per-family correction, not a single one |
| **3.7** | 8 Oct 2026 | **EA-ST F2 reduced and run — a second family, and a different reduction.** Stiffness MEASURED with a pure-bending rig (`EI_eq = M·L/Δθ`, closed form) because an EA structure has no section to read it off: 8.415× and 12.168× `EI_pipe`. Peak **+3.8%** and **−0.8%**, peak location reproduced. Body-only GD-Simple added (a top structure lifts nothing). Across twelve cases, **accuracy does not degrade with stiffness ratio** over a factor of seven, and the −2% bias is shown to be a **GD-TP family property, not the method's** |
| **3.6** | 8 Oct 2026 | **Head-to-head table added: actual GD-TP against the simplified model, peak for peak and moment for moment.** It separates the two: **moment unbiased** (mean +0.05%, six high four low) against **strain biased low** (mean −2.15%, nine of nine on the same side). The bias is a systematic offset with a single unfound cause, not scatter, and the fibre-distance candidate is eliminated |
| **3.5** | 8 Oct 2026 | **Five more GD-TP cases through ILS-SIMPLE, ten in all.** Chosen to close two length sweeps and a radius sweep rather than add scattered points. **Moment within 1.0% on all ten**; adjacent-pipe strain within 3.3% on **nine of ten**. Radius does not move the agreement and neither does length to 20 D, which pins B4's +9.4% to that case rather than to a trend |
| **3.4** | 8 Oct 2026 | **The B1 mesh check, run.** Xb is mesh-INSENSITIVE (+1.8% over a 4 × refinement on two elements); Xe is not (+27%) — the reverse of what §6 first supposed. The agreement holds regardless, 96.7% → 95.8%, because the GD-TP compared against moves +28.1% with it |
| **3.3** | 8 Oct 2026 | **§6 added: simplified models (GD-Simple).** A layout reduced to an equivalent elastic body on a shroud — EI, length and depth matched exactly, EA not and reported. Five GD-TP cases reduced, drawn and swept; **moment within 1% on all five**, adjacent-pipe strain within 3.3% on four. Methodology, the control, and the four refused layout classes written up. Nothing published is scored by it, so §7's count is unchanged. Sections renumbered: Scorecard 6→7, What is not settled 7→8 |
| **3.2** | 7 Oct 2026 | **Paper 2 supplied and audited.** Both papers now cited in full. Case-table transcription verified correct throughout §5, which *eliminates* it as the cause of the EA-SB scatter. **L107: every Paper 2 case had been running at 120 MT against the paper's stated 100** — all twelve figures re-run, runners corrected. EA-ST tightened to (−5.3, +8.8); EA-SB scatter survives all three eliminations. §8 down to ten open items |
| **3.1** | 7 Oct 2026 | **Every case re-run on the current program** after L101, L105, L106 and the strain guard. All 50 published cases now carry a number from this build, Paper 1 and Paper 2 complete. TABLE XXVI, XXXIX and XLI run for the first time; six PS cases added as prediction. §8 rewritten: four entries closed |
| **3.0** | 6 Oct 2026 | Restructured on the papers' own table numbering. Rebuild against the papers only. **Bending moment added for every case.** Shroud + thick pipe run for the first time |
| 2.0 | 6 Oct 2026 | Re-measured on the physical contact surface after L095–L098 |
| 1.0 | 6 Oct 2026 | First consolidated ledger, all results on the superseded contact surface |
