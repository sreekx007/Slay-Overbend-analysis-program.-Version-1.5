# ilssimple_dataset_ALL.csv -- what every column means

7272 rows, 70 columns. 4967 ok, 1973 partial, 327 overstrained, 5 refused.
Merged 2026-10-18T01:58:02+00:00 from ilssimple_runs.shard0.jsonl:1818, ilssimple_runs.shard1.jsonl:1818, ilssimple_runs.shard2.jsonl:1818, ilssimple_runs.shard3.jsonl:1818.

## How to read it

* The header is row 1. There is no banner line above it.
* **`status`** says what a row is, and the four values mean different things:
  * `ok` -- solved, swept its whole travel, the peaks are peaks.
  * `partial N/M` -- solved fewer positions than planned; the peaks are over what was swept.
  * `Overstrained, >2%` -- the pipe went past 2% strain inside the window and the sweep was STOPPED there on purpose. **The peak in such a row is a LOWER BOUND, not the maximum** -- we stopped looking. Use these rows to predict WHETHER a configuration overstrains, not by how much.
  * `failed` -- the program could not solve it. A defect or a state outside the material model, never a result.
* **Positions** (`*_x_OD`) are signed distances in pipe diameters from the CENTRE of the component, positive toward the vessel. The sign is the only thing saying which end, so do not take the absolute value.
* **Blank cells** are honest: a shroud-only baseline row (block B) has no component, so every `comp_*` column is empty; a refused row has no targets at all.
* `block` is **F** for a training case and **B** for a shroud-only baseline -- the lift with no stiffening.

## The columns, in file order

| # | column | unit | role | meaning |
|---|---|---|---|---|
| 1 | `schema_version` | - | identifier | version of this column contract |
| 2 | `case_id` | - | identifier | numbered over the whole design then filtered, never the other way (L134) |
| 3 | `family` | - | identifier | ils-simple |
| 4 | `block` | - | identifier | **B, F.** B = the shroud-only baselines (lift with no stiffening, item 42), F = the training cases. The old block A controls were dropped 16 Oct 2026 (item 39) |
| 5 | `set` | - | stratum | **S1, S2, S3.** which of the three given sets this row belongs to. Carried so a surrogate can be fitted per set or pooled |
| 6 | `set_name` | - | label | **short thick, short large-OD, long simplified.** the set's intent, in words |
| 7 | `design` | - | identifier | the design that produced this row |
| 8 | `git_sha` | - | identifier | build that produced the row |
| 9 | `produced_at` | ISO-8601 | identifier | UTC timestamp |
| 10 | `NPS` | in | design axis | **8, 16, 24.** nominal pipe size; OD 219.1, 406.4, 609.6 mm |
| 11 | `OD` | m | design axis | **0.2191, 0.4064, 0.6096.** outside diameter, from NPS |
| 12 | `t_wall` | m | design axis | **OD/15, OD/25.** wall thickness, set by D_over_t rather than a catalogue schedule |
| 13 | `D_over_t` | - | design axis | **15, 25.** diameter over wall thickness. TWO walls, the extremes: the design asked for 15/20/25 and the middle level was dropped on cost (448 core-hours at three walls against 298 at two). Cost is uniform across walls, so this is the cheapest axis to thin and the only one where thinning leaves a surrogate INTERPOLATING rather than extrapolating |
| 14 | `D_over_t_nominal` | - | design axis | **15, 25.** the SWEPT LEVEL of D/t, exactly 15 or 25. `D_over_t` beside it is the BUILT ratio, OD / t_wall, and reads 14.9997 or 25.0007 because propose_cases rounds t_wall to 6 decimal places (0.2191 / 15 = 0.0146067 -> 0.014607). The difference is 2 parts in 1e5 and physically irrelevant, but a filter on D_over_t == 15 returns nothing, so the level is carried separately rather than rounded in... |
| 15 | `R` | m | design axis | **85, 115, 140; 250 in block A.** stinger radius to the roller centreline |
| 16 | `tension_mt` | MT | design axis | **100, 200; 100 in block A.** lay tension; two levels, both within normal S-lay practice |
| 17 | `spacing` | m | setting | **9.** roller spacing, held at the EA-SB value |
| 18 | `P_window_OD` | D | setting | the same half-width in diameters. It still varies by section because the 9 m spacing is a fixed LENGTH -- 43.6 D at 8 in against 15.6 D at 24 in for a 5 D body. The fixed 10 D second window that used to carry the other view was dropped 16 Oct 2026 (item 36) |
| 19 | `P_window_m` | m | setting | how far from the component centre the pipeline peak is hunted: L_body/2 + one roller spacing (9 m) each side, so the component plus 9 m beyond each of its ends. RULED 16 Oct 2026 (item 35), replacing footprint/2 + spacing -- the footprint varies with radius and section INDEPENDENTLY of the component, so the old window put a stinger effect inside a component target. The over-2% stop reads this s... |
| 20 | `EI_comp_by_EI_pipe` | - | DESIGN AXIS | **S1 1,2,3,4,6; S2 5,10,20; S3 1,2,4,8.** body bending stiffness over the pipe. The body carries the PIPELINE section, so I is the pipe's and the ratio is carried entirely by E: E_body = EI_ratio x 210 GPa. Stand-in moduli, not steels |
| 21 | `E_body` | Pa | design axis | **210 to 4200 GPa.** EI_ratio x 210 GPa, derived |
| 22 | `L_body_OD` | D | DESIGN AXIS | **S1 1, 2.5, 5; S2 2, 4; S3 10, 20, 30, 40 D.** the COMPONENT: the stiffened span, the thing with a modulus. Independent of L1 -- two earlier readings tied them together (L_body = L1 + 2 L2, then L_body = L1) and both are withdrawn |
| 23 | `L_body` | m | design axis | L_body_OD x OD |
| 24 | `L1_OD` | D | derived axis | **L_body + 0, 4 or 8 D.** the SHROUD bottom flat: the thing a roller bears on. >= L_body and CENTRED on it, because simple.spec gives both halves one centre_x by construction. Blank where there is no shroud |
| 25 | `L1` | m | derived axis | **L1_OD x OD; blank where there is no shroud.** the shroud flat in metres |
| 26 | `L1_excess_OD` | D | DESIGN AXIS | **0, 4, 8.** how much longer the flat is than the body. The axis exists because at excess > 0 the pipeline just outboard of the body is LIFTED but not stiffened, which is a different thing from pipeline that is neither. Blank where there is no shroud |
| 27 | `overhang_OD` | D | derived axis | **0, 2, 4.** L1_excess / 2: how far the lifted flat runs past EACH body end, the shroud being centred on the body |
| 28 | `lift_OD` | D | derived axis | **0, 0.25, 0.5, 1, 1.5, 2, 2.5 D.** how far the shroud holds the pipe off the roller arc, V - 0.5 D. RULING 2: V = 0.5 D lifts nothing, so those rows carry NO shroud (has_shroud = 0) rather than a flush one -- a flush shroud would own the contact while doing nothing, and since item 29 / L135 owning contact decides the load path |
| 29 | `V` | m | design axis | **blank where there is no shroud.** pipe CENTRELINE down to the shroud bottom flat, which is how GD-SH and the fixture define it. NOT the clearance under the pipe |
| 30 | `V_OD` | D | DESIGN AXIS | **S1 0.75; S2 1.5, 3; S3 1, 2, 2.5; blank at 0.5.** the given "Depth", in diameters. The specified 0.5 D level is carried as has_shroud = 0, not as V = 0.5 |
| 31 | `L2_OD` | D | derived axis | **V and 2 V; blank where there is no shroud.** taper length each side. Swept as a multiple of the DEPTH, not of the diameter, so the ramp angle is held across each set |
| 32 | `L2_over_V` | - | design axis | **1, 2; blank where there is no shroud.** which of the two taper levels this row is; L2 = L2_over_V x V |
| 33 | `has_shroud` | - | flag | **0, 1.** 0 where V = 0.5 D: a body alone, no GD-SH. 31 of the 481 components. It is also what collapses 155 specified rows -- with no shroud, L1 and L2 both name nothing, so the three L1 levels and two L2 levels are ONE component specified six times |
| 34 | `footprint_OD` | D | derived axis | **1 to 58 D.** WHAT THE ROLLER SEES: L1 + 2 L2 with a shroud, the bare body without one. The sweep step is sized against this, not against the body -- so decoupling L1 made most of the design CHEAPER, a longer flat being a longer footprint to step across |
| 35 | `travel_OD` | D | setting | **5.** sweep travel in diameters plus the component length |
| 36 | `step_OD` | D | setting | **1.** sweep advance in diameters. RULED 16 Oct 2026 (item 40) as a flat 1 x OD, replacing min(2, footprint/4) which sized the schedule off the stinger rather than off the pipe. At the ruled mesh an element away from the component is 2 x OD, so 1 x OD is half an element -- critical_shifts measures a whole element missing the envelope by 16% and half an element landing within 3% |
| 37 | `target_len_m` | m | setting | **2 x OD.** element length away from the component -- the ruled density, unchanged |
| 38 | `target_len_comp_m` | m | setting | **min(2 x OD, L_body/2).** element length ON THE COMPONENT, through a MeshWindow on build_model (item 30). RULED 16 Oct 2026: minimum two elements on the body, maximum element 2 x OD. The earlier L_body/8 target is withdrawn -- it put 0.125 x OD (27.4 mm on a 219 mm pipe) on a 1 D body, and S1 measured the equilibrium residual degrading 176x as the mesh refined plus 74 of 96 refusals on those b... |
| 39 | `mesh_rule` | - | setting | **component min(2 x OD, L_body/2); 2 x OD elsewhere.** LOCAL, not global. The same resolution target applied globally took the 8 in model from 238 elements to 1876 and cost 150 of the first design's 243 core-hours; locally it costs at most 7%, measured under the withdrawn L_body/8 window and so an upper bound on the ruled one |
| 40 | `material` | - | setting | **j2.** the PIPE is j2; the body is elastic by construction and cannot yield |
| 41 | `curvature` | 1/m | feature | 1/R |
| 42 | `eps_yield_pct` | % | feature | yield strain of the material in force |
| 43 | `bend_over_yield` | - | feature | pure-bend strain over yield |
| 44 | `axial_over_yield` | - | feature | tension alone against yield |
| 45 | `peak_strain_pct` | % | TARGET | **max(C_strain_pct, P_strain_pct).** the worse of the two regions, kept so this dataset is comparable with the plain-pipe one |
| 46 | `contact_lift_max` | m | TARGET | the largest lift on a STRUCTURE-owned contact target. ContactTarget.lift is a signed geometric offset in the y-down frame, not "the lift": on plain pipe every target reads -0.09365 m on an 8 in section, so a max over all targets reports the pipe own wall and a zero-lift case looks lifted |
| 47 | `react_SR2_kN` | kN | TARGET | roller reaction at SR2, the station the component is swept over, at the position of the worst strain. SR2 and not SR1 because that is the station this study is about |
| 48 | `equil_resid_frac` | - | evidence | vertical equilibrium residual at the position the targets come from, /slots + anchor + applied/ / /applied/, measured at EVERY position against that position OWN problem -- which sweep.run now carries. A re-posed problem is not equivalent: it gave residuals up to 4.32 where solved pairs balance to 1e-5 |
| 49 | `equil_tol` | - | evidence | the tolerance applied, 1e-2. Not tuned: the disqualified position is some 4000x the worst one kept, so anything from 1e-4 to 1e-1 selects the same position |
| 50 | `n_unbalanced` | - | evidence | how many converged positions were DISQUALIFIED from the envelope for missing vertical equilibrium beyond equil_tol. Normally 1: position 0 at shift 0 is the unrelaxed start state and misses by 14 to 41%, on every section, with seeded False -- an unresolved contact set, not a solved state. A dataset that excluded positions without saying how many would be quietly reporting a different quantity |
| 51 | `equil_resid_max` | - | evidence | the worst residual among the positions that were KEPT. A row whose reported envelope balances can still contain a position that does not, and a single residual at the envelope hides it |
| 52 | `status` | - | evidence | **ok, partial N/M, "Overstrained, >2%", failed.** FOUR values and they are not degrees of the same thing. ok = swept its whole travel. partial = fewer positions than planned. "Overstrained, >2%" = the pipe passed 2% inside the window and the sweep was STOPPED on purpose, so the peak is a LOWER BOUND and not the maximum (item 37). failed = could not be solved, which is a defect or a state outsid... |
| 53 | `error` | - | evidence | why, in words |
| 54 | `n_positions` | - | evidence | positions the passage was sized for |
| 55 | `n_converged` | - | evidence | positions that converged |
| 56 | `complete` | - | evidence | did it sweep its whole travel; a truncated envelope is a different quantity (L101) |
| 57 | `elem_over_OD` | - | evidence | mesh element over pipe OD |
| 58 | `seconds` | s | evidence | solve time |
| 59 | `comp_peak_strain_pct` | % | TARGET | **envelope over the whole passage.** peak /strain/ on the component body (body-owned elements), maximum over every sweep position. Magnitude, not signed |
| 60 | `comp_peak_strain_x_OD` | D | TARGET | **signed.** WHERE that peak strain is. ILS-local x in DIAMETERS from the component centre, positive toward the VESSEL -- the same sense as centre_x and body_extent, so the plotter and this column agree. Signed, which is why no separate "which end" column is needed |
| 61 | `comp_peak_moment_kNm` | kN.m | TARGET | **envelope over the whole passage.** peak /moment/ on the component body (body-owned elements), maximum over every sweep position. Its OWN maximum -- not the moment at the strain peak, which is not recorded: past yield the M-kappa curve flattens and the two are not co-located, and the located peaks are what carry that |
| 62 | `comp_peak_moment_x_OD` | D | TARGET | **signed.** WHERE that peak moment is. ILS-local x in DIAMETERS from the component centre, positive toward the VESSEL -- the same sense as centre_x and body_extent, so the plotter and this column agree. Signed, which is why no separate "which end" column is needed |
| 63 | `comp_strain_moment_gap_OD` | D | derived target | **signed difference.** C_strain_x_OD - C_moment_x_OD: how far apart the two peaks sit on the component body. Derivable from the two columns, carried because it is the thing being asked of the surrogate |
| 64 | `comp_n_elems` | - | evidence | how many owner-filtered elements the peak was taken over. A peak over one or two elements has nowhere to be located -- it reports an element centre whatever the field does -- and at the ruled density a body of any length to 10 D has two, which is why the mesh rule targets eight |
| 65 | `pipe_peak_strain_pct` | % | TARGET | **envelope over the whole passage.** peak /strain/ on the pipeline (pipe-owned elements), maximum over every sweep position. Magnitude, not signed |
| 66 | `pipe_peak_strain_x_OD` | D | TARGET | **signed.** WHERE that peak strain is. ILS-local x in DIAMETERS from the component centre, positive toward the VESSEL -- the same sense as centre_x and body_extent, so the plotter and this column agree. Signed, which is why no separate "which end" column is needed |
| 67 | `pipe_peak_moment_kNm` | kN.m | TARGET | **envelope over the whole passage.** peak /moment/ on the pipeline (pipe-owned elements), maximum over every sweep position. Its OWN maximum -- not the moment at the strain peak, which is not recorded: past yield the M-kappa curve flattens and the two are not co-located, and the located peaks are what carry that |
| 68 | `pipe_peak_moment_x_OD` | D | TARGET | **signed.** WHERE that peak moment is. ILS-local x in DIAMETERS from the component centre, positive toward the VESSEL -- the same sense as centre_x and body_extent, so the plotter and this column agree. Signed, which is why no separate "which end" column is needed |
| 69 | `pipe_strain_moment_gap_OD` | D | derived target | **signed difference.** P_strain_x_OD - P_moment_x_OD: how far apart the two peaks sit on the pipeline. Derivable from the two columns, carried because it is the thing being asked of the surrogate |
| 70 | `peak_strain_on` | - | TARGET | **C, P.** which region the overall peak strain is on. On every reduction measured so far it is the PIPELINE, outboard of the body, which is the thing a designer needs to be told |

## Columns that were dropped, and how to get them back

These were removed on 16 Oct 2026 because each is arithmetic on columns that remain. The formulas are kept here so the knowledge was not dropped with them.

| column | formula | what it meant |
|---|---|---|
| `eps_pure_bend_pct` | `OD / (2 R), x 100` | strain from following the stinger arc alone, no rollers |
| `pitch_angle` | `spacing / R` | angle subtended by one roller bay, radians |
| `theta_stinger` | `4 x spacing / R` | angle over the four stations the scene builds, radians |
| `sag_over_OD` | `w x spacing^4 / (384 x EI_pipe x OD)` | roller-to-roller sag in diameters; w is pipe weight per metre |
| `lift_over_sag` | `lift_OD / sag_over_OD` | is the shroud lift a perturbation on the sag or does it dominate |
| `span_over_footprint` | `L_body_OD / footprint_OD` | how much of what the roller touches is stiffened |
| `EI_pipe` | `E_steel x pi x (OD^4 - ID^4) / 64` | the pipe's own bending stiffness; the RATIO is EI_comp_by_EI_pipe |
