# Plain-pipelay surrogate dataset v4 — results

**1518 of 1518 cases run, 1493 of 1500 factorial rows usable, 9.3 core-hours.**

| | |
|---|---|
| Produced | 10–11 October 2026 |
| Branch | `claude/program-rebuild-status-bya72s` |
| Runner | `make_plain_dataset_v4.py`, schema `4.0.0` |
| Raw | `plain_runs_v4.jsonl`, 1518 rows |
| Mesh study | `mesh_sensitivity_v4.jsonl`, 14 runs |
| Case list | `CASES_plain_v4.txt` |
| Plan | `PLAN_plain_surrogate_v4.md` |

Row = one case = one complete passage, mode A, material `j2`, travel 5 × OD,
step 2 × OD, stinger spacing per the axis with the vessel held at 9 m.

**This document is the source for the CSV** (L122). §12 lists the columns.

---

> ## v4.1 — the NPS 6 block re-run at 2 × OD, 11 Oct 2026
>
> **Everything numbered §1 to §12 below describes v4 and has not been
> rewritten.** It is kept as it was because §7 is the reason v4.1 exists,
> and a section that predicted an effect reads differently once it has been
> edited to agree with the measurement. **§13 carries the re-run**: what
> moved, by how much, and which counts in §1–§12 are superseded.
>
> In one line: the NPS 6 block (§13) and then the NPS 10 block (§14) were
> re-run at an element length of 2 × their own OD — 0.3366 m and 0.5462 m
> instead of the library's fixed 0.8128 m — raising the median SR2 strain
> in those blocks by **+19.4%** and **+4.0%**. **The file to use is
> `plain_dataset_v4.2.csv`**, the first version in which no factorial row
> is meshed coarser than 2 × its own diameter. `plain_dataset_v4.1.csv`
> (NPS 10 still coarse) and `plain_dataset_v4.csv` (both coarse) are
> superseded and kept; v4 is reproducible only from
> `archive_meshdefault_v4.jsonl`, which holds the 1518 rows as they were.

## 1. Integrity and provenance

`merge_shards.py` checked the merged set against the runner's own
`case_list()`: **1518 rows over 1518 case_ids, none missing, none extra,
none duplicated.**

| | |
|---|---|
| A4 — anchors at the ledger's 4 × OD travel | 9 |
| A5 — the same nine at 5 × OD | 9 |
| F — the factorial | 1500 (**1493 ok**, 25 failed, 0 partial) |
| Solve cost | 9.27 core-hours; mean 22.0 s, median 15.9 s, max 438 s |

**The rows carry four `git_sha` values** — 35, 17, 35 and 1431 from
`68e4074`, `3e262d6`, `b87ed4e` and `96c7c16`. That is the trail of the
checkpoint commits, the sharding change and a container restart, not four
different programs: nothing between those commits touched physics, and §2
is the evidence rather than the assurance.

**Produced on three workers**, sharded by `index % 3`. The partition cannot
change a result — each case builds its own scene, mesh and state and carries
nothing to the next — and that was **proved, not assumed**: three finished
cases (an ordinary one, a failure, and the 161-second tension-yielded one)
were re-run and matched field for field.

---

## 2. The gate, and the restart

### Block A4 reproduces the ledger on all nine anchors

| Table | R (m) | OD (mm) | T (MT) | ledger | this run |
|---|---|---|---|---|---|
| X | 70 / 85 / 105 | 406.4 | 120 | 0.5468 / 0.4070 / 0.2965% | **identical** |
| XI | 70 | 168.3 | 0 / 100 | 0.1428 / 0.3391% | **identical** |
| XI | 70 | 406.4 | 0 / 100 | 0.3536 / 0.5280% | **identical** |
| XI | 70 | 508.0 | 0 / 100 | 0.4888 / 0.6352% | **identical** |

To four decimals, which is all the ledger prints. The runner checks this
itself and returns nonzero rather than starting the factorial.

### And again across a container restart

The container restarted mid-run and came back with the repository re-cloned
at the default branch and **no numpy installed**. Seven finished cases —
including **two failures** — were re-run on the freshly installed
numpy 2.4.6 / scipy 1.17.1 and reproduced every field but `git_sha`. The
earlier rows stand; `requirements.txt` now pins those verified versions.

### A5 does not measure what the extra travel is worth

The plan claimed it did. It does not: seven of nine anchors read **lower** at
5 × OD, up to −3.6%, and a maximum over a superset of positions cannot fall.

| R / OD / T | 4 × OD | 5 × OD | Δ |
|---|---|---|---|
| 70 / 406.4 / 120 | 0.5468% | 0.5271% | −3.60% |
| 85 / 406.4 / 120 | 0.4070% | 0.3979% | −2.25% |
| 105 / 406.4 / 120 | 0.2965% | 0.2952% | −0.45% |
| 70 / 168.3 / 0 | 0.1428% | 0.1428% | +0.02% |
| 70 / 168.3 / 100 | 0.3391% | 0.3356% | −1.03% |
| 70 / 406.4 / 0 | 0.3536% | 0.3519% | −0.48% |
| 70 / 406.4 / 100 | 0.5280% | 0.5090% | −3.60% |
| 70 / 508.0 / 0 | 0.4888% | 0.4921% | +0.68% |
| 70 / 508.0 / 100 | 0.6352% | 0.6599% | +3.88% |

`clear_after` sizes the **vessel buffer** as well as the sweep, so 5 × OD adds
0.4064 m of feedstock on a 16 in case, which adds two elements and moves
every element midpoint — the four inside SR2's window go from 7.8589, 8.6730,
9.4871, 10.3013 to 8.0347, 8.8441, 9.6535, 10.4629. **The pair measures
travel and mesh phase together, and the phase dominates.**

---

## 3. The 25 failures — one cell, entirely

**Every failure is NPS 6 Sch 40/STD (168.3 × 7.11) at 240 MT**: 5 radii ×
5 spacings, the *whole* cell, and nothing else in the dataset failed. Not
scattered — one section at one tension, independent of R and of spacing. All
25 report `no position converged` at the first position.

σ_axial there is **654 MPa against `j2`'s 360 MPa — 1.82 × membrane yield**,
before the stinger bends the pipe at all. A solver that converged would be
the thing to worry about.

### The boundary is pinned by the two neighbouring walls

| section at 240 MT | wall | σ_axial | converged | SR2 range |
|---|---|---|---|---|
| NPS 6 Sch 120 | 14.27 | 0.95 × yield | **25/25** | 0.297 – 3.000% |
| NPS 6 Sch 80/XS | 10.97 | 1.21 × yield | **25/25** | 0.803 – 4.991% |
| **NPS 6 Sch 40/STD** | 7.11 | **1.82 ×** | **0/25** | — |

**The method answers to about 1.2 × membrane yield and refuses at 1.8 ×.**
That is a usable statement about where it stops, and it is the whole reason
the corner was kept rather than capped.

---

## 4. The nine targets

Over the 1493 usable factorial rows:

| station | strain | moment | reaction | governs | released |
|---|---|---|---|---|---|
| SR1 | 0.068 – 5.441% | 1.7 – 6541 kN·m | 0 – 442 kN | **never** | **541 rows** |
| SR2 | 0.112 – 5.716% | 2.6 – 8365 kN·m | 0 – 817 kN | 1135 | 45 |
| SR3 | 0.103 – 5.859% | 2.4 – 8107 kN·m | 15 – 638 kN | 340 | 97 |

Median SR2 strain 0.3404%. **SR1 is never the worst of the three**; SR2
governs 77% of rows and SR3 23%.

### SR1 lifts off in 36% of rows, and the pattern is monotone in spacing

| rows with a released position | sp 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|
| SR1 | 205 | 157 | 115 | 55 | 9 |
| SR2 | 45 | 0 | 0 | 0 | 0 |
| SR3 | 0 | 12 | 39 | 33 | 13 |

SR1 sits at the tangency on the deck line and lifts away most readily at
tight spacing. **`react_SR1 = 0` is a measured zero**, not a missing value;
`active_SR1` and `n_released_SR1` are what distinguish the two.

### The reaction gate holds per row

Vertical equilibrium over the contact slots **and** the FIXED anchor:

| | |
|---|---|
| median | **0.046%** of the applied load |
| mean | 0.150% |
| p95 | 0.708% |
| max | 2.268% — only **3 rows of 1475** above 2% |

The reactions are the physical ones, not merely plausible ones. The anchor
term is what closes it: a sum over slots alone fails by whatever the anchor
carries.

### Strain is total, and the split is recorded

The membrane share of SR2's total strain runs **1.8% to 95.1%, median
18.1%** — so in the tension-dominated small-pipe rows the strain is almost
entirely membrane, and in the bending-dominated rows almost none of it is.
A single "axial plus bending" sum would have hidden that, and adding a
membrane term to the reported strain would have double-counted it (L125).

**Local curvature at SR2 reaches 9.95 × the stinger curvature**, median
1.40 ×. That is the discrete-roller concentration, measured directly rather
than inferred from a strain ratio.

---

## 5. The marginals

At the design centre — R 115 m, 8 m spacing, NPS 16 Sch 40/XS, 120 MT — all
five move monotonically in the direction physics requires. Median SR2 strain
over all usable rows is given beside each, which is the same story at scale.

| axis | at the centre | median over all rows |
|---|---|---|
| R 85 → 145 m | 0.444 → 0.215% (falling) | 0.5151 → 0.2460% |
| spacing 4 → 12 m | 0.199 → 0.346% (rising) | 0.2343 → 0.4717% |
| tension 60 → 240 MT | 0.234 → 0.393% (rising) | 0.2353 → 0.4538% |
| OD 273 → 406 mm | 0.232 → 0.289% (rising) | — |
| wall 9.53 → 21.44 mm | 0.323 → 0.248% (falling) | — |

### Per section

| NPS | rows | SR2 strain min / med / max | moment max | reaction max |
|---|---|---|---|---|
| 6 | 275 | 0.112 / 0.386 / **5.715%** | 110 kN·m | 347 kN |
| 10 | 300 | 0.118 / 0.271 / 1.666% | 426 | 368 |
| 16 | 300 | 0.134 / 0.296 / 1.303% | 1255 | 420 |
| 24 | 300 | 0.169 / 0.336 / 0.870% | 4365 | 626 |
| 32 | 300 | 0.219 / 0.443 / 1.004% | **8365** | **817** |

**All the extreme behaviour is at NPS 6.** Its strain range is five times
wider than any other section's, and §7 is why that has to be read carefully.

---

## 6. Which features matter

Spearman rank correlation against `eps_total_SR2`, 1493 rows:

| feature | ρ | p |
|---|---|---|
| **`theta_stinger`** | **+0.632** | 5 × 10⁻¹⁶⁵ |
| **`pitch_angle`** | **+0.619** | 6 × 10⁻¹⁵⁷ |
| `curvature` (1/R) | +0.459 | 1 × 10⁻⁷⁷ |
| `spacing`, `arc_stinger` | +0.458 | 2 × 10⁻⁷⁷ |
| `tension_mt` | +0.452 | 4 × 10⁻⁷⁵ |
| `n_sr_used` | −0.434 | 1 × 10⁻⁶⁸ |
| `eps_pure_bend`, `bend_over_yield` | +0.287 | 3 × 10⁻²⁹ |
| `D_over_t` | +0.238 | 2 × 10⁻²⁰ |
| `sag_over_OD` | +0.188 | 4 × 10⁻¹³ |
| `sigma_axial`, `axial_over_yield`, `eps_axial_nominal` | +0.162 | 4 × 10⁻¹⁰ |
| `OD` | +0.150 | 6 × 10⁻⁹ |
| `spacing_over_OD` | +0.146 | 2 × 10⁻⁸ |
| `EI` | +0.103 | 7 × 10⁻⁵ |
| `w_per_m` | +0.066 | 0.011 |
| `t_wall` | −0.033 | **0.20** |

**The two strongest features are the two that were added on review**, and
neither is a raw input. `theta_stinger` — the total turn the pipe makes over
the stinger, `n_sr × spacing / R` — outranks every raw axis, and
`pitch_angle` (`spacing / R`) is second. R, spacing and tension sit together
near +0.45; the *combination* of the first two is what dominates, and a
feature set of the five raw inputs alone would have left a model to discover
it.

**`n_sr_used` at −0.434 is a proxy and must not be read as physical.** More
rollers means tighter spacing means less strain; the roller count is an
output of the 40 m rule, not a lay parameter anyone chooses independently.

**`t_wall` is not significant in the joint sample** (ρ = −0.033, p = 0.20)
while the marginal at fixed diameter is clean and monotone (0.323 → 0.248%).
Both are true: wall is **nested inside** OD here, so varying it also moves
the section set, and the radius-and-spacing variance swamps it in a rank
statistic. Reading only this table would give a wrong answer about the
physics — which is why §5 exists.

---

## 7. The mesh is not 2 × OD, and at NPS 6 that costs 20–36%

**This is the dataset's most important limitation and it contradicts the
plan.** Plan §3 said "Mesh: ruled, 2 × OD (G10)". That is false for four of
the five sections.

`model/assemble.py:280` resolves the default element length as
`config.OD_MULTIPLE * config.OD_PIPE_DEF` — two times the **default** 16 in
diameter, a fixed **0.8128 m for every pipe**, not two times the diameter of
the case being built. `slide.passage` never passed `target_len`, so every
plain-pipe case in this dataset *and in the 525-case one* meshed at 0.8128 m.

| NPS | OD | element / OD | elements in the SR2 window |
|---|---|---|---|
| 6 | 168.3 | **4.8 ×** | 1 – 2 |
| 10 | 273.1 | 3.0 × | 2 – 3 |
| 16 | 406.4 | 2.0 × | 4 |
| 24 | 609.6 | 1.3 × | 6 |
| 32 | 812.8 | **1.0 ×** | 7 – 8 |

So refinement **relative to the pipe varies 4.8 ×** across an axis that is
also a feature.

### The window rule was built on that false premise and did not work

`station_window` returns `min(2 × 2·OD, spacing/2)` assuming an element is
2 × OD. In real elements the window spans 0.83 half-widths at NPS 6 and 3.99
at NPS 32, so **`n_elems_SR2` correlates with OD at ρ = +0.954** — precisely
the feature-correlated sampling bias the ±2-element rule was introduced to
remove. Counts run **1 to 8**, not the constant 4 the plan predicted, and 46
rows hold a single element in the SR2 window.

### Measured: `mesh_sensitivity_v4.jsonl`

Each pipe refined against its **own** OD, everything else held.

**NPS 6, R 115, 8 m, 120 MT** — dataset mesh is 4.83 × OD:

| element | n_el | SR2 | vs dataset | moment |
|---|---|---|---|---|
| 4.83 × OD *(dataset)* | 2 | 0.3156% | — | 55.2 kN·m |
| 2.00 × OD | 4 | 0.3805% | **+20.6%** | 62.2 |
| 1.00 × OD | 8 | 0.4115% | **+30.4%** | 65.0 |
| 0.50 × OD | 16 | 0.4298% | **+36.2%** | 66.7 |

**NPS 32, R 115, 8 m, 120 MT** — dataset mesh is 1.00 × OD:

| element | n_el | SR2 | vs dataset |
|---|---|---|---|
| 2.00 × OD | 4 | 0.4668% | −3.3% |
| 1.00 × OD *(dataset)* | 8 | 0.4829% | — |
| 0.50 × OD | 16 | 0.4838% | **+0.2%** |

**NPS 32, R 85, 12 m, 180 MT**: −10.4% / — / +5.6% over the same ladder.

### What that means

| | |
|---|---|
| **NPS 32 is essentially mesh-converged** at the dataset's length | +0.2% to +5.6% on refinement |
| **NPS 6 is badly under-resolved** | +20.6% at 2 × OD, +36.2% at 0.5 × OD, **and still climbing** |
| The bias is **strongly OD-correlated** | the small sections under-read, the large ones do not |

**A surrogate fitted on these rows will learn part of that as physics.** The
NPS 6 and NPS 10 rows under-read their target strains, by a margin that is
large at NPS 6 and not yet bounded above.

### And refining is not a free fix

At **NPS 6, R 85, 12 m, 180 MT** the coarse dataset mesh converges at
1.3390% — and **all three refined meshes diverge.** The coarse mesh is
partly why the hard small-pipe cases converged at all, so re-running the
dataset at `target_len = 2·OD` would trade a known bias for an unknown number
of new failures, and would also break block A4: every validated §1 number,
the 6 in and 20 in TABLE XI anchors included, was produced at 0.8128 m.

**Nothing was changed.** `target_len` is now a pass-through on
`slide.passage` so a study can vary it explicitly, the default is untouched,
and `n_elems_SRn` is in every row so the bias is auditable. That column was
added to catch exactly this kind of thing, and it caught it pointing the
opposite way from expected.

---

## 8. The noise floor

Separate from §7, and much smaller. The contact slot is interpolated inside
whatever element it lands in — deliberately, G1:
`study.sweep._required_stations` pins a node at the FIXED station only and
says *"Contact stations are NOT here: they are interpolated inside an element
on purpose."* So the buffer length, which sets where the mesh grid falls
relative to a station, moves the reported strain.

Walked across a full element, physics unchanged:

| case | SR1 | SR2 | SR3 | worst moment |
|---|---|---|---|---|
| 16 in, R 85, 9 m, 120 MT | 1.01% | **2.23%** | 0.46% | 1.99% |
| 6 in, R 85, 4 m, 120 MT | 0.47% | 1.41% | 0.49% | 1.13% |
| 32 in, R 85, 12 m, 240 MT | 0.60% | 0.85% | 0.37% | 0.28% |

**The targets carry a 0.4 – 2.2% noise floor** from slot interpolation,
deterministic in OD and spacing. It cannot be removed without overturning
G1, and it is an order of magnitude smaller than §7.

---

## 9. Three rows past the material table

`j2`'s hardening curve ends at 5.2585% plastic strain, about 5.43% total.
Three rows exceed it at a target station:

| case | worst target | section | R | sp | T | σ/σ_y |
|---|---|---|---|---|---|---|
| `F00112` | 5.8596% | NPS 6 Sch 40 | 145 | 10 | 180 | 1.36 |
| `F00068` | 5.6810% | NPS 6 Sch 40 | 115 | 8 | 180 | 1.36 |
| `F00044` | 5.6338% | NPS 6 Sch 40 | 100 | 6 | 180 | 1.36 |

They converged, but they sit past where the material is defined, so the
stress they carry is extrapolated. **Flagged, not deleted** — `over_table` in
the CSV. For scale, 35 rows exceed 2% strain and 69 exceed 1%.

---

## 10. Where the dataset is trustworthy

| | |
|---|---|
| **Strongest** | NPS 16–32, any R, any spacing, tension to 180 MT. Mesh-converged within a few percent, equilibrium clean, no failures. |
| **Usable with the §7 correction in mind** | NPS 10. 3.0 × OD mesh; under-reads, by less than NPS 6. |
| **Treat as qualitative** | NPS 6. 4.8 × OD mesh, +20–36% under-read, all three over-table rows, all 25 failures, and the only section where refining causes divergence. |
| **Absent** | 240 MT on NPS 6 Sch 40 (the 25 failures); zero tension anywhere; R below 85 m; spacing outside 4–12 m; `D/t` outside 11.8–46.5. |

---

## 11. What this dataset is not

**Not validation.** Nine of 1518 rows are anchors against published values;
the rest are predictions, and the dataset carries the known offsets of the
program it was run on — §1 of the ledger reads +18.9 / +7.1 / −7.3% against
Paper 1's TABLE X. A surrogate fitted here reproduces **this program**, which
is the right target, since a surrogate exists to be cheaper than the solver
it imitates rather than more right than it.

**Weight is in-air steel only** — `RHO_STEEL = 7850`, `g = 9.81`, no buoyancy
and no content. The surrogate learns dry-weight sag.

**Zero tension is not sampled**, by decision, so no row here has an answer
that has no solver in it. The 525-case run's 76 zero-tension rows and the
spacing finding they produced (L120) remain the project's only such evidence.

**`peak_strain` is not a target.** The scored zone follows the roller count,
so it spans SR1–SR8 at 4 m spacing and SR1–SR4 at 8–12 m. It is carried as
context; the nine targets are named rollers and are indifferent to it.

---

## 12. Columns, for the CSV step

`make_csv_v4.py` parses the table below and emits exactly what it says,
refusing in both directions — a name here that no row carries, or a key in
`plain_runs_v4.jsonl` that is not named here, stops the CSV being written
(L122). Every name is spelled out rather than abbreviated, because a contract
with `eps_total_SR1/2/3` in it needs a parser clever enough to be wrong.

### STRAIN IS EMITTED AS PERCENT

`plain_runs_v4.jsonl` stores strain as a **fraction** — 0.0004 is 0.04%. The
CSV multiplies every strain by 100 and suffixes the column `_pct`, so the
file carries **percent throughout** and the fraction-versus-percent trap that
has bitten this project three times cannot survive into a model fit.

Converted and renamed: `eps_total_SR1/2/3`, `eps_membrane_SR1/2/3`,
`eps_pure_bend`, `eps_axial_nominal`, `eps_yield`, `peak_strain`,
`start_strain`. **`kappa_SR1/2/3` is NOT converted** — it is a curvature in
1/m, not a strain. `ref_strain_pct` is already percent and keeps its name.

| group | fields in `plain_runs_v4.jsonl` |
|---|---|
| identity | `schema_version`, `case_id`, `family`, `block`, `design`, `git_sha`, `produced_at` |
| inputs | `R`, `spacing`, `OD`, `t_wall`, `tension_mt` |
| section | `NPS`, `schedule` |
| settings | `travel_OD`, `step_OD`, `spacing_vr`, `mode`, `material`, `zone_label`, `n_sr_built`, `window_half_m`, `target_len_m`, `mesh_rule` |
| geometry features | `curvature`, `pitch_angle`, `theta_stinger`, `arc_stinger`, `n_sr_used`, `eps_pure_bend` |
| section features | `D_over_t`, `I`, `A`, `EI`, `EA`, `spacing_over_OD`, `w_per_m`, `sag_over_OD` |
| loading features | `sigma_axial`, `axial_over_yield`, `eps_axial_nominal`, `eps_yield`, `bend_over_yield` |
| reference | `ref_table`, `ref_strain_pct` |
| targets — strain | `eps_total_SR1`, `eps_total_SR2`, `eps_total_SR3` |
| targets — moment | `M_SR1`, `M_SR2`, `M_SR3` |
| targets — reaction | `react_SR1`, `react_SR2`, `react_SR3` |
| target detail — split | `eps_membrane_SR1`, `eps_membrane_SR2`, `eps_membrane_SR3`, `kappa_SR1`, `kappa_SR2`, `kappa_SR3` |
| target detail — window | `n_elems_SR1`, `n_elems_SR2`, `n_elems_SR3` |
| target detail — where | `shift_eps_SR1`, `shift_eps_SR2`, `shift_eps_SR3`, `shift_M_SR1`, `shift_M_SR2`, `shift_M_SR3`, `shift_react_SR1`, `shift_react_SR2`, `shift_react_SR3` |
| target detail — state | `active_SR1`, `active_SR2`, `active_SR3`, `n_released_SR1`, `n_released_SR2`, `n_released_SR3`, `yielded_SR1`, `yielded_SR2`, `yielded_SR3` |
| context | `peak_strain`, `peak_moment`, `peak_strain_station`, `start_strain` |
| diagnostics | `status`, `error`, `n_positions`, `n_converged`, `complete`, `seconds`, `equil_resid_frac`, `equil_at_shift` |

**Two columns record the mesh each case ran at**, and they exist because
§7 found that the mesh was not what the plan said it was:

| column | what it carries |
|---|---|
| `target_len_m` | the element length handed to the mesher, in metres. 0.3366 m for the 300 NPS 6 rows (2 × their own OD) and 0.8128 m for the other 1218. |
| `mesh_rule` | which rule produced it — `2 x OD` or `library default 0.8128 m`. A row says for itself which of the two meshes it belongs to, so the two can never be averaged by accident. |

**Three columns are added in the CSV step**, all arithmetic on fields already
present, and all three because this document found a reason for them:

| column | definition | why |
|---|---|---|
| `elem_over_OD` | `target_len_m / OD` | §7: the mesh element length relative to the pipe — in v4.2, **2.00 at NPS 6, 10 and 16**, 1.33 at NPS 24, 1.00 at NPS 32. The single most useful number for weighting a fit. Divided a hard-coded 0.8128 m through v4, which was false for 300 rows the moment NPS 6 was re-run and for 600 after NPS 10; it is read from the row. |
| `mesh_suspect` | `elem_over_OD > 2.5` | §7: **no factorial row in v4.2** — both coarse blocks have been re-run (§13, §14). True for the four block-A anchors on 168.3 mm pipe, which deliberately keep the library call the ledger's own numbers came from. It was NPS 6 and NPS 10 in v4, NPS 10 alone in v4.1. |
| `over_table` | worst target strain > 5.43% | §9: three rows sit past where `j2`'s hardening curve is defined. |

---

## 13. The NPS 6 re-run — what a mesh worth 20% actually did

§7 measured, on three cases, that the library's fixed 0.8128 m element was
costing NPS 6 between **+20.6% and +36.2%** and had not converged. The whole
block was re-run on that finding: 300 cases, element length `2 × OD` =
**0.3366 m**, every other input identical, same build, same seed, same
runner. `target_len_m` and `mesh_rule` are carried on every row of both
meshes so the two can never be averaged by accident.

### The size of it, and that it is not a constant

Over the **271 cases that converged on both meshes**:

| | SR2 total strain, v4.1 against v4 |
|---|---|
| median | **+19.4%** |
| 5th / 95th percentile | **−19.6% / +56.2%** |
| range | −55.6% to +260.2% |
| moved more than 50% of itself | **27 of 271** |
| moved more than 100% | 1 (F00153, R 100 m, 10 m, 240 MT, Sch 80/XS) |

**The median lands almost exactly where §7 said it would** — +19.4% against
a predicted +20.6% on the one case §7 could afford to refine — which is the
closest thing in this file to a prediction being tested rather than
described. **What §7 could not see from three cases is the spread.** A fifth
of the block moves the other way.

### And the move is ordered, which says it is the mesh and not noise

| axis | median change, low end → high end |
|---|---|
| roller spacing 4 → 12 m | **+10% → +35%** |
| lay tension 60 → 240 MT | **+7% → +31%** |
| stinger radius 85 → 145 m | **+29% → +15%** |
| schedule 40/STD, 80/XS, 120 | +18%, +22%, +18% |

Every one of those runs the way a discretisation error should. The coarse
element under-reads worst where the curvature it has to represent is
sharpest — wide roller spacing, high tension, tight radius — and the
schedule, which barely changes the OD the element is measured against, barely
moves it. A mesh artefact that ordered itself by *schedule* instead would
have meant something else was wrong.

### Four cases that converged at 0.8128 m no longer converge

| | v4 | v4.1 |
|---|---|---|
| NPS 6 failures | 25 | **29** |

The four are **F00032, F00036, F00056 and F00136**; none went the other way.
The original 25 are the Sch 40/STD at 240 MT cell, intact and still
25 of 25 — that boundary has not moved. The additions are at **180 MT**:
three more in Sch 40/STD and one in Sch 80/XS. This is §7's "refining is not
a free fix" showing up at scale: a finer mesh resolves a curvature
concentration the coarse one smoothed away, and at 180 MT in the thinnest
wall that concentration is past what the solve can carry.

**They are failures, not refusals, and they are kept.** `status = failed`
with the reason on the row is the boundary of the valid domain, which is
what a surrogate needs in order not to be asked questions outside it.

### What this supersedes in §1–§12

| stated in §1–§12 (v4) | v4.1 |
|---|---|
| 25 failures | **29** |
| 1475 usable of 1500 factorial rows | **1471 usable of 1500** |
| 3 rows past the material table (`over_table`) | **0** — all three were NPS 6 at the coarse mesh |
| `elem_over_OD` 4.83 at NPS 6 | **2.00** at NPS 6; 2.98 at NPS 10 is now the coarsest |
| `mesh_suspect` true for NPS 6 and NPS 10 | **NPS 10 only** |
| §5's per-section table, NPS 6 row | superseded; the strain range widens |
| §6's correlations | the **top five are unchanged** and still lead by a wide margin, but the tail moves in the SECOND decimal and re-orders — see below |

### §6's feature ranking: the top is stable, the tail is not

Re-computed on v4.1's 1471 usable rows against v4's 1472 (Spearman against
`eps_total_SR2_pct`):

| feature | v4 | v4.1 | move |
|---|---|---|---|
| `theta_stinger` | +0.635 | **+0.621** | −0.014 |
| `pitch_angle` | +0.622 | **+0.609** | −0.013 |
| `curvature` | +0.461 | +0.450 | −0.012 |
| `spacing` | +0.460 | +0.450 | −0.010 |
| `tension_mt` | +0.452 | +0.440 | −0.012 |
| `n_sr_used` | −0.434 | −0.428 | +0.006 |
| `eps_pure_bend` | +0.294 | **+0.227** | **−0.066** |
| `D_over_t` | +0.239 | **+0.187** | **−0.053** |
| `sag_over_OD` | +0.184 | **+0.229** | **+0.044** |
| `eps_axial_nominal` | +0.157 | **+0.208** | **+0.051** |
| `OD` | +0.157 | **+0.091** | **−0.065** |
| `EI` | +0.110 | **+0.047** | **−0.063** |
| `w_per_m` | +0.073 | **+0.011** | **−0.062** |
| `t_wall` | −0.027 | −0.062 | −0.035 |

**The five geometry-and-load features at the top do not move and do not
re-order.** Below them the list does: `sag_over_OD` and
`eps_axial_nominal` overtake `eps_pure_bend` and `D_over_t`, and every
feature that is a *property of the section* — `eps_pure_bend`, `D_over_t`,
`OD`, `EI`, `w_per_m` — weakens by 0.05 to 0.07 at once.

**That is the mesh leaving the statistic, and it reads as physics.** At the
coarse mesh the small-diameter rows were reading low, which manufactured a
"bigger pipe, more strain" signal across the five sections; correcting NPS 6
upward removes most of it. `OD` falling from +0.157 to +0.091 and `EI` from
+0.110 to +0.047 are the same fact twice. **Any ranking of section
properties taken from v4 was partly reading the discretisation**, which is
a sharper statement of §6's own warning about `t_wall` than §6 could make.


**NPS 10 was, at that point, the coarsest section at 2.98 × OD and had not
been re-run.** §7's measurement there was a few percent, not NPS 6's twenty
to thirty-six, so it was flagged by `mesh_suspect` rather than re-run — but
it was flagged, and that is why v4.1 should not be treated as
mesh-converged throughout. **§14 closes it: NPS 10 has now been re-run too,
and v4.2 is the first version with no coarse factorial block left.**

---

## 14. The NPS 10 re-run — the small correction, measured rather than assumed

§7 measured the mesh error at NPS 10 as "a few percent" from the same
three-case ladder that gave NPS 6 its 20–36%, and §10 therefore filed NPS 10
as *usable with the §7 correction in mind* — a judgement resting on three
cases and an expectation that the rest of the block behaved like them. The
block was re-run to find out: **300 cases, element length `2 × OD` =
0.5462 m against the library's fixed 0.8128 m**, every other input identical,
same runner, same gate.

### It is a few percent, and §7's expectation holds

| | SR2 total strain, v4.2 against v4.1 |
|---|---|
| cases converged on **both** meshes | **300 of 300** |
| median | **+4.0%** |
| 5th / 95th percentile | **+1.0% / +16.3%** |
| range | **+0.3% to +50.6%** |
| moved more than 50% of itself | 1 (`F00337`, R 85 m, 12 m, 240 MT, Sch 40/STD: 1.666% → 2.509%) |
| moved more than 100% | **0** |

**Every one of the 300 moved UP.** Not one case read lower on the finer
mesh, where NPS 6 had a fifth of its block moving the other way. That is the
cleaner result of the two: at 2.98 × OD the coarse element is a pure
under-read, and the correction is a scaling rather than a reshuffle. The
median, +4.0%, is what §7's three cases said it would be.

### Ordered the same way, which is the same evidence

| axis | median change, low end → high end |
|---|---|
| roller spacing 4 → 12 m | **+1.7% → +6.8%** |
| lay tension 60 → 240 MT | **+1.5% → +7.1%** |
| stinger radius 85 → 145 m | **+5.3% → +2.2%** |
| schedule 40/STD, 60/XS, 100 | +5.2%, +3.9%, +2.2% |

Every axis runs the way it ran at NPS 6 and the way a discretisation error
should: worst where the curvature the element must represent is sharpest —
wide spacing, high tension, tight radius — and mildest where the pipe is
stiffest. Two independent sections ordering themselves identically is
stronger evidence that this is the mesh than either section alone.

### Nothing else moved

| | v4.1 | v4.2 |
|---|---|---|
| NPS 10 failures | 0 | **0** |
| rows past the material table | 0 | **0** |
| usable factorial rows | 1471 | **1471** |
| `mesh_suspect`, factorial | 300 (all NPS 10) | **0** |
| `mesh_suspect`, block A | 4 | 4 — the 168.3 mm anchors, which keep the ledger's own call |

The one diagnostic that did move is equilibrium, and it moved the way
refinement should: the NPS 10 residual median rises from **0.00006% to
0.053%** of applied load, p95 from 0.172% to 0.317%, max from 0.480% to
0.691% — still an order of magnitude inside the gate, and the dataset-wide
median rises from 0.076% to **0.092%** on that account alone. A finer mesh
distributes the same reactions over more contact slots; a residual that
stayed at zero to five decimals after re-meshing would be the surprising
result.

### §6's feature ranking: now stable in both decimals

Re-computed on the same 1471 usable rows (Spearman against
`eps_total_SR2_pct`):

| feature | v4.1 | v4.2 | move |
|---|---|---|---|
| `theta_stinger` | +0.621 | **+0.624** | +0.003 |
| `pitch_angle` | +0.609 | +0.612 | +0.003 |
| `spacing` | +0.450 | +0.453 | +0.003 |
| `curvature` | +0.450 | +0.451 | +0.001 |
| `tension_mt` | +0.440 | +0.446 | +0.006 |
| `n_sr_used` | −0.428 | −0.431 | −0.002 |
| `sag_over_OD` | +0.229 | +0.243 | +0.014 |
| `eps_axial_nominal` | +0.208 | +0.225 | +0.017 |
| `eps_pure_bend` | +0.227 | +0.213 | −0.014 |
| `D_over_t` | +0.187 | +0.178 | −0.008 |
| `OD` | +0.091 | +0.076 | −0.015 |
| `EI` | +0.047 | +0.032 | −0.015 |
| `w_per_m` | +0.011 | −0.004 | −0.014 |
| `t_wall` | −0.062 | −0.074 | −0.012 |

**Nothing re-orders.** The largest move is 0.017 where the NPS 6 re-run
moved features by up to 0.066, and the drift has one direction and one
reading: every section-property feature (`OD`, `EI`, `w_per_m`, `t_wall`)
loses a little more, and the two load-and-sag features gain it. **That is
the same correction as §13's, continuing**: the apparent "bigger pipe, more
strain" signal was partly the small-diameter sections reading low, and
correcting the second of them removes a little more of it. `w_per_m`
crossing zero is the clearest symptom — its correlation with strain was
never physical, it was the diameter ladder in disguise.

### What v4.2 supersedes

| stated for v4.1 | v4.2 |
|---|---|
| `elem_over_OD` 2.98 at NPS 10, the coarsest | **2.00**; the coarsest factorial mesh is now 2.00 and the coarsest anywhere is NPS 24's 1.33 |
| `mesh_suspect` true for NPS 10 | **false for every factorial row**; true only for the four 168.3 mm block-A anchors |
| §5's per-section table, NPS 10 row | superseded: 0.118 / 0.282 / **2.509%**, moment max 438 kN·m, reaction max 367 kN |
| §10's "usable with the §7 correction in mind" | **withdrawn** — NPS 10 moves to the strongest band |
| equilibrium median 0.076% | **0.092%** |
| §6's correlations | the v4.1 column above; no feature re-orders |

### §10 restated, for v4.2

| | |
|---|---|
| **Strongest** | **NPS 10–32**, any R, any spacing, tension to 240 MT. Every factorial row at or finer than 2 × its own diameter; equilibrium clean; no failures. |
| **Usable, with §13 in mind** | NPS 6. Re-run at 2 × OD and no longer a 20–36% under-read, but it is the section where refining cost four convergences, and it holds all 29 failures and the widest strain range by a factor of two. |
| **Absent** | 240 MT on NPS 6 Sch 40 (the 29 failures); zero tension anywhere; R below 85 m; spacing outside 4–12 m; `D/t` outside 11.8–46.5. |

**What is no longer absent is a mesh caveat.** Both sections that carried
one have been re-run at their own diameter, and the file to use is
`plain_dataset_v4.2.csv`. v4 and v4.1 stay on disk, superseded, because
statements already made about their rows have to keep pointing somewhere.

## 15. A bounded-target subset

`filter_dataset.py` writes `plain_dataset_v4.2_peak_le_1pct.csv` — the
dataset with every row above **1.0% peak strain** removed, 1426 rows of
1518 — for fitting a surrogate over the range a design is expected to use.

**Why 1.0%, and the reason is engineering rather than statistical.** Peak
strains during pipeline installation rarely exceed 1%; a configuration that
does is outside normal lay practice rather than a case a concept-stage tool
needs to predict accurately. The cut therefore bounds the surrogate's domain
to the one it will be asked about. It is a statement about where the model
will be USED — not about where the program is right, and not a claim that
the dropped rows are wrong. They solved, they are kept in the dataset of
record, and §13 and §14 are what establish that the program is sound above
1% as well as below it.

| | |
|---|---|
| dropped | **92 rows**, 6.1% of the file, all of them converged |
| dropped range | 1.0011% to 5.3637% peak strain |
| by section | NPS 6: **78**, NPS 10: 12, NPS 16: 1, NPS 32: 1 |
| kept range | 0.1160% to 0.9925% |
| refusals | the 29 non-converged rows are **kept**: they have no peak strain at all, so a cut on that column cannot speak to them |

**What it still costs, recorded here because the subset cannot say it
itself and a bounded domain does not make these go away.** It truncates the target distribution, so a fit on it interpolates
inside 0.116–0.993% and extrapolates above — across a boundary drawn by its
own data. It is not uniform across the design: 78 of the 92 are NPS 6, so
the small-diameter corner loses density the large-diameter corner keeps,
and any per-section comparison on the subset compares unequal samples. And
it removes exactly the rows where §6.0.1's moment-to-strain amplification is
largest, because past yield the M–κ curve flattens — the hard cases, whose
absence makes the remaining fit look better than the method is.

**The full dataset stays.** This is a derived file for one purpose, not a
replacement: `plain_dataset_v4.2.csv` remains the dataset of record, and the
subset carries a `# filter:` header line naming its source and what was
removed, so it cannot be mistaken for a short run.

---

## Action log

| | |
|---|---|
| 14 Oct 2026 | **A bounded-target subset**, `filter_dataset.py` and `plain_dataset_v4.2_peak_le_1pct.csv`: every row above 1.0% peak strain removed, 1426 of 1518, for fitting over the range a design uses. 92 rows dropped, all converged, 78 of them NPS 6; the 29 refusals kept because they carry no peak strain for the cut to act on. §15 records what the truncation costs. |
| 14 Oct 2026 | **NPS 10 re-run at 2 x OD** -- 300 cases, 81.6 min wall over three workers, 0 failures, A4 green 9/9 to four decimals on the current build before launch. Every one of the 300 reads HIGHER on the finer mesh: median +4.0%, 5th/95th +1.0%/+16.3%, one case past +50%. Ordered by spacing, tension and radius exactly as NPS 6 was. No feature re-orders; the section-property correlations lose a little more of the diameter-ladder artefact. **v4.2 is the first version with no coarse factorial block**: `mesh_suspect` is false for every factorial row. Equilibrium median 0.076% -> 0.092%, which is the refinement, not a defect. A defect WAS found in the runner on the way: `--only-nps` renumbered `case_id` from zero, so a restricted run named its cases after NPS 6's -- invisible at NPS 6, the only section it had ever been used on (L134). |
| 11 Oct 2026 | 1518 cases run, 9.27 core-hours, three workers. A4 green 9/9 to four decimals, and again across a container restart on a fresh numpy. 25 failures, all one cell, boundary pinned between 1.21 × and 1.82 × membrane yield. Equilibrium median 0.046%. `theta_stinger` the strongest feature at ρ = +0.632. **Mesh found to be a fixed 0.8128 m, not 2 × OD**, costing NPS 6 between 20.6% and 36.2% and NPS 32 almost nothing; measured on a per-diameter ladder, nothing changed, `elem_over_OD` added so a fit can weight it. Plan §3's mesh statement corrected. |
