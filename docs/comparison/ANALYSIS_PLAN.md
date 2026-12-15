# ILS-SIMPLE against the actual component -- analysis plan

**Status: PLANNED, nothing run.** 60 cases, listed in
[`COMPARISON_CASES_PROPOSED.csv`](COMPARISON_CASES_PROPOSED.csv).

## Scope, as ruled

| | |
|---|---|
| Families | GD-TP, GD-TP + GD-SH, EA-ST, EA-SB |
| Cases | 15 per family -- 5 geometries x 3 lay states |
| Pipe | 406.4 x 21 mm (16 in) only |
| Lay states | A: R 85 m, 100 MT / B: R 115 m, 200 MT / C: R 140 m, 100 MT; spacing 9 m |
| Connection | F2 on all 30 EA cases; none on GD-TP or GD-TP + GD-SH |
| EA-ST `L_top` | `P_c1` + 12 D |
| TP5 | kept at 40 D (16.3 m), beyond the dataset's 12.2 m body cap, because it is the known outlier |
| Lift | capped at V = 2 D |

Every case is run TWICE: the actual component, and its ILS-SIMPLE stand-in
built from that component's measured equivalent.

## How the stiffness equivalence is obtained, per family

Checked on the four archetypes in `rebuild/fixtures/standard_ils_layouts.json`
before planning anything.

| family | stiffness | lift (V, L1, L2) | body length | status |
|---|---|---|---|---|
| GD-TP | read off the section: `E = E_steel x I_comp / I_pipe` (`simplify.equivalent`) | the body's own contact surface, `OD_comp/2` | the body's span | **ready** -- reduces cleanly |
| GD-TP + GD-SH | the GD-TP body's section, as above | the SHROUD's contact profile (`simplify.contact_profile`) | the body's span; shroud sized independently | **ready** -- `simplify.simplify_in_shroud`, 15 Dec 2026 |
| EA-ST | MEASURED by `tools/stiffness_rig.py`: pure bending between the two connector nodes, `EI = M L / dtheta` | none -- a top structure leaves the roller on the plain pipe, so no shroud | the connector span `P_c1` | **ready** -- `rig.measure` takes any built ILS |
| EA-SB | measured by the rig, as EA-ST | the base's contact profile, `footprint()` | the connector span `P_c1` | **ready** -- already run on the three F2 cases |

### GD-TP + GD-SH -- the rule, written 15 Dec 2026

`simplify.equivalent` refuses the ILS-SHTP fixture because it assumes the
body carrying the stiffness also carries the roller contact. In this
layout they are two components, so `simplify.simplify_in_shroud` takes
each from the one that has it:

* **stiffness** from the GD-TP body's section -- identical to the bare
  GD-TP reduction (a test pins E_equiv and the axial error to it);
* **lift** from the contact profile, flat plus tapers -- the same routine
  the EA-SB reduction uses, moved into `simplify.contact_profile` so the
  two cannot measure a shroud differently;
* **body length** from the body's span; the shroud keeps its own length.

It REFUSES, by name, what GD-Simple cannot represent: a body that sticks
out of or below the shroud (the roller would see a step), and a shroud
not centred on the body (GD-Simple has one centre for both).

All five table geometries reduce, and come back as specified:

| | EI/EIp | E_equiv | EA error | L_body | V | L1 | L2 |
|---|---|---|---|---|---|---|---|
| SH1 | 3.248 | 682 GPa | +18.8% | 2.49 D | 1.00 D | 10.00 D | 2.50 D |
| SH2 | 1.664 | 349 GPa | +6.2% | 5.00 D | 0.75 D | 5.00 D | 0.75 D |
| SH3 | 3.248 | 682 GPa | +18.8% | 9.99 D | 1.50 D | 14.00 D | 1.50 D |
| SH4 | 4.366 | 917 GPa | +26.6% | 5.00 D | 2.00 D | 13.00 D | 2.00 D |
| SH5 | 3.248 | 682 GPa | +18.8% | 19.99 D | 1.00 D | 27.99 D | 1.00 D |

The moduli match the 8 Oct GD-TP study for the same walls. The small
shortfalls in length are the sampling grid, not the reduction.

### Known limits of each equivalence, carried into the results

* **GD-TP axial stiffness is wrong by construction.** Matching EI with one
  modulus on the pipe section leaves EA off by +6% (32 mm wall), +19%
  (53 mm) and +27% (65 mm). Reported, not corrected. The overbend is
  bending-controlled, which is why EI is the one matched.
* **The GD-TP step is not reproduced.** The actual body steps up in section
  at each end; the stand-in has no junction.
* **The rig measures bending only**, gravity off, no tension. It must run
  with `polar=False, n_fibres=20`: the default polar quadrature reads a
  plain pipe 0.30% low.
* **EA-SB's load path cannot be reproduced.** The real frame reaches the
  pipe at two connectors; the stand-in's shroud transfers load along its
  whole length. On the three F2 cases this gave -33.1%, -1.7%, -30.3%. The
  study will measure how that spreads across 15 cases; it will not fix it.

## Run settings

* Step 1 x OD, mesh 2 x OD on both sides of every pair -- the same as every
  earlier comparison, so the new results tie back to them.
* **The over-2% stop is OFF.** A stopped sweep records a lower bound, and a
  comparison needs the true peak on both sides.
* Compared: peak strain and peak moment, peak against peak, plus where each
  peak sits from the component centre.
* The actual component's own reporting regions differ by family (X1-X5 for
  a stepped body, X_c / X_i / X_e for EA); the comparison is on the overall
  peak so that no region choice is made.

## Before the run

1. ~~Write and test the GD-TP + GD-SH reduction rule.~~ Done.
2. A driver that builds each geometry from the table, reduces it, and runs
   the pair -- the existing tools hard-code the published cases.
3. One trial case per family, to measure cost and confirm each path.
4. Re-establish the baseline: the 8 Oct GD-TP and EA-ST results and the
   9 Oct EA-SB sweeps predate item 29 and have not been re-run.

## Not validation

Both sides of every pair are this program's own models. No published study
defines a GD-Simple, so the comparison measures the reduction, not the
physics.
