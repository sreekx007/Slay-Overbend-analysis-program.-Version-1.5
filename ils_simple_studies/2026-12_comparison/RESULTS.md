# ILS-SIMPLE against the actual component -- results, 15 Dec 2026

**60 of 60 pairs ran, all `ok`** (both sides swept their full travel). Raw
rows: `runs/compare_runs.shard[0-3].jsonl`. Driver:
`tools/compare_ils_simple.py`. Plan and settings: `ANALYSIS_PLAN.md`.

NOT VALIDATION. Both sides are this program's own models; the comparison
measures the reduction, not the physics.

Metrics, the same on both sides of every pair:
* **strain** -- peak strain on the whole pipeline line over the passage;
* **moment** -- peak moment on the pipeline just OUTSIDE the stiffened span
  (the connector span for EA-ST / EA-SB, the thick body for GD-TP), as
  ruled after the trial showed the whole-line moment was not like for like.

Delta = stand-in against actual. Lay A = R 85 m / 100 MT, B = R 115 m /
200 MT, C = R 140 m / 100 MT.

## Summary by family

| family | strain, mean | strain, range | strain within 5% | moment, mean | moment, range | moment within 5% |
|---|---|---|---|---|---|---|
| GD-TP | -0.8% | -4.9 .. +9.4% | 14/15 | -0.3% | -1.4 .. +0.7% | 15/15 |
| GD-TP + GD-SH | -0.3% | -1.2 .. +0.6% | **15/15** | -0.0% | -0.1 .. +0.1% | 15/15 |
| EA-ST | -2.4% | -21.1 .. +8.8% | 10/15 | -0.4% | -3.1 .. +1.2% | 15/15 |
| EA-SB | **-18.0%** | -36.5 .. +0.6% | **6/15** | -2.5% | -5.6 .. +0.1% | 14/15 |

**Moment is reproduced in every family** -- 59 of 60 within 5%, and the
one miss is -5.6%. **Strain is where the families separate.** The peak
strain sits at the same location on both sides in 57 of 60 pairs.

## GD-TP

14 of 15 within 5%. The one outlier is **TP5-A, +9.4%** -- the 40 D body
at R 85 m, which is B4 again and reproduces it to the digit. The same 40 D
body is +1.0% at lay B and -1.9% at lay C, so the outlier is the long body
at the TIGHTEST radius, not the long body as such.

## GD-TP + GD-SH

The best family: all 15 within 1.2% on strain and 0.1% on moment. With the
shroud taking the roller contact, the thick body's end step is no longer
what the roller sees, and the stand-in -- which has no step -- loses
nothing by lacking one. This is the first test of `simplify_in_shroud`.

## EA-ST

10 of 15 within 5%. The misses follow the LAY, not the geometry:

| | lay A | lay B | lay C |
|---|---|---|---|
| ST1 (5 D span) | **+8.8%** | +3.8% | -2.5% |
| ST2, ST3 (10 D) | +3.0% | -1.7%, -1.8% | **-5.9%** |
| ST4, ST5 (20 D) | +3.0%, +3.4% | -1.4%, -0.8% | **-21.1%, -19.9%** |

At lay C -- the GENTLEST radius, 140 m -- the stand-in under-predicts, and
the longer the connector span the worse. The strain there is low (0.5 to
0.7%), so a -20% is about 0.13% absolute, but it is systematic: every C
case is low and the error grows with span. Not diagnosed.

## EA-SB

6 of 15 within 5%, mean -18%. The split is by GEOMETRY and it is sharp:

| geometry | connectors `P_c1` | base `P_l1` | strain, A / B / C |
|---|---|---|---|
| SB2 | 10 D | 10 D | -1.7 / -1.4 / +0.6% |
| SB4 | 16 D | 16 D | -3.9 / -1.5 / +0.5% |
| SB1 | 5 D | 10 D | -33.1 / -36.5 / -29.6% |
| SB3 | 10 D | 15 D | -30.4 / -30.3 / -26.8% |
| SB5 | 5 D | 20 D | -23.2 / -28.7 / -23.6% |

**The stand-in works when the connectors are at the ends of the base
(`P_c1 = P_l1`) and fails, by 23 to 37%, whenever the base runs past the
connectors.** That is the load-path mechanism the 15 Oct study named: the
real roller loads the base, and base that overhangs the connectors
cantilevers that load into the pipe at the two connector points; the
stand-in spreads it continuously instead. Where there is no overhang,
there is nothing for the stand-in to miss.

SB5 is also the one geometry where the two sides disagree on WHERE the
peak is: +3.5 D on the actual, -9.4 D on the stand-in.

## What this means for using ILS-SIMPLE as a surrogate basis

| family | verdict |
|---|---|
| GD-TP + GD-SH | stands in, everywhere tested |
| GD-TP | stands in; one long-body, tight-radius case at +9.4% |
| EA-ST | stands in at R 85-115 m; under-predicts at R 140 m, by up to 21% on long spans |
| EA-SB | stands in **only** when `P_c1 = P_l1`; otherwise under-predicts by 23-37% |

Cost: 60 pairs, about 25 minutes on four cores.
