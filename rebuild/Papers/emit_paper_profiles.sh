#!/bin/sh
# emit_paper_profiles.sh -- the GENERATOR half of every deformed figure in
# the paper (G13). It solves six published benchmark passages and writes each
# one down as a profile artifact; it draws nothing. `make_figures.py` draws
# them afterwards without importing `slay` at all, so a figure in the paper
# can be pointed back at the exact artifact it came from.
#
# Every dimension below is the published case's own, taken from the runner
# that validated it rather than retyped from the paper:
#
#   short / long thick pipe   docs ledger TABLE XXIII-XXIV; pipe wall is
#                             21 mm, so t_ratio = t_component / 21 mm
#   shroud low / high offset  TABLE XXXI configuration A (L1 10 D, L2 2.5 D)
#   EA-ST F2 Case 1           tools/study_f2.py  CASES['Case 1']
#   EA-SB F2 Case 2           tools/study_easb_cases.py  CASES['F2 Case 2']
#
# D = 0.4064 m (16 in). Dimensions given to emit_profile are METRES except
# t_ratio, kT and kB_ratio, which are dimensionless.
set -e
cd "$(dirname "$0")/../.."
OUT=rebuild/Papers/data/profiles
mkdir -p "$OUT"
E="python3 tools/emit_profile.py --out $OUT --samples 1500"

echo "--- 1/6 short thick pipe: TABLE XXIII R=70, L=2.5 D, t=65 mm"
$E --archetype ILS-TP --R 70 --tension 100 --L-OD 2.5  --t-ratio 3.0952 \
   --case-id fig10_thick_short

echo "--- 2/6 long thick pipe: TABLE XXIV R=85, L=40 D, t=53 mm"
$E --archetype ILS-TP --R 85 --tension 100 --L-OD 40.0 --t-ratio 2.5238 \
   --case-id fig11_thick_long

echo "--- 3/6 shroud, shallow offset: TABLE XXXI config A, V = 0.75 D"
$E --archetype ILS-SH --R 85 --tension 100 --V 0.3048 --L1 4.064 --L2 1.016 \
   --case-id fig13a_shroud_V075

echo "--- 4/6 shroud, deep offset: TABLE XXXI config A, V = 3.00 D"
$E --archetype ILS-SH --R 85 --tension 100 --V 1.2192 --L1 4.064 --L2 1.016 \
   --case-id fig13b_shroud_V300

echo "--- 5/6 EA-ST F2 Case 1: P_c1 = 10 D, kT = 2.22"
$E --archetype ILS-EAST --R 85 --tension 100 --system F2 --P-c1 4.064 \
   --kT 2.22 --case-id fig14_east_f2c1

echo "--- 6/6 EA-SB F2 Case 2: P_l1 = 10 D, P_l2 = 2.5 D, P_v = 2 D, kB = 3.1"
$E --archetype ILS-EASB --R 85 --tension 100 --system F2 --P-l1 4.064 \
   --P-l2 1.016 --P-v 0.8128 --kB-ratio 3.1 --case-id fig15_easb_f2c2

echo "=== six profile artifacts written to $OUT ==="
