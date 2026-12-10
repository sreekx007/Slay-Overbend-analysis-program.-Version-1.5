# frame3d — linear elastic 3D frame analysis · specification

**Status:** v1 specification · F0 skeleton built · 10 Dec 2026
**Package:** `frame3d/` (repo root) · **Registry:** `frame3d/_layers.py`
**Gate:** `tools/run_checks.sh`

---

## 1. Purpose and scope

frame3d analyses 3D frames built from beam elements: linear elastic, small
displacement, static. Its output is what a structural engineer reads:
displacements, reactions, member force diagrams, and the stress field over
the **real cross section** of any member at any station. Those stresses are
shown as contours on a 3D model whose members are extruded with their true
section shape.

It is a **separate program** from the slay overbend code in this repository.
It shares the repository, the pinned numpy/scipy, the check gate and the
layer discipline. It shares no code (section 3.2).

### 1.1 In scope for v1

| Area | v1 |
|---|---|
| Element | Two-node Timoshenko frame element, 12 DOF; Euler-Bernoulli as the Φ = 0 case |
| Analysis | Linear static; any number of load cases; linear combinations |
| Sections | Library shapes plus custom polygon with holes; properties by 2D section FE (sectionproperties) |
| Model features | Member end releases, rigid end offsets, roll angle / reference vector, supports with fixity, springs and prescribed displacement |
| Loads | Nodal forces and moments; member point loads; uniform and linearly varying full-span distributed loads (local or global direction); self-weight |
| Post | End forces; N, Vy, Vz, T, My, Mz diagrams; deflected shape; section σx, τ and von Mises at any station; equilibrium check |
| 3D viewer | PyVista + Qt: extruded true sections, deformed shape, force diagrams, stress contours; static HTML export for phone viewing |
| 2D viewer | Option A: PyVista 2×2 — plan, front elevation, side elevation, isometric |
| Report sheets | Option B: matplotlib — three projected views per sheet, PNG and PDF |
| IO | YAML model file in; `.npz` + `.json` results out; CLI |

### 1.2 Out of scope for v1, reserved for v2 or later

| Item | Where it would go | Consequence of deferring it (section 5.5) |
|---|---|---|
| Warping torsion (7th DOF, bimoment) | `element`, `post` | Open sections under torsion: stiffness too low, warping normal stress missing |
| Shear-centre eccentricity | `element` | Channels and angles: torsion caused by transverse load not shown |
| Linear buckling (K_g), modal (M) | `solve` | none for static results |
| Geometric or material nonlinearity | — | not planned; frame3d is elastic by definition |
| Plotly interactive sheets (option C) | `viz` | Phone viewing is HTML export only in v1 |
| trame web app | `viz`, `entry` | Phone viewing is static in v1: no picking, no re-run |
| Partial-span distributed loads, thermal loads | `element` | Must be modelled with extra nodes or equivalent nodal loads |

---

## 2. Decisions register

D1–D9 were agreed in the planning discussion that produced this spec.
D10–D13 are **proposed here** and are open for review before the card that
first implements each one starts.

| # | Decision | Status | Reason |
|---|---|---|---|
| D1 | Python; numpy and scipy at the versions pinned in the root `requirements.txt` | agreed | Same interpreter as the rest of the repo; one numpy version for both programs |
| D2 | New `frame3d/` package in this repo, independent of slay | agreed | Shared gate and discipline, no shared code |
| D3 | Desktop viewer: PyVista + Qt (`pyvistaqt`) | agreed | Pure Python, VTK contouring, picking, clipping |
| D4 | Timoshenko 12-DOF element; EB = Φ → 0; warping deferred | agreed | One element covers both theories (section 6.1) |
| D5 | v1 is linear static; buckling and modal in v2 | agreed | Validates the stiffness path before anything is built on it |
| D6 | Own solver; sectionproperties for sections; OpenSeesPy for validation only | agreed | The element must be fully understood; the section FE is a separate, well-tested problem |
| D7 | 2D viewer option A: PyVista 2×2 | agreed | Reuses the 3D scene; no second renderer |
| D8 | Report sheets option B: matplotlib | agreed | Already pinned; vector PDF output |
| D9 | Phone viewing in v1 by static HTML export; trame in v2 | agreed | Zero infrastructure for v1 |
| D10 | Boundary conditions by partition, not penalty | proposed | Reactions exact; no penalty-size tuning; prescribed displacements exact |
| D11 | The element works in the section's **principal** axes; user-facing local axes are the section's geometric axes | proposed | Uncoupled bending for angles and other asymmetric sections, with the user's orientation untouched (section 4.3) |
| D12 | Section stress by superposing six precomputed unit-resultant fields | proposed | One section FE solve per section, not per station per case (section 8.2) |
| D13 | Results as `.npz` arrays + `.json` manifest | proposed | No new dependency (h5py); diffable manifest |

---

## 3. Architecture

### 3.1 Layers

    data → section → model → element → assemble → solve → post → viz → entry

| # | Layer | Owns | Third-party first allowed |
|---|---|---|---|
| 0 | `data` | Units, materials, input schema | — |
| 1 | `section` | Section library, properties, section mesh | sectionproperties, shapely |
| 2 | `model` | Nodes, members, local axes, releases, offsets, supports, loads, cases, combinations | — |
| 3 | `element` | 12×12 stiffness, transformation, condensation, rigid links, FEFs | — |
| 4 | `assemble` | DOF numbering, sparse K and F, springs, BC partition | — |
| 5 | `solve` | Factorise, back-substitute, reactions, combinations, mechanism detection | — |
| 6 | `post` | End forces, station diagrams, deflected shape, section stress, equilibrium check | — |
| 7 | `viz` | 3D viewer, 2×2 viewer, report sheets, section panel, HTML export | pyvista, pyvistaqt, vtk, Qt, trame, matplotlib |
| 8 | `entry` | YAML reader, results file, CLI | — |

Each layer's `__init__.py` states its contract: what it owns, what it does
not own, its frame, and whether it may run a workflow.

### 3.2 The three linter rules

`tools/check_layers.py` reads imports statically (it never imports the code
it checks) and enforces, for frame3d:

1. **Layer order.** A module in layer *n* may import from layer *m* only
   where *m* ≤ *n*. Same rule as slay.
2. **Independence.** No frame3d module may import `slay`, `nlfea_v4`, the
   reference programs at the repo root, or the mirrored flat modules in
   `rebuild/` (`FORBIDDEN_ROOTS`). The 2D kernel is 3 DOF per node and
   frozen under G6; a dependency on it would tie a 3D elastic solver to a 2D
   nonlinear one, and to a freeze that has nothing to do with frame3d.
   Patterns may be copied by hand, with a comment naming the source;
   imports may not.
3. **Third-party confinement.** Each heavy package is allowed only at or
   above a named layer (`THIRD_PARTY_MIN_LAYER`). Consequence: everything up
   to and including `post` runs headless with numpy, scipy and
   sectionproperties only. A batch study or a CI run never pulls in VTK or
   Qt because a low-level module imported a plotting helper.

`frame3d/tests/test_skeleton.py` shows each rule failing on a planted
violation, and the rules passing legal imports. A linter that has only ever
seen a clean tree cannot be told apart from one that does nothing.

### 3.3 Data flow

    model.yaml ─entry→ data schema ─→ model.Model
    Model + section.Section ─element→ k_e, T_e, f_FEF per member
    ─assemble→ K_ff, K_fr, K_rf, K_rr, F_f, F_r per case
    ─solve→ U, R per case (and per combination by superposition)
    ─post→ end forces, station resultants, deflected shape, section stress
    ─viz→ 3D scene, 2×2 view, sheets          ─entry→ results/ on disk

`post` returns arrays only. If `viz` needs a number, `post` computes it;
`viz` never does arithmetic on structural quantities beyond scaling for
display.

---

## 4. Conventions

### 4.1 Units

SI throughout the core: N, m, Pa, kg, rad. Nothing below `viz` converts
units. Display units (kN, kN·m, MPa, mm) are a `viz` and `entry` setting and
are recorded in the results manifest. A model file states its units
explicitly in its header (section 4.5); v1 accepts `SI` only and refuses
anything else rather than guessing.

### 4.2 Global axes and member local axes

Global axes (X, Y, Z) are right-handed with **Z up**. Gravity is −Z.

Member local axes, for a member from node *i* to node *j*:

1. **x** = (X_j − X_i) / L, with L the length between the two nodes
   (between the offset points if rigid offsets are present, section 6.4).
2. A **reference vector** **v** lies in the local x–z plane. Default:
   global Z; global X if the member is within 1×10⁻⁶ rad of vertical. The
   user may give **v** per member. If |**x** × **v**| < 1×10⁻⁶ the model is
   rejected (the reference vector is parallel to the member).
3. **y** = normalise(**v** × **x**); **z** = **x** × **y**.
4. Optional **roll angle** β about **x**, positive by the right-hand rule:
   **y** ← cos β **y** + sin β **z**; **z** ← −sin β **y** + cos β **z**.

Check: horizontal member along +X, default **v** = Z → **y** = Z × X = +Y,
**z** = X × Y = +Z. A beam's section "up" is global up, and an I-section
drawn web-vertical bends about local y under gravity (strong axis).

This is the OpenSees `vecxz` convention. That is intended: the OpenSeesPy
cross-check (V12) then needs no axis translation.

### 4.3 Section axes, principal axes (D11)

A section is defined in its own plane coordinates (x_s, y_s). These map to
member local axes as

    x_s → y      y_s → z      (x_s × y_s) → x

so the mapping is right-handed and moments map one-to-one:
M_xx,s = M_y, M_yy,s = M_z, M_zz,s = T.

For a section whose geometric axes are not principal (angles, Z sections,
custom shapes), I_yz ≠ 0. **D11:** the element always works in principal
axes. The section layer reports the principal angle α_p. The element rotates
its local frame by α_p about x, builds an uncoupled stiffness there, and
transforms back. End forces, diagrams and stresses are **reported in the
user's geometric local axes**, so the orientation the user gave is the one
the results are expressed in. For doubly symmetric sections α_p = 0 and
nothing happens.

### 4.4 DOF order and signs

**DOF order** per node: (u_x, u_y, u_z, θ_x, θ_y, θ_z). Per element, node
*i* then node *j*, giving indices 0–11.

**End forces** f (element frame) act **on the element** at its ends, positive
along positive local axes. This is the vector k·u produces.

**Internal forces** at a station x are the resultants that the part of the
member beyond x exerts on the part before x, acting on the cut face whose
outward normal is +x:

    S(x) = −( f_i + ∫₀ˣ q dξ )                       (N, Vy, Vz)
    M(x) = −( m_i + r_i × f_i + ∫₀ˣ r(ξ) × q(ξ) dξ )  (T, My, Mz)

with r measured from the cut point. Under this convention:

* N > 0 is **tension**.
* Normal stress from bending is σ_x = N/A − M_z·y/I_z + M_y·z/I_y (principal
  axes). Check for M_y > 0 on the +x face: a +x force at +z gives a moment
  of z·F about +y, so +z fibres are in tension. Check for M_z > 0: a +x
  force at +y gives −y·F about z, so +M_z needs compression at +y.

V9 pins sectionproperties' sign conventions against these two formulas
before any stress is plotted (open item O1).

### 4.5 Model file

YAML, read by `entry`, parsed into `data` schema objects, then built into a
`model.Model`. Ids are strings, so `"B12"` and `"12"` are both valid and
never confused with list indices.

```yaml
frame3d: 1                    # schema version
units: SI                     # v1 accepts SI only
title: Two-bay portal, 3D

materials:
  S355: {E: 210.0e9, nu: 0.3, rho: 7850.0}

sections:
  UB406:  {shape: I, d: 0.4026, b: 0.1778, tf: 0.0109, tw: 0.0078, r: 0.0102}
  SHS200: {shape: RHS, d: 0.200, b: 0.200, t: 0.010, r_out: 0.015}

nodes:                        # id: [X, Y, Z]
  N1: [0.0, 0.0, 0.0]
  N2: [0.0, 0.0, 4.0]
  N3: [6.0, 0.0, 4.0]
  N4: [6.0, 0.0, 0.0]

members:
  C1: {i: N1, j: N2, section: SHS200, material: S355}
  B1: {i: N2, j: N3, section: UB406,  material: S355,
       ref: [0, 0, 1], roll_deg: 0.0,
       release_j: [ry, rz],              # pin at j about local y and z
       offset_i: [0.1, 0, 0]}            # rigid offset, global, m
  C2: {i: N4, j: N3, section: SHS200, material: S355}

supports:
  N1: {fix: [ux, uy, uz, rx, ry, rz]}
  N4: {fix: [ux, uy, uz], spring: {rz: 5.0e6}, prescribed: {uz: -0.005}}

load_cases:
  DL:
    self_weight: {g: [0, 0, -9.80665]}
  LL:
    member:
      - {member: B1, type: udl, dir: global_Z, w: -15.0e3}
      - {member: B1, type: point, dir: local_y, P: 10.0e3, a: 2.0}
    nodal:
      - {node: N2, F: [5.0e3, 0, 0], M: [0, 0, 0]}

combinations:
  ULS1: {DL: 1.35, LL: 1.5}

output:
  stations_per_member: 11     # plus every point-load position
```

The schema validates on load: unknown keys are errors (a misspelt
`relase_j` must not be silently ignored), references must resolve, and
lengths and stiffnesses must be positive.

---

## 5. Sections

### 5.1 Properties the element and post need

| Property | Symbol | Used by |
|---|---|---|
| Area | A | axial stiffness, self-weight |
| Second moments, principal | I_y, I_z | bending stiffness |
| Product moment, geometric | I_yz | principal angle α_p |
| St Venant torsion constant | J | torsional stiffness |
| Shear areas, principal | A_sy, A_sz | Φ_y, Φ_z |
| Warping constant | I_w | reported in v1; used in v2 |
| Centroid, shear centre | — | placement; eccentricity warning (5.5) |

All of these come from sectionproperties' 2D finite-element analysis of the
section. J and the shear areas are **never** taken from closed-form
approximations: the error in those depends on the shape, and the section FE
removes the question.

### 5.2 Library

| Shape key | Parameters | Notes |
|---|---|---|
| `I` | d, b, tf, tw, r | rolled I/H with root radius |
| `I_welded` | d, b_top, tf_top, b_bot, tf_bot, tw | plate-built, monosymmetric allowed |
| `C` | d, b, tf, tw, r | channel; shear centre offset (5.5) |
| `L` | d, b, t, r | angle; non-principal (D11) |
| `RHS` | d, b, t, r_out | includes SHS |
| `CHS` | D, t | includes pipe |
| `rect` | d, b | solid |
| `circle` | D | solid |
| `polygon` | outer: [[y, z], ...], holes: [[[y, z], ...], ...] | custom |

The section mesh size is a section-level setting with a default chosen at
F2 by convergence of J and A_s (VERIFY F2).

### 5.3 The section mesh is kept

The mesh built for the property analysis is stored with the section and
reused twice:

* by `post`, for stress recovery (section 8.2);
* by `viz`, whose extrusion outline is the **boundary node loop of that
  mesh**, so that the 3D stress contour sits exactly on nodes where stress
  was computed, with no interpolation from a different outline.

### 5.4 One `Section` object per section definition

Sections are analysed once per definition, not once per member. A model
with 400 members of 6 section types runs 6 section analyses.

### 5.5 What v1 does not represent, and when that matters

* **Warping (D4).** Torsion is St Venant only (GJ). For a closed section or
  a solid this is accurate. For an **open thin-walled section** (I, C, L)
  under significant torsion, warping restraint at supports adds torsional
  stiffness and a warping normal stress (from the bimoment) that v1 does not
  compute. The torsional rotation is then over-estimated and the normal
  stress **under**-estimated, the unconservative direction. v1 reports, per
  member, the ratio T/(M_y + M_z) at its worst station for open sections, so
  the user can see where this matters.
* **Shear-centre eccentricity.** The element axis is the centroid, and
  transverse loads are assumed to act through the shear centre. For a
  channel or an angle these points differ, and a real transverse load also
  twists the member. v1 flags members whose section has a shear-centre
  offset greater than 1% of its depth.

---

## 6. Element

### 6.1 Local stiffness (Timoshenko, D4)

DOF order (u₁ v₁ w₁ θx₁ θy₁ θz₁ u₂ v₂ w₂ θx₂ θy₂ θz₂), indices 0–11, in
principal local axes (section 4.3). Shear parameters:

    Φ_y = 12 E I_z / (G A_sy L²)      (bending in x–y, shear along y)
    Φ_z = 12 E I_y / (G A_sz L²)      (bending in x–z, shear along z)

Axial and torsion:

    K[0,0] = K[6,6] =  EA/L         K[0,6] = −EA/L
    K[3,3] = K[9,9] =  GJ/L         K[3,9] = −GJ/L

Bending in x–y (v, θz), with a = E I_z / (L³ (1 + Φ_y)):

    K[1,1]  =  12 a         K[1,5]  =  6L a       K[1,7]  = −12 a
    K[1,11] =  6L a         K[5,5]  = (4+Φ_y) L² a
    K[5,7]  = −6L a         K[5,11] = (2−Φ_y) L² a
    K[7,7]  =  12 a         K[7,11] = −6L a       K[11,11] = (4+Φ_y) L² a

Bending in x–z (w, θy), with b = E I_y / (L³ (1 + Φ_z)). The coupling
terms change sign, because a positive θ_y is a rotation **from z towards
x**, so dw/dx = −θ_y:

    K[2,2]  =  12 b         K[2,4]  = −6L b       K[2,8]  = −12 b
    K[2,10] = −6L b         K[4,4]  = (4+Φ_z) L² b
    K[4,8]  =  6L b         K[4,10] = (2−Φ_z) L² b
    K[8,8]  =  12 b         K[8,10] =  6L b       K[10,10] = (4+Φ_z) L² b

with K symmetric. At Φ = 0 this is the Euler-Bernoulli element **exactly**;
the EB option is this element with A_s → ∞, not a second element.

This element is exact for end-loaded prismatic members: it reproduces the
exact Timoshenko solution at the nodes for any number of elements, including
one. V2–V4 use that, so their tolerances are machine precision, not
discretisation error.

### 6.2 Transformation

Λ is the 3×3 matrix whose **rows** are the local unit vectors x, y, z
expressed in global coordinates (section 4.2, then rotated by α_p for D11).
T = blockdiag(Λ, Λ, Λ, Λ), u_local = T u_global and
k_global = Tᵀ k_local T.

### 6.3 End releases (static condensation)

The released DOFs c of one member are condensed out; r are the retained
DOFs:

    k*  = k_rr − k_rc k_cc⁻¹ k_cr
    f*  = f_r  − k_rc k_cc⁻¹ f_c          (fixed-end forces, 6.5)

and k* is put back into a 12×12 with zero rows and columns at c. A release
pattern that makes k_cc singular is a **mechanism** (for example, axial
release at both ends, or torsion release at both ends) and is rejected at
model validation with the member id. Released rotations are recovered after
the solve from u_c = −k_cc⁻¹ (k_cr u_r + f_c) so the deflected shape is
drawn correctly across a pin.

### 6.4 Rigid end offsets

An offset e (global vector, from the node to the flexible end) is a rigid
link. Displacement at the flexible end, from the node's displacement:

    [u_e]   [ I   −S(e) ] [u_n]
    [θ_e] = [ 0     I   ] [θ_n]        S(e) = skew matrix of e

so k_node = Rᵀ k_flex R with R = blockdiag(R_i, R_j). The flexible length L
and local axes are those of the segment between the two offset points.

### 6.5 Member loads and fixed-end forces

Loads in a global direction are resolved into local components before the
fixed-end forces are found. In v1, a distributed load is per unit
**member length** (not per unit projected length). A projected-load option
is an open item (O8).

Fixed-end forces are found by **work equivalence with the element's exact
shape functions**: f_FEF = −∫ Nᵀ q dx for a distributed load, and
−N(a)ᵀ P for a point load at a. For the Timoshenko element the shape
functions are the interdependent-interpolation (IIE) set, which are the
exact homogeneous solutions. By Betti's theorem the work-equivalent nodal
forces are therefore the **exact** fixed-end forces, including the shear
correction for point loads, and no separate table of FEF formulas is needed.
Distributed loads are integrated by Gauss-Legendre with enough points to be
exact for linearly varying q against cubic N (4 points).

### 6.6 Self-weight

A uniformly distributed load ρ A g per unit length in the direction of the
load case's gravity vector, resolved to local axes, through 6.5.

---

## 7. Assembly and solution

### 7.1 DOF numbering

Six DOFs per node, numbered node by node after optional reverse
Cuthill-McKee renumbering of the nodes (`scipy.sparse.csgraph`). The
renumbering is internal; every result is reported by node id.

### 7.2 Boundary conditions by partition (D10)

DOFs are split into free *f* and restrained *r*. Supports with spring
stiffness add to the diagonal of K and stay free. Prescribed displacements
U_r are known values (zero for a fixed DOF).

    K_ff U_f = F_f − K_fr U_r
    R       = K_rf U_f + K_rr U_r − F_r

Reactions are therefore exact to round-off. The 2D kernel adds a penalty to
the diagonal instead; frame3d deliberately does not, because the penalty
reaction is a product of a large number and a small one, and because the
choice of penalty size is a tuning parameter with no right answer.

### 7.3 Solve

K_ff is factorised once with `scipy.sparse.linalg.splu`, and every load case
is a back-substitution. A singular or near-singular K_ff (a mechanism, a
missing support, an unconnected node) is **detected and reported with the
DOFs involved**. The reported DOFs are the eigenvectors of K_ff's smallest
eigenvalues, mapped back to node ids and DOF names. A result is never
returned from a singular system.

### 7.4 Combinations

By linear superposition of the load-case displacement vectors:
U_comb = Σ γ_k U_k. Every post-processed quantity is linear in U and in the
loads, except von Mises. So end forces, diagrams and stress **components**
are superposed, and von Mises is computed from the superposed components.
It is never superposed itself.

---

## 8. Post-processing, viewers, results

### 8.1 Station diagrams

Stations are spaced evenly at `stations_per_member` (default 11), plus every
point-load position (taken on both sides, so the jump in V and the kink in M
are drawn). Resultants at each station come from the equilibrium of section
4.4, starting at the *i*-end forces and integrating the member loads. They
are **not** interpolated between end values, which is wrong under any
distributed load.

Deflected shape at stations: element shape functions in local axes, from the
end displacements and rotations, plus the particular solution for member
loads, so that a single-element beam under a UDL draws its true mid-span
deflection.

### 8.2 Section stress recovery (D12)

For each section, six unit-resultant stress fields are computed once with
sectionproperties, one each for N, V_y, V_z, T, M_y and M_z at unit value.
Each field holds σ_zz,s and the two in-plane shear components at every
section mesh node. Because the section analysis is linear, the stress at a
station is

    σ(node) = Σ_k R_k · σ̂_k(node)          k ∈ {N, Vy, Vz, T, My, Mz}

which is a 6-vector dot product per node instead of a section FE solve per
station per case. Then

    τ = sqrt(τ_zx² + τ_zy²)        σ_vm = sqrt(σ_x² + 3 τ²)

V10 checks the superposition against direct sectionproperties calls to
round-off.

### 8.3 Viewers

All in `viz`. Colour maps: a perceptually uniform sequential map for
magnitudes (von Mises, |τ|), and a diverging map centred on zero for signed
quantities (σ_x, N, M). Colour-bar units come from the display-unit setting.

**3D viewer (PyVista + Qt).**

* Modes: wireframe (centrelines); extruded (true section, built from the
  boundary loop of 5.3 at every station); deformed (auto scale so that the
  largest displacement is 5% of the model's bounding diagonal, editable).
* Overlays: node and member labels, supports, loads, force diagrams drawn in
  the member's local plane.
* Stress contour on the extruded surface: the chosen quantity at boundary
  nodes, at each station, linear along the member between stations.
* Pick a member, then a station, to open the **section panel**: a 2D
  contour over the full section mesh at that station, with the resultants
  listed.
* Static HTML export of the current scene (`plotter.export_html`) for phone
  viewing (D9). The file is self-contained and rotates and zooms on touch;
  it has no picking.

**2D viewer, option A (PyVista 2×2).** One `Plotter(shape=(2, 2))`, parallel
projection in all four views.

| Pane | View | Looking | Screen right | Screen up |
|---|---|---|---|---|
| top-left | Plan | −Z (from above) | +X | +Y |
| bottom-left | Front elevation | +Y (from −Y side) | +X | +Z |
| bottom-right | Side elevation | −X (from +X side) | +Y | +Z |
| top-right | Isometric | free | — | — |

Arranged so that plan sits above front and side sits beside front (a
third-angle layout). The three orthographic panes keep their camera
orientation locked. **Zoom** (parallel scale) is synchronised across all
three. **Pan** is synchronised along the shared global axis: X between plan
and front, Z between front and side, and Y between plan (vertical on
screen) and side (horizontal on screen). The isometric pane is free. PyVista's
`link_views` cannot do this, because it would share one camera across all
panes. The sync is a camera-modified observer with a re-entrancy guard
(open item O4).

**Slab filter**, per orthographic pane: a plane position and a half-thickness
(for example "elevation on grid A, Y = 0 ± 0.5 m"). Members that intersect
the slab are drawn normally; the rest are hidden or ghosted (a setting).
Without it, a 3D frame in elevation is members stacked on top of each other.

**Report sheets, option B (matplotlib).** A3 landscape. Plan, front and side
in the same layout as the 2×2 viewer, at one common scale, equal aspect,
with a title block (model title, case or combination, quantity, units,
scale, date, results hash). Members are drawn as centrelines or as projected
section outlines. Colour along each member comes from a `LineCollection` of
station-to-station segments, coloured by the chosen quantity (for example
the maximum von Mises over the section at that station). The slab filter
applies here too. Output is PNG (200 dpi) and vector PDF.

### 8.4 Results file (D13)

    results/<run>/manifest.json
    results/<run>/arrays.npz

The manifest holds: schema version, frame3d version, numpy, scipy and
sectionproperties versions, a SHA-256 of the model file, the model file
itself (embedded), units, load-case and combination names, node and member
id order, station positions, and an index of the arrays. The arrays are U
(case, node, 6), R (case, node, 6), end forces (case, member, 12) and
station resultants (case, member, station, 6). Section stresses are **not**
stored. They are recomputed on demand from the unit fields (8.2), which
costs milliseconds and keeps a large model's results file small.

---

## 9. Task cards

Each card ends DONE only when `tools/run_checks.sh` is green **and** its
VERIFY clause has produced recorded numbers in `docs/frame3d/VALIDATION.md`
(G8 applies to frame3d as to slay).

| Card | Layer(s) | Builds | VERIFY |
|---|---|---|---|
| **F0** | all | Skeleton, registry, linter rules 1–3, gate | Linter passes clean and fails on each planted violation kind — **DONE 10 Dec 2026** |
| F1 | data | Material, units guard, schema dataclasses | Schema rejects unknown keys, bad refs, non-SI units |
| F2 | section | Library, property analysis, mesh, principal angle, boundary loop | A, I, J, A_s against closed form where one is exact (rect, CHS); mesh-convergence of J and A_s fixes the default mesh size; pin sectionproperties version |
| F3 | model, entry (reader) | Model objects, local axes, validation, YAML reader | Local-axis cases of 4.2 including vertical and rolled members |
| F4 | element | k_local, T, condensation, rigid links, FEFs (IIE) | V1, plus FEF at Φ = 0 equal to the EB closed forms |
| F5 | assemble, solve | Numbering, partition, springs, prescribed, splu, mechanism report, combinations | V2–V8 |
| F6 | post | End forces, stations, deflected shape, unit-field stress, equilibrium check | V9, V10 |
| F7 | viz | 3D viewer, section panel, HTML export | V13 (scene geometry counts; off-screen render) |
| F8 | viz | 2×2 viewer with camera sync and slab filter; matplotlib sheets | V13; O4 resolved |
| F9 | entry | Results file, CLI | Round-trip: write, read, identical arrays |
| F10 | — | Validation report | V11, V12 recorded |

---

## 10. Validation plan

| # | Case | Quantity | Reference | Tolerance |
|---|---|---|---|---|
| V1 | Single element, random geometry and orientation | Symmetry; exactly 6 zero eigenvalues (rigid-body modes); rest positive | Theory | zero eigenvalues ≤ 1e-12·λ_max |
| V2 | Cantilever, tip loads along y and z, EB and Timoshenko | Tip deflection and rotation | PL³/3EI + PL/(GA_s), PL²/2EI | 1e-10 relative |
| V3 | Cantilever, tip torque | Twist | TL/GJ | 1e-10 relative |
| V4 | Fixed-fixed, UDL; 1 element and 8 elements | End moments; mid-span deflection | wL²/12; wL⁴/384EI + wL²/(8GA_s) | 1e-10 relative |
| V5 | Any model under a random rigid rotation of the whole model | Local end forces, reactions in rotated frame | The unrotated run | 1e-9 relative |
| V6 | Propped cantilever by release; double-release mechanism | Reactions; rejection | Closed form; error raised | 1e-10 relative |
| V7 | Rigid offset vs explicit very stiff stub element | Displacements | The stub model | 1e-6 relative |
| V8 | Every case of every validation model | ΣR + ΣF_applied | Zero | 1e-9 of ΣF |
| V9 | Rectangle and I-section under each resultant alone | σ_x, τ at extreme fibres; sign of each | Formulas of 4.4; 1.5V/A (rect); Tr/J (CHS) | 1e-6 for σ_x; 2% for τ |
| V10 | Random resultants on each library section | Superposed unit fields vs direct sectionproperties call | Direct call | 1e-9 relative |
| V11 | McGuire, Gallagher & Ziemian, *Matrix Structural Analysis* 2nd ed., space-frame examples (selected at F10) | Displacements, end forces | Published values | to published precision |
| V12 | Three frames: 3D portal; multi-storey with skew and rolled members; frame with releases and offsets | Displacements, reactions, end forces | OpenSeesPy `elasticTimoshenkoBeam` | 1e-6 relative |
| V13 | Viewer scenes for the V12 frames | Point and cell counts of extruded surfaces; render completes off-screen | Expected counts | exact |

OpenSeesPy is a **validation dependency only** (D6). It is never imported by
frame3d. The V12 script lives in `tools/`, outside the linter's package
scope.

---

## 11. Open items and risks

| # | Item | Resolve at |
|---|---|---|
| O1 | sectionproperties sign conventions for M_xx, M_yy, V_x, V_y against 4.4: pinned by V9, not assumed | F2 / F6 |
| O2 | Shear-centre eccentricity not represented (5.5): flagged, not modelled | v2 |
| O3 | Warping not represented (5.5): torsion/bending ratio reported for open sections | v2 |
| O4 | 2×2 camera sync: PyVista observer behaviour under Qt needs a spike before F8 commits to it | F8 |
| O5 | Off-screen rendering in the cloud container (OSMesa/EGL wheel availability) for V13 | F7 |
| O6 | Qt is not available headless: viewer tests build scenes off-screen and never open a window | F7 |
| O7 | HTML export depends on trame packages; confirm export size for a 400-member model stays phone-usable | F7 |
| O8 | Projected (per horizontal length) distributed loads: needed for snow and roof loads | F4 or v2 |
| O9 | Section mesh size default: set by the F2 convergence study, not chosen now | F2 |

---

## 12. Reference material

| Source | Used for |
|---|---|
| W. McGuire, R. H. Gallagher, R. D. Ziemian, *Matrix Structural Analysis*, 2nd ed. (2000; free PDF from the authors) | Element, transformation, condensation, worked space-frame examples (V11) |
| J. S. Przemieniecki, *Theory of Matrix Structural Analysis* (1968) | Timoshenko frame stiffness (6.1) |
| R. D. Cook *et al.*, *Concepts and Applications of Finite Element Analysis*, 4th ed. | Work-equivalent loads, condensation |
| N. S. Trahair, *Flexural-Torsional Buckling of Structures* | Warping torsion (v2) |
| sectionproperties documentation | Section FE, stress output conventions (O1) |
| OpenSeesPy documentation, `geomTransf` and `elasticTimoshenkoBeam` | V12 cross-check, `vecxz` convention (4.2) |
| PyVista documentation, `Plotter(shape=…)`, camera, `export_html` | 8.3 |
