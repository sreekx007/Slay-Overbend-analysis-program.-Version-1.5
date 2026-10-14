---
title: "Customising a Benchmarked Nonlinear Beam Solver into a Practical S-Lay Overbend Analysis Program with LLM Assistance"
subtitle: "An application-level case study in domain-expert-directed, benchmark-gated engineering software development"
author: "Sreekanth Manakkattil Sivaraman"
date: "Draft v0.6 — 14 October 2026"
---

> **Draft v0.6, 14 October 2026.** Revision of v0.5 (11 October 2026),
> itself a revision of v0.4 and v0.3. All twenty-three figures are generated
> from committed repository artifacts and all benchmark numbers are taken
> from the validation ledger of record; Appendix A says how to regenerate
> both. Changes against v0.3, v0.4 and v0.5 are listed in Appendix B.
> **This revision carries a model correction, not only new text:** the
> EA-SB contact load path, §6.6 and Appendix B.

## Abstract

This paper presents an application-level case study in which an existing
benchmarked nonlinear beam finite-element solver is adapted into a practical
S-lay overbend analysis program for offshore pipelines and subsea inline
components, using a large language model (LLM) as the main programming and
software-structuring assistant. The mathematical development of the
nonlinear beam solver and of its plasticity extension was completed in
earlier work and is not revisited. The present study addresses the next
engineering problem: how a validated solver kernel is converted into a
usable domain-specific analysis tool by implementing geometry preparation,
roller contact, lay tension, staged loading, component passage sweeps,
result extraction, validation ledgers, plotting and machine-learning dataset
generation.

The central argument is that once a finite-element formulation has been
established and benchmarked, many subsequent engineering software tasks
become physics-implementation problems rather than new mathematical
derivations. In such tasks a domain expert can specify the physical meaning
of the model, the acceptance criteria and the benchmark comparisons, while
an LLM performs most of the implementation, refactoring, documentation and
regression-test generation. The case study is S-lay overbend analysis of
plain pipe, thickened pipe components, offset shrouds and externally
attached pipeline-mounted structures.

The rebuilt program is compared against two published S-lay inline-structure
studies over **57 published comparisons drawn from 50 published cases**,
every one produced by a single build of the program on a single date. The
result splits cleanly by quantity rather than by family: **bending moment
agrees to a median 2.3%, with 91% of the published moments reproduced inside
10%, while peak and region strain agrees to a median 13.1%, with only 40%
inside 10%.** Plain-pipe radius trends are reproduced with peak-strain
differences of +18.9%, +7.1% and −7.3%. Short thick-pipe component moments
are reproduced within −2.1% to +6.0% while their local peak strains run
+1.6% to +16.8% high. Long thick-pipe components reproduce the published
multi-roller engagement in character after a contact-chain defect is
corrected, but do not reproduce the published saturation beyond 20 diameters.
Shroud cases reproduce the monotonic rise of deep-section strain with offset
depth in all three configurations but not its rate in the longest
configuration. EA-ST connector-region strains agree within −5.3% and +8.8%. EA-SB
connector-region strains read −14.4% to −61.3% low until a defect in the
contact load path was found and corrected: a roller bearing on an attached
structure was pushing the pipe directly beneath itself rather than pushing
the structure, so the lever arm to the connectors had no path and the frame
carried nothing. With the load routed through the structure the family reads
**−7.3% to −21.2%**, and the spread across its four cases falls from 47
points to 14.

Against the zero-tension analytical limit *D*/2*R* — the one reference in
either source study that contains no solver at all — the program reproduces
the published analytical column to under 1%, but its excess of local peak
strain over pure bending runs +18.8%, +21.8% and +34.7% at three diameters
where the published FEA reads +8%, +14% and +17%. Both rise monotonically
with diameter, so the mechanism is present; the rate is roughly twice. This
is the most load-bearing disagreement in the study, because one side of it
is arithmetic.

A second use follows from the first. Manually built commercial-FEA models
are expensive enough that a published study reports tens of cases; the two
reference studies between them publish 50, which is enough to validate a
program and far too few to fit a surrogate over five interacting
parameters. Once the case is a set of numbers and the runner is a command,
the marginal cost of a case is machine time. The paper sets out what a
program must record for such data to be trainable rather than merely
abundant — provenance, the mesh actually used, derived physics features,
and per-case convergence, completion, equilibrium and material-validity
status, with refusals kept because they define the valid domain. **A pilot
of about 1500 plain-pipelay cases has been initiated on this basis and its
results are left to future work.**

The study shows that LLMs can substantially reduce the programming barrier
for domain experts who need to customise validated numerical solvers into
practical engineering tools. It also shows what that costs: of the five
defects the benchmark campaign exposed, none was in the solver and none
would have been found by a test the LLM could have written unprompted. The
LLM can implement the engineering workflow; the domain expert must define
and validate the physics.

**Keywords:** nonlinear beam finite element, S-lay installation, overbend
analysis, inline components, large language model, engineering software
development, solver customisation, benchmark validation, subsea pipeline,
machine-learning dataset generation

---

## A note on naming

Four published works are referred to throughout, and v0.3 of this draft used
"Paper 1" and "Paper 2" for two different pairs of them. They are named here
as follows and the convention is used without exception:

| Short name | Work |
|---|---|
| **Stage I** | the earlier nonlinear beam solver development |
| **Stage II** | the earlier plasticity extension |
| **Reference Study 1** | Sivaraman and Reddy, *Toward AI-Assisted Conceptual Design of Subsea Inline Structures* (IJRASET **14**(VII), July 2026, p. 1127) |
| **Reference Study 2** | Sivaraman and Reddy, *Advancing AI-Assisted Conceptual Design of Subsea Inline Structures* (IJRASET **14**(VIII), August 2026, p. 394) |
| **EDES / EDAS** | the component layer and the assembly layer of Sivaraman and Reddy, *Knowledge-Graph-Governed AI for Engineering Design* (engrXiv 8245, September 2026), whose scheme Section 5.1 follows |

Published tables are cited by the Roman numerals those studies give them —
TABLE X, TABLE XXXI and so on — which are unambiguous once the study is
named. Reference Study 1 supplies the plain-pipe, thick-pipe and shroud
cases; Reference Study 2 supplies the externally attached cases.

**The two reference studies, and the knowledge-graph work, are by the
present author.** This comparison is
therefore a reproduction of the author's own earlier commercial-FEA results
by an independently rebuilt program, not an independent third-party
validation, and Section 11 treats that as a limitation rather than a detail.

---

## 1. Introduction

Finite-element solvers are often developed and benchmarked as mathematical
tools, but practical engineering use requires a further layer of work.
Engineers rarely use a bare solver directly. They need a problem-specific
program that converts engineering inputs into an analysis model, applies
realistic boundary conditions and loading sequences, extracts results in the
form a design decision needs, and checks those results against known
benchmarks.

This paper studies that second layer. The finite-element kernel already
exists: a nonlinear beam solver previously developed and benchmarked using
an LLM-assisted workflow (Stage I), then extended to material plasticity in
a second benchmarked study (Stage II). The current work asks a different
question:

> Can a domain expert, with the help of an LLM, adapt an existing
> benchmarked nonlinear beam solver into a practical engineering analysis
> tool without re-deriving the solver mathematics — and what has to be true
> of the workflow for the result to be believable?

The engineering application is S-lay overbend analysis of offshore pipelines
and inline components. The tool must represent vessel and stinger rollers,
pipe self-weight, lay tension, plastic bending, one-sided contact, inline
component stiffness, shroud lift and the passage of a component across the
overbend region. These are not primarily new finite-element derivations.
They are modelling, workflow and validation problems.

This framing matters. A domain expert may not want to rebuild a nonlinear
finite-element formulation from first principles every time a new
engineering application is required, but the same expert may understand the
installation physics, component behaviour, benchmark relevance and
acceptance limits very well. If an LLM can reliably perform the software
implementation under expert supervision, benchmarked solvers become reusable
engineering engines for many domain-specific tools.

The paper contributes:

1. a case study in adapting a benchmarked nonlinear beam solver into a
   practical S-lay overbend program, with the architecture and the
   enforcement mechanism given in full;
2. a benchmark comparison against two published S-lay pipeline and
   inline-component studies, covering all 50 of their published cases, every
   number produced by one build on one date;
3. a workflow showing how an LLM can support a domain expert in physics
   implementation, validation tooling and software restructuring, with the
   controls that bounded it;
4. an account of the five defects the benchmark campaign exposed, none of
   them in the solver;
5. an account of how a program built this way becomes a source of
   machine-learning training data, and of what it must record for that
   data to be usable; and
6. lessons on what must remain under human engineering control.

---

## 2. Position of this work relative to the earlier solver stages

This paper does not claim that an LLM can safely invent finite-element
mathematics without validation. The strict solver work belongs to the
earlier stages.

Stage I developed a Python nonlinear beam finite-element solver for
large-displacement analysis, focusing on formulation, element behaviour,
nonlinear solution and benchmark comparison against recognised beam
problems. Stage II extended that solver to material plasticity, including
Ramberg–Osgood and incremental J2 plasticity, fibre integration and
comparison against commercial FEA results. Together they establish the
solver kernel, which the current work uses as a reusable engine.

**The kernel is frozen.** It is carried in the repository as a single module
and the project's guardrails forbid editing it: a defect traced into the
kernel must be reported and worked around at the application layer, not
patched, because the moment it is patched it is no longer the thing the
earlier stages benchmarked. No defect found in this study required it. That
is itself a result — the five defects of Section 7 all lie above the kernel.

**Table 1 — Relationship between the three stages of work**

| Stage | Main problem | Main evidence | Role in the current work |
|---|---|---|---|
| Stage I | Nonlinear beam solver development | Large-displacement beam benchmarks | Provides the base solver kernel |
| Stage II | Plasticity extension | Material plasticity and commercial-FEA comparison | Provides nonlinear material capability |
| **This paper** | S-lay engineering application | Pipeline and inline-component benchmark studies; 57 published comparisons | Demonstrates solver customisation into a practical tool |

![**Figure 1.** Solver-to-application progression. The mathematics is inherited from the two earlier stages; the physical idealisation and the application layer are the contribution of this work.](figures/fig01_solver_to_application.png)

---

## 3. Problem reframing: from mathematical solver to physics implementation

Once the solver kernel is available, the engineering work shifts from
deriving stiffness matrices to representing the practical problem correctly.
For S-lay overbend analysis the application-layer questions are:

- What is the physical datum of the stinger radius?
- Which nodes may contact a roller?
- Does roller contact follow the structural line, or the component ownership
  label?
- Is lay tension attached to a material point, or applied at a station the
  pipe slides through?
- Has the component completed its required passage across the stinger?
- Which strain region corresponds to the published benchmark quantity?
- Is a converged solution physically valid if it leaves the material data
  range?

These are not mathematically trivial, but they are not new finite-element
theory either. They are physics-implementation questions, and this is the
zone where LLM assistance is most useful: the expert describes the physical
behaviour and the validation requirement, and the LLM translates it into
code, tests, data structures, runners and documentation.

It is also, as Section 7 shows, exactly the zone where the defects were.
Every one of the seven questions above was answered wrongly at some point in
this project, each time by code that converged, ran to completion and
printed a plausible number.

![**Figure 2.** The shift in work type. Left: what the earlier stages established and benchmarked. Right: what had to be decided for this application — and where every defect in Section 7 was found.](figures/fig02_mathematics_vs_physics.png)

---

## 4. Methodology: domain expert plus LLM

### 4.1 Division of responsibility

The LLM was used as a programming collaborator, not as the final engineering
authority. The domain expert controlled the physical modelling assumptions,
the interpretation of the S-lay installation process, benchmark case
selection, recognition of non-comparable results, acceptance or rejection of
validation outcomes, and the decision on whether a discrepancy was
acceptable, open or invalidating. The LLM performed or assisted with code
implementation, refactoring older scripts into layered modules, command-line
runner generation, plotting and result schemas, test generation,
documentation, validation-table preparation and the diagnosis of possible
code-level causes.

This division is central to the paper. The LLM can do much of the
programming, but the engineering meaning of the program remains the
responsibility of the domain expert.

**Table 2 — Domain expert and LLM responsibility split**

| Activity | Domain expert | LLM |
|---|---|---|
| Solver mathematics | Defines acceptance from the earlier benchmarked work | Reuses the existing implementation unchanged |
| Physical modelling | Defines contact, load and component assumptions | Implements the assumptions in code |
| Benchmark selection | Chooses the relevant published cases | Builds runners and comparison tables |
| Result interpretation | Accepts, rejects or marks open | Summarises and organises the evidence |
| Software structure | Reviews architectural suitability | Refactors and enforces layer boundaries |
| Regression testing | Defines the required behaviour | Writes the tests and runs the checks |
| Source-data audit | Reads the source paper and rules on it | Cannot: it does not have the paper unless given it |

The last row was added in v0.4 and is not a formality. The single largest
correction in the campaign — every externally attached case having been run
at 120 MT where the source study states 100 MT — was unfindable by any check
in the repository, because only the per-case tables had been transcribed and
a per-case table is precisely what omits the parameter block every case
shares. It was found by reading the source paper, once the source paper was
supplied.

### 4.2 Controls used

The workflow used eight controls intended to stop LLM output becoming
unverified code. Each is named here with what it is actually capable of
catching, because a control whose reach is not stated tends to be credited
with more than it does.

| Control | What it catches | What it cannot catch |
|---|---|---|
| Layered architecture, nine layers | A module reaching across the design | Wrong physics inside a correctly placed module |
| Automated layer-import checker | Any violation of the above, on every run | — |
| Frozen solver kernel | A defect being "fixed" where it would invalidate Stage I and II | — |
| Mirrored component definitions, hashed | The component specification drifting from its source | — |
| Versioned validation ledger | A number whose build or date is unknown | A number that is wrong in a way no benchmark covers |
| Defect and lesson register, 132 entries | The same mistake twice | The first instance |
| Explicit completion status on every passage | A truncated traverse compared against a complete published one | — |
| A regression test for every defect found | That specific defect returning | A defect of a kind not yet seen |

**The honest summary of that table is in its right-hand column.** The
controls are good at preventing recurrence and at making provenance
auditable. They found none of the five defects in Section 7. Benchmark
comparison found all five.

![**Figure 3.** The controlled development loop. The two feedback paths — mismatch to re-implementation, and the expert's judgement of whether the evidence counts — are what make it a control rather than a pipeline.](figures/fig03_controlled_llm_loop.png)

---

## 5. Rebuilt S-lay program architecture

The application program is organised as a layered toolchain:

> data → define → scene → model → physics → solve → study → report → entry

A module may import only from the layers to its left. This is enforced
mechanically rather than by convention: a checker walks every module in the
application package on every run and fails on any violation. At the time of
writing the package holds **40 modules** inside those nine layers — the number the checker
reports, which excludes the package's two un-layered files — with
**46 test modules** beside them and **31 command-line tools** above them.
The solver kernel sits below the whole stack and is not part of it.

**Table 3 — Program layers and responsibilities**

| Layer | Responsibility |
|---|---|
| data | Static input data, section tables and material definitions |
| define | Component archetypes, and their reduction to simplified representations |
| scene | Stinger geometry, roller stations and the installation scene |
| model | Mesh, sections, component bodies and ownership |
| physics | Contact targets, loads, material bindings and the problem object |
| solve | Nonlinear solution, active-set contact and the passage sweep |
| study | Passage sweeps, staged runs and parameter studies |
| report | Envelopes, regions, station windows, artifacts and validation output |
| entry | Command-line tools and reproducible runners |

![**Figure 4.** Component definition to analysis model. The component specification is read from a hashed mirror of its source and is never edited in this repository.](figures/fig04_definition_to_model.png)

### 5.1 Building the inline structure: component definitions and assembly rules

An inline structure is not described to this program as a mesh, and not as
a set of nodes and elements. It is described as **what it is** — a list of
components with their own dimensions, plus the rules by which those
components may be assembled onto a pipeline. Turning that description into
something an analysis can use is a separate layer of work with its own
failure modes, and it is done before any stinger, roller, load or solver
exists.

This follows the **EDES / EDAS** scheme set out in the authors' earlier
knowledge-graph work on S-lay inline structures [3], where engineering
design knowledge is split into a component layer and an assembly layer:

- **EDES**, the component layer, holds what each component *is*: its class
  (thickened pipe body, tapered transition, offset shroud, top structure,
  base structure, valve, branch piping, connector), the parameters that
  dimension it, the named features on it that other things may attach to —
  `weldL`, `weldR`, `conMid`, `tee`, `end`, `pipeEnd`, `structEnd`,
  `slot1`…`slot5` — and the default for every parameter not given.
- **EDAS**, the assembly layer, holds what may be *done* with them: which
  anchors are permitted, which associations are required, which component
  may support or protect which other, and how a declared connection system
  resolves into occupied slots.

The rules are stored as records and the validators are code, so a proposed
layout is checked rather than reviewed. Two of those records are cited by
name in the implementation's own error messages, which is the practical
form the governance takes here —
`edas:shared#/sectionVersusContact`, the rule that a component's *section*
and its *contact surface* are two different claims, and
`edas:shared#/connectorAttachment.twoModellingLevels`, which distinguishes
a layout that merely declares a connection system from one that places a
connector part at every occupied slot.

**The builder's product is a validated two-dimensional structural layout in
an ILS-local frame**, with its origin at the structure's own reference
point and `+x` toward the vessel. It knows nothing about stingers, rollers,
vessels, meshes, loads or solvers, and that ignorance is deliberate: a
layout built this way can be reviewed, plotted, diffed, stored and
optimised before any of those exist. What the builder owns, and what no
single component can, is the cross-component work — checking one
component's number against another's, aggregating mass and extent,
resolving the assembly-level connection system, and deciding contact
ownership where two bodies overlap.

Its validation sweeps the whole extent asking the assembly, at a few
hundred positions, the only two questions the analysis will ever ask it:

> **What section is here?**  and  **what does a roller touch here?**

**Both are depths below the pipe centreline**, and that one convention is
what makes them comparable: plain pipe answers the second question with
exactly `OD/2`, the pipe's own radius, so an offset body's depth *V* and
the plain pipe's own surface are read off the same datum. The lift such a
body produces — how far it holds the pipe off the roller line — is
therefore `V − OD/2`, not *V*. Figures 5 and 6 draw that datum and mark
both quantities rather than leaving a reader to infer which was meant.

Those two answers are the layout, and they are not the same answer. Figure
5 is three archetypes giving three different pairs of them. A thickened
pipe body steps the section — the wall genuinely thickens — and the
contact surface follows it outward because the contacting surface *is* that
body's own outer wall. An offset shroud steps **no** section at all: the
pipe inside it is unchanged, and only the contact surface moves, tapering
down and back. A base structure steps no section either, drops the contact
surface several times further, and changes the **load path**: a roller
bearing on it reaches the pipe not through the pipe's own wall but through
two discrete connectors, which is why that family behaves unlike the other
two throughout Section 6.

A layout that does not satisfy the rules is refused with the rule cited,
not silently built. The base-structure archetype used here, for instance,
declares a two-slot connection system but places no connector *part* at
those slots — the simplified form the archetype library uses — and the
builder says so, by rule name, every time it is built. That warning is
visible in the artifact behind Figure 5.

![**Figure 5.** The same two questions, asked of three archetypes and answered differently by each. The pale band is the section the assembly reports; the heavy line beneath it is the contact surface, coloured by load path; the dashed horizontal line is the pipe centreline, which is the datum for both. The base-structure panel is dimensioned as the published F2 Case 2, with its depth *V* and the lift *V* − OD/2 marked as measured quantities. Drawn from the builder's own answers sampled at 601 positions across each header, not from the definitions that were fed to it.](figures/fig05_ils_layout.png)

### 5.2 Placing the structure in the lay model

Only once a layout validates is it placed. Placement is a single
translation — a point at ILS-local `x` becomes the model station
`s = s_centre − x_local` — and the sign flip is the whole of it: ILS-local
`+x` points toward the vessel, model `+s` points toward the stinger tip.
Keeping the structure in its own frame until this moment is what makes a
design movable at all: node identity in the component layer encodes
position, so under a global frame the same structure at two locations would
be two unrelated sets of node identifiers and nothing keyed on a node would
survive being moved.

The model is then completed around the placed structure:

1. **The pipeline is extended both ways** from the structure to the scene
   extent, so that what is analysed is a structure *in a pipeline* rather
   than a structure alone. Plain pipe fills every gap between the spans the
   structure claims and the two ends.
2. **Stations are forced where the physics needs a node**, not where the
   mesher would otherwise place one: at the structure's own geometric
   features, at each connector's pipe-side position, at the elastic-zone
   boundaries the scene declares, and at any position where a load or
   restraint acts. A connector transfers force into the pipe at a point,
   and a force must act at a node.
3. **The pipeline is meshed**, with the structure's own spans meshed as the
   bodies the layout says they are.
4. **The contact surface is resolved for the whole line** — the structure's
   where the structure claims it, the pipe's own wall everywhere else —
   under an assembly-wide lowest-surface rule. Where a thickened body and
   a shroud overlap, only the deeper one is touched; adding them would
   double-count.
5. **Contact slots are generated** at the roller stations, each one a
   target on the resolved surface rather than on the pipe centreline.

Step 4 is the one that repays attention. The contact surface is a property
of the *assembly*, resolved once, and not a property of whichever body a
roller happens to be near. Section 7 records what happened when contact was
selected by the component's reporting label instead: a long body's nodes
could not bear on a roller at all, and the published multi-roller
engagement simply did not occur.

![**Figure 6.** Built, then placed — EA-SB F2 Case 2 in both panels, at the same dimensions. Above: the validated layout in its own frame, with nothing of the lay system in it, and the depth *V* = 2 D measured from the pipe centreline. Below: the same body on the stinger at true scale, pipeline extended both ways, meshed, resting on a roller through the contact surface the assembly resolved. The two brown squares are the connectors through which this family's load reaches the pipe.](figures/fig06_ils_placement.png)

### 5.3 Stinger and contact geometry

The stinger radius is measured to the **roller centreline**. The roller top
is one roller radius above that, and the pipe's bottom surface rests on the
roller top, so the pipe centreline rides at

$$R_{\text{eff}} = R + r_{\text{roller}} + D/2$$

This is a typical application-layer detail. It is not a new element
formulation, but it decides whether the model represents the intended
engineering problem.

Two points are worth recording about it. First, it was **ruled on, dated and
made the default on 6 October 2026**; before that the pipe centreline was
driven onto the *R* arc directly. Both options remain in the code and the
earlier one remains bit-exact, because every number recorded before that
date was computed with it. Every benchmark number in Section 6 was produced
after the ruling.

Second, the offset enters **through the radius and never as a normal offset
applied to each contact target**, and that is not a stylistic choice. A
uniform normal offset is physically meaningful only through the curvature it
produces; along the straight deck it is a rigid translation with no strain
effect at all. Offsetting the targets was tried, and it is wrong: the anchor
pins its node to zero displacement, so lifting every roller while the anchor
stays put forces a spurious kink. The measured plain-pipe peak moved from
the stinger, where it belongs, to the anchor, and rose 10.5%. The closed
form has the right property automatically — at zero arc angle the target is
unmoved, so the deck sees nothing and only the curved region responds.

![**Figure 7.** Above: the roller stations and the arc *R* is measured to, with the solved pipe above it. Below: how far the pipe departs from that arc along the same case. The pipe does not ride on the locus the radius is measured to, and the contact stations do not fall on nodes — both are deliberate, and both are things a figure drawn from a formula rather than from the solved model would get wrong.](figures/fig07_stinger_and_roller_datum.png)

### 5.4 Passage sweep

The component passage study shifts the component relative to the stinger and
records the envelope of the response. This requires the program to
distinguish **material coordinates** — a point on the pipe, which moves —
from **station coordinates** — a point on the vessel, which does not. Lay
tension, roller contact and component location must each move consistently
with respect to the right one of those two.

The reported value for a case is therefore not a single analysis. It is a
maximum over a traverse of independently solved nonlinear positions, and
this has a consequence for every comparison in Section 6: an envelope cannot
read lower than a single position of the same configuration. Where the
rebuild reads *high* against a published single-position value, part of the
difference may be the envelope. Where it reads *low* — as the externally
attached base structures do — the envelope is eliminated as the explanation
rather than left open.

![**Figure 8.** The passage sweep. Above, zoomed onto the travelled span: one component drawn at each of the eleven solved positions of a traverse, each a full nonlinear solve, with the worst element at each position marked. Below: the peak strain against the component's shift along the pipeline. The reported value is the maximum over the travel, not any one position.](figures/fig08_passage_sweep.png)

---

## 6. Benchmark validation results

The benchmark comparison is the main technical evidence of the paper. Results
are organised by the published table families so that every comparison
remains traceable to its source.

**Every number in this section was produced by one build of the program on
7 October 2026, at the lay tension its own source study states.** That
sentence is doing more work than it appears to. Before that date the
validation ledger mixed results from four different builds, and a ledger
that does so cannot distinguish a change in the physics from a change in the
code — which is how the truncation defect of Section 7 survived two
revisions. All 50 published cases were re-run together, and the six cases of
Reference Study 2 were re-run twice: once after two defects were fixed, and
again at the correct lay tension.

### 6.0 The shape of the result

Across the 57 published comparisons the agreement splits by **quantity**,
not by family.

| | Published comparisons | Median \|Δ\| | Within 10% |
|---|---|---|---|
| **Bending moment** | 23 | **2.3%** | **91%** |
| **Peak or region strain** | 57 | **13.1%** | **40%** |

This is the paper's main engineering finding and it is visible in every
family that publishes both quantities. Three mechanisms are consistent with
it. The first is a property of the quantities themselves and is quantified
below; the other two are candidates, recorded as such rather than resolved:

- **past yield, a strain is a far more sensitive quantity than the moment
  that produced it** (Section 6.0.1);
- the reported value is an **envelope over a traverse** where the published
  value is a single position, which can only inflate the rebuild; and
- the rebuild reports **extreme-fibre strain** where the source studies
  report a nominal strain at integration points.

The last two inflate a local peak at a contact point without touching the
section force. Neither is a defect, and neither has been quantified, which
is why Section 11 lists local strain recovery as the open item it does.

### 6.0.1 Why the bending moment is the better conformance metric

The two quantities are not equally hard to agree on, and the difference is
not a matter of modelling care. **Below yield they carry the same
information**: moment and extreme-fibre strain are proportional, and a 1%
disagreement in one is a 1% disagreement in the other. **Above yield they
do not.** The section's moment–curvature curve flattens as the outer fibres
yield, so the same moment is reached over a widening range of strain, and a
small difference in moment corresponds to a large difference in strain.

This is a property of the section and the material, so it can be computed
rather than argued. Integrating the 406.4 × 21 mm section used by every
benchmark here, fibre by fibre, under the project's own multi-linear `j2`
curve (yield strain 0.1714%) gives the amplification

$$A(\varepsilon) \;=\; \frac{\delta\varepsilon/\varepsilon}
{\delta M/M}$$

| extreme-fibre strain | × yield | section moment | $A$ |
|---|---|---|---|
| 0.17% | 1.0 | 853 kN·m | **1.0** |
| 0.25% | 1.5 | 1103 kN·m | **2.3** |
| 0.50% | 2.9 | 1334 kN·m | **5.8** |
| 1.00% | 5.8 | 1459 kN·m | **10.1** |
| 2.00% | 11.7 | 1548 kN·m | **13.3** |
| 2.50% | 14.6 | 1574 kN·m | **14.1** |

**Almost the whole benchmark set lies in the amplified region.** Its
rebuild strains run 0.143% to 2.053% — 0.8 to 12.0 times yield — over which
*A* runs from **1.0 at the very lowest case to 13.4 at the highest**, and
is above 2 for every case past 0.25% strain. So across most of the set a
1% difference in moment *is* a several-percent to fourteen-percent
difference in strain between two models that are otherwise agreeing.

**The observed split is consistent with exactly that.** The median strain
disagreement divided by the median moment disagreement is
14.1 / 2.3 = **6.1**, and *A* = 6.1 falls at about 0.5% strain — near the
middle of the benchmark set. So the strain spread is close to what the
moment spread implies once plasticity is accounted for. That is a
sufficiency argument and is stated as one: it shows the two numbers are
consistent with a single underlying level of model agreement, not that
there is no strain-specific error on top of it.

**Two consequences are carried through the rest of this paper.** First,
where both are published, **the moment is reported as the primary
conformance metric and the strain beside it**, because a strain comparison
in this regime magnifies whatever disagreement exists by a factor that
depends on how far past yield the case happens to sit — which varies
case by case and is not a property of the program. Second, a family for
which no moment is published cannot be checked this way at all, and
Section 6.4 notes that the family with the worst strain disagreement is
exactly that family.

![**Figure 9.** Why moment and strain are not equally hard to agree on. Left: the moment–curvature curve of the section every benchmark uses, computed fibre by fibre under the project's own material; the shaded band is the strain range of the benchmark set. Right: the amplification of a relative moment difference into a relative strain difference. The observed ratio of the two median disagreements, 6.1, is marked — it crosses the curve near the middle of the benchmark range.](figures/fig09_moment_vs_strain_sensitivity.png)

![**Figure 10.** All 57 published comparisons. Left: each case as a distance from its published value, grouped by source table and coloured by family; the band is ±10%. Right: the same as cumulative distributions. The separation between the moment curve and the strain curve is the finding.](figures/fig10_benchmark_dashboard.png)

**Table 4 — Benchmark results overview**

| Benchmark family | Published reference | Current result | Interpretation |
|---|---|---|---|
| Plain pipe, stinger radius | Study 1, TABLE X | Peak strain +18.9%, +7.1%, −7.3% | Trend reproduced; the curves cross between 85 and 105 m |
| Plain pipe, diameter and tension | Study 1, TABLE XI | Analytical *D*/2*R* reproduced to <1%; excess over it roughly twice the published FEA | Analytical anchor exposes local strain amplification |
| Short thick pipe | Study 1, TABLE XX/XXI | Moment −2.1% to +6.0%; strain +1.6% to +16.8% | Global mechanics far stronger than local strain |
| Long thick pipe | Study 1, TABLE XXIII/XXIV | Moment −7.7% to +12.8%; strain −31.6% to +8.6% | Multi-roller engagement reproduced; published saturation is not |
| Two thick components | Study 1, TABLE XXVI | Moment within 1%; strain +11.3% to +20.0% | Moment excellent; the spacing effect is 3.7× too strong |
| Shroud offset depth | Study 1, TABLE XXXI/XXXIV | Monotonic rise reproduced in all three configurations; −34.2% to +7.5% | Main trend reproduced, rate not |
| Shroud length and taper | Study 1, TABLE XXXII/XXXIII | All seven passages complete; −22.1% to +66.1% | An earlier invalid comparison corrected |
| Shroud with thick pipe | Study 1, TABLE XXXIX/XLI | Strain −4.3% to −13.7%; moment −12.2% to +1.3% | Worst-case position reproduced |
| EA-ST | Study 2, F2 | *X*~c~ −5.3% and +8.8% | Good connector-region agreement |
| EA-SB | Study 2, F1 and F2 | *X*~c~ −7.3% to −21.2% | A contact load-path defect found and corrected; *X*~e~ open |

### 6.1 Plain pipe

Plain pipe cases test whether the program captures the overbend before any
component is added to it, and they contain the one comparison in either
source study that is not against another FEA.

**The radius trend is reproduced and the two curves cross.** At 120 MT and
16 in the rebuild reads +18.9%, +7.1% and −7.3% against the published values
at R = 70, 85 and 105 m. The agreement is best at 85 m, where the curves
cross, and the rebuild falls more steeply with radius than the published
result does.

**At zero tension the comparison stops being between two models.** With no
tension the pipe is bent to the stinger arc and nothing else, so
ε = *D*/2*R* is exact with no solver in it. The rebuild's closed form
reproduces the published analytical column to under 1% at all three
diameters — 0.120%, 0.290% and 0.363% against its 0.12%, 0.29% and 0.36% —
which pins the reference axis before any result is read against it.

**The qualitative finding is reproduced: the FEA-to-analytical gap widens
with diameter.** The published study reports +8% → +14% → +17%; the rebuild
reads +18.8% → +21.8% → +34.7%. Both rise monotonically, so the mechanism
the source identifies — discrete roller supports concentrating curvature
above the pure-bending value, more so as the pipe stiffens — is present in
the rebuild too.

**But the rebuild's gap is roughly double at every diameter, and that is the
most load-bearing disagreement in this paper.** Everywhere else a
disagreement could be a shared modelling choice cancelling differently on
the two sides. Here one side is arithmetic. The rebuild concentrates roughly
twice as much strain at a roller as the benchmark does, measured against a
reference neither model can argue with. It is independent evidence for the
two offsets named in Section 6.0, and it is the single result most worth
attacking next.

![**Figure 11.** Plain pipe. Left: peak strain against stinger radius, TABLE X. Centre: peak strain at zero tension against the exact *D*/2*R* line, TABLE XI — the rebuild's analytical column reproduces the published one to under 1%. Right: the excess of each FEA over pure bending. Both rise with diameter; the rebuild's rate is about twice the published one.](figures/fig11_plain_pipe_validation.png)

**Table 5 — Plain pipe, detailed comparison.** Reference Study 1 TABLE X (16 in, 120 MT) and TABLE XI (three diameters at R = 70 m, wall 21 mm). Bending moment is unpublished for both tables, so the rebuild moments are predictions.

| Table | Case | R, m | T, MT | Published strain, % | Rebuild, % | Δ | Rebuild moment, kN·m |
|---|---|---|---|---|---|---|---|
| X | A | 70 | 120 | 0.460 | 0.5468 | **+18.9%** | 1258 |
| X | B | 85 | 120 | 0.380 | 0.4070 | **+7.1%** | 1185 |
| X | C | 105 | 120 | 0.320 | 0.2965 | **-7.3%** | 1072 |
| XI | 6in-T0 | 70 | 0 | 0.130 | 0.1428 | **+9.9%** | 94 |
| XI | 6in-T100 | 70 | 100 | 0.290 | 0.3391 | **+16.9%** | 137 |
| XI | 16in-T0 | 70 | 0 | 0.330 | 0.3536 | **+7.2%** | 1207 |
| XI | 16in-T100 | 70 | 100 | 0.420 | 0.5280 | **+25.7%** | 1258 |
| XI | 20in-T0 | 70 | 0 | 0.420 | 0.4888 | **+16.4%** | 2033 |
| XI | 20in-T100 | 70 | 100 | 0.540 | 0.6352 | **+17.6%** | 2075 |

### 6.2 Thickened pipe components

Thick-pipe cases introduce a stiffened span into the overbend and ask what it
does to the pipe beside it.

**The moment agreement here is the strongest in the study, and by
Section 6.0.1 it is the comparison to weigh.** Across the nine
wall-thickness cases the component-body moment lands within −2.1% to +6.0%,
eight of nine inside 5%, and the sign of the difference flips with radius —
negative at R = 70 and 85 m, positive at 100 m. The strains over the same
nine cases run +1.6% to +16.8%. Two quantities, one model, one set of runs:
the global mechanics are right and the local strain reporting is where the
disagreement lives. The three two-component spacing cases repeat it more
sharply still — moment within 1% on all three, strain +11.3% to +20.0%.

**Component length is where the rebuild and the source part company.** The
published strain saturates beyond 20 diameters; the rebuild's does not. At
20 D and R = 85 m the rebuild reads −31.6%, the largest strain disagreement
in Reference Study 1, while the body moment over the same six cases stays
within −7.7% to +12.8%. The one case that departs on moment as well is the
40 D component at +12.8%, and the artifact says why: at that length the
component body carries 141% more moment than the pipeline it is attached to,
so the body and the pipeline have stopped being two readings of one thing.

**The long cases also carry the clearest defect story in the paper.** A long
component spans several rollers at once, and until the contact chain was
selected by structural line rather than by ownership label, the body's nodes
could not bear on a roller at all — so the published multi-roller engagement
simply did not occur in the rebuild. Figure 14 is that engagement, after the
correction.

![**Figure 12.** Thick-pipe components. Left: every case for which both a moment and a strain are published, plotted against each other. The moment stays in a band the strain does not — this is Section 6.0's finding in one panel. Right: peak strain against component length; the published saturation beyond 20 D is not reproduced.](figures/fig12_thick_moment_vs_strain.png)

![**Figure 13.** A short thick-pipe component, TABLE XXIII at R = 70 m, L = 2.5 D, t = 65 mm, 100 MT. Top: the deformed pipe at the envelope position, with the stinger arc, the roller stations, the component body and the worst element in strain and in moment. Bottom: extreme-fibre strain along the pipeline. The component itself is barely strained — 0.080–0.084% on its own elements against 0.847% in the pipe immediately beside it — and the wall is coloured element by element, each body by its own integration points, so the step at the junction is the step the model has. The pipeline's line is cut across the component span because the pipe has no elements there: the body replaces it. Artifact `fig10_thick_short`; the envelope, 0.8470%, reproduces the ledger's 0.8471%.](figures/fig13_thick_short_deformed.png)

![**Figure 14.** A long thick-pipe component, TABLE XXIV at R = 85 m, L = 40 D, t = 53 mm, 100 MT. The component now spans three roller stations at once — the multi-roller engagement that the contact-chain defect used to prevent. Its own elements carry 0.109–0.280% while the pipe at the upstream junction reaches 1.64%, which is the whole point of thickening it. The reported peak moment, 3233 kN·m, is read on the component body, as the ledger reports it. Artifact `fig11_thick_long`; the envelope, 1.6418%, reproduces the ledger's 1.6413%.](figures/fig14_thick_long_deformed.png)

**Table 6 — Thick-pipe components, detailed comparison.** Reference Study 1 TABLE XX/XXI (wall thickness, 2.5 D component), TABLE XXIII/XXIV (component length) and TABLE XXVI (two components at three spacings). Moment is read on the component body, which is where the published "peak moment" is reported.

| Table | Case | Varied | Published strain, % | Rebuild, % | Δ | Published moment, kN·m | Rebuild, kN·m | Δ |
|---|---|---|---|---|---|---|---|---|
| XX-XXI | A1-R70 | t_mm = 32 | 0.562 | 0.6358 | **+13.1%** | 1311 | 1299.2 | **-0.9%** |
| XX-XXI | A1-R85 | t_mm = 32 | 0.473 | 0.4804 | **+1.6%** | 1251 | 1247.1 | **-0.3%** |
| XX-XXI | A1-R100 | t_mm = 32 | 0.339 | 0.3771 | **+11.2%** | 1131 | 1182.7 | **+4.6%** |
| XX-XXI | A2-R70 | t_mm = 42 | 0.647 | 0.7015 | **+8.4%** | 1347 | 1320.6 | **-2.0%** |
| XX-XXI | A2-R85 | t_mm = 42 | 0.508 | 0.5452 | **+7.3%** | 1288 | 1276.1 | **-0.9%** |
| XX-XXI | A2-R100 | t_mm = 42 | 0.358 | 0.4183 | **+16.8%** | 1144 | 1212.7 | **+6.0%** |
| XX-XXI | A3-R70 | t_mm = 53 | 0.727 | 0.7701 | **+5.9%** | 1366 | 1337.5 | **-2.1%** |
| XX-XXI | A3-R85 | t_mm = 53 | 0.556 | 0.6127 | **+10.2%** | 1311 | 1297.0 | **-1.1%** |
| XX-XXI | A3-R100 | t_mm = 53 | 0.395 | 0.4487 | **+13.6%** | 1184 | 1230.8 | **+4.0%** |
| XXIII-XXIV | L2.5D-R70 | L_OD = 2.5 | 0.780 | 0.8471 | **+8.6%** | 1384 | 1352.0 | **-2.3%** |
| XXIII-XXIV | L10D-R70 | L_OD = 10 | 1.499 | 1.4161 | **-5.5%** | 1650 | 1604.0 | **-2.8%** |
| XXIII-XXIV | L20D-R70 | L_OD = 20 | 2.514 | 1.9763 | **-21.4%** | 2223 | 2053.0 | **-7.7%** |
| XXIII-XXIV | L10D-R85 | L_OD = 10 | 1.104 | 0.9267 | **-16.1%** | 1581 | 1494.0 | **-5.5%** |
| XXIII-XXIV | L20D-R85 | L_OD = 20 | 1.861 | 1.2728 | **-31.6%** | 1977 | 1848.0 | **-6.5%** |
| XXIII-XXIV | L40D-R85 | L_OD = 40 | 1.914 | 1.6413 | **-14.2%** | 2883 | 3253.0 | **+12.8%** |
| XXVI | C1 | spacing_OD = 2.5 | 0.771 | 0.9253 | **+20.0%** | 1384 | 1369.8 | **-1.0%** |
| XXVI | C2 | spacing_OD = 10 | 0.760 | 0.8671 | **+14.1%** | 1371 | 1382.4 | **+0.8%** |
| XXVI | C3 | spacing_OD = 20 | 0.751 | 0.8362 | **+11.3%** | 1365 | 1352.1 | **-0.9%** |

### 6.3 Shroud components

Shroud cases represent contact lift without a proportional bending-stiffness
increase: the pipe is held off the roller line by an offset body it sits
inside. Strain is reported by **region** after the source study's own scheme
— X1 the catenary-side taper and the pipe beyond it, X2/X3/X4 the deep
section in thirds, X5 the vessel-side taper and beyond.

**Where a moment is published, it agrees.** Reference Study 1 tabulates a
bending moment for only five of the twenty-four shroud cases — the two
shroud-plus-thick-pipe length cases and the three location cases — and over
those five the rebuild lands **−12.2% to +1.3%**, four of the five inside
7%, against strain differences of −4.3% to −13.7% on the same runs. For the
other nineteen the rebuild moment is given in Table 7 as a prediction,
because there is nothing published to compare it against.

**The finding is reproduced. The rate is not.** Deep-section strain rises
monotonically with offset depth in all three published configurations, which
is the study's actual finding: offset depth is the dominant parameter. In
the shortest, highest-tension configuration the rebuild agrees within 7.5%.
In the longest configuration the published rate accelerates with depth while
the rebuild's stays constant at about 0.35% per diameter, so the difference
fans out from −15.5% at 0.75 D to −34.2% at 3.00 D. That is the clearest
structural disagreement in Reference Study 1 and it survived the
contact-surface ruling of Section 5.2 untouched.

**The region scheme is a measurement instrument and it has a resolution.**
X2 holds **one element** in nine of the twelve offset-depth cases at the
mesh used, and in the shortest configuration a third of the deep section is
0.677 m against an 0.813 m element — so X3 holds *no elements at all* and is
reported as unmeasured rather than as zero. Figure 15 shows this directly.
A reader comparing a region value against a published one should read the
element count first and the difference second; this is a property of the
comparison, not of the program, and it applies equally to the source study.

**The length and taper cases are the methodological ones.** Five of those
seven passages had been truncating between 6.3% and 38.4% of their travel
and had been tabulated against complete published values anyway. After
completion status and travel cutback were added, all seven complete, and the
dual-roller drop that the source reports changed into the correct direction
for the first time — though at −10.7% against the published −52%, far weaker
in magnitude. One of the seven then converged to a 96.7% strain and reported
itself complete, which is what prompted the material-table guard.

![**Figure 15.** The shroud region scheme at two offset depths, with the element count in each region printed above the panel. The bands are read from the artifact's own region column, so a region holding no elements leaves a visible gap rather than a value. The overall peak falls outside X2 in both cases shown.](figures/fig15_shroud_regions.png)

![**Figure 16.** Shroud offset depth. Top: the deformed pipe near the offset body at *V* = 0.75 D and *V* = 3.00 D, zoomed, with the gap between the roller line and the pipe centreline shaded — that gap is the mechanism. Bottom: deep-section strain against offset depth in all three published configurations. The rise is reproduced everywhere; the acceleration in configuration A is not.](figures/fig16_shroud_offset_depth.png)

**Table 7 — Shroud and shroud-plus-thick-pipe, detailed comparison.** Reference Study 1 TABLE XXXI/XXXIV (offset depth in three configurations), TABLE XXXII/XXXIII (deep-section and taper length) and TABLE XXXIX/XLI (a thick pipe inside the shroud). Strain is the X2 deep-section region except where the note says the peak fell elsewhere. **The source study publishes a bending moment only for TABLE XXXIX and XLI**; the rebuild moment is given for every case, as a prediction where there is nothing to compare it against.

| Table | Case | Varied | Published strain, % | Rebuild, % | Δ | Published moment, kN·m | Rebuild, kN·m | Δ | Note |
|---|---|---|---|---|---|---|---|---|---|
| XXXI-A | A-V0.75 | P_v_OD = 0.75 | 0.620 | 0.5239 | **-15.5%** | — | 1247.5 | — | X2; L1=10D L2=2.5D |
| XXXI-A | A-V1.00 | P_v_OD = 1 | 0.700 | 0.5973 | **-14.7%** | — | 1274.0 | — | X2 |
| XXXI-A | A-V1.50 | P_v_OD = 1.5 | 0.950 | 0.7332 | **-22.8%** | — | 1303.3 | — | X2 |
| XXXI-A | A-V2.00 | P_v_OD = 2 | 1.200 | 0.8820 | **-26.5%** | — | 1329.0 | — | X2 |
| XXXI-A | A-V2.50 | P_v_OD = 2.5 | 1.510 | 1.0338 | **-31.5%** | — | 1351.6 | — | X2 |
| XXXI-A | A-V3.00 | P_v_OD = 3 | 1.800 | 1.1852 | **-34.2%** | — | 1368.9 | — | X2 |
| XXXI-B | B-V1.00 | P_v_OD = 1 | 0.808 | 0.8685 | **+7.5%** | — | 1332.9 | — | X2; L1=5D L2=2.5D |
| XXXI-B | B-V1.50 | P_v_OD = 1.5 | 0.970 | 0.9822 | **+1.3%** | — | 1358.0 | — | X2 |
| XXXI-B | B-V2.00 | P_v_OD = 2 | 1.150 | 1.1410 | **-0.8%** | — | 1372.3 | — | X2 |
| XXXI-C | C-V1.00 | P_v_OD = 1 | 0.760 | 0.7187 | **-5.4%** | — | 1317.6 | — | X2; L1=10D L2=5D |
| XXXI-C | C-V1.50 | P_v_OD = 1.5 | 1.030 | 0.8389 | **-18.6%** | — | 1335.0 | — | X2 |
| XXXI-C | C-V2.00 | P_v_OD = 2 | 1.230 | 0.9580 | **-22.1%** | — | 1352.6 | — | X2 |
| XXXII-XXXIII | S2-1 | L1_OD = 2.5 | 0.780 | 0.8911 | **+14.2%** | — | 1327.1 | — | peak X2 |
| XXXII-XXXIII | S2-2 | L1_OD = 4 | 0.750 | 0.7353 | **-2.0%** | — | 1317.5 | — | peak X1 |
| XXXII-XXXIII | S2-3 | L1_OD = 10 | 0.760 | 0.7187 | **-5.4%** | — | 1317.6 | — | peak X1 |
| XXXII-XXXIII | S2-4 | L1_OD = 10 | 0.790 | 0.9089 | **+15.1%** | — | 1345.1 | — | peak X2; L2=1D |
| XXXII-XXXIII | S2-6 | L1_OD = 10 | 1.230 | 0.9580 | **-22.1%** | — | 1352.6 | — | peak X1; V=2D |
| XXXII-XXXIII | S2-7 | L1_OD = 25 | 0.660 | 1.0960 | **+66.1%** | — | 1342.4 | — | peak X2; V=2D |
| XXXII-XXXIII | S2-8 | L1_OD = 50 | 0.590 | 0.8553 | **+45.0%** | — | 1336.1 | — | peak X1; V=2D |
| XXXIX | TP5D | L_TP_OD = 5 | 0.952 | 0.8220 | **-13.7%** | 1405 | 1314.1 | **-6.5%** |  |
| XXXIX | TP10D | L_TP_OD = 10 | 1.260 | 1.2052 | **-4.3%** | 1555 | 1365.0 | **-12.2%** | overall peak in X1 |
| XLI | loc-X2 | TP_location = 2 | 0.901 | 0.8132 | **-9.7%** | 1362 | 1307.5 | **-4.0%** | catenary third |
| XLI | loc-X3 | TP_location = 3 | 0.744 | 0.6714 | **-9.8%** | 1310 | 1302.9 | **-0.5%** | midspan |
| XLI | loc-X4 | TP_location = 4 | 0.744 | 0.6811 | **-8.4%** | 1271 | 1287.5 | **+1.3%** | vessel third |

### 6.4 Externally attached structures

Externally attached cases test connector-driven load transfer: a frame bolted
to the pipe at discrete points, either above it (EA-ST, a top structure) or
below it (EA-SB, a base structure that also holds the pipe off the arc).
Strain is reported by fastening, after the source study's own scheme —
*X*~c~ within two diameters either side of a connector, *X*~i~ the interior
between two connectors, *X*~e~ outboard.

**The ordering the study exists to demonstrate is reproduced in five of the
six cases.** A frame bolted on at points concentrates strain at its
fastenings, leaves the pipe between them almost unstrained, and lets the
pipe outboard read the plain overbend: *X*~c~ > *X*~e~ ≫ *X*~i~. The middle
inequality holds in all five cases that have an interior, by factors of 9.2
to 17.5.

**EA-ST agrees on magnitude as well**, at −5.3% and +8.8%, both inside 10%.

**Where the peak sits is a mesh question, not a physics one.** In the
EA-ST case of Figure 17 the pipeline's worst element is at *x* = −10.026 m
and the connector it belongs to is at −9.639 m, 0.387 m away. That is not
a displaced peak: the element length here is 0.8128 m, so 0.387 m is the
midpoint of the element immediately adjacent to the connector — the
closest position at which a strain is reported at all. A point load
entering a beam produces its peak *at* the load, and a mesh of this
density can only resolve that to half an element. It is inside the *X*~c~
band, which is two diameters either side, by a factor of two. This is the
same resolution limit Section 6.3 shows for the shroud regions, in a
different place.

**Reference Study 2 publishes no bending moment at all**, for either
family. That is worth stating plainly rather than leaving as an absence:
by Section 6.0.1 the moment is the comparison least magnified by
plasticity, and the family with much the worst strain disagreement in this
paper is precisely the one for which that check cannot be made. The
rebuild's own moments for these cases exist — 1338 kN·m for the EA-ST case
of Figure 17 and 1429 kN·m for the EA-SB case of Figure 18 — but they are
predictions with no published counterpart, so they neither confirm nor
excuse what follows.

**EA-SB did not, and finding out why is the most instructive result in this
paper.** Its connector-region strain read −14.4% to −61.3% low, and the
*scatter* was the tell: one mechanism wrong by a geometry-dependent amount
looks like this, four independent errors do not. Five candidates were tested
and the fifth was the cause:

| Candidate | Outcome |
|---|---|
| Passage truncation | Eliminated. All six cases sweep 100% of their travel |
| Lay tension | Eliminated. Correcting 120 MT to the stated 100 MT moved every case 2–5 points further low and left the scatter intact |
| Transcription of the case tables | Eliminated. Every dimension and every published value audited against the source PDF; all match |
| The envelope offset of Section 6.0 | Eliminated. An envelope cannot read *below* a single position of the same case |
| The frame's stiffness *k*~B~ | Eliminated, and the way it was eliminated named the cause: *X*~c~ on F1 Case 1 is **identical to four decimal places** across *k*~B~ from 0.05 to 10. A frame carrying no load cannot have a stiffness that matters |
| **The contact load path** | **The cause.** A roller bearing on the structure applied its reaction to the PIPE directly beneath itself |

**What the defect was.** The contact constraint at every roller was written
against the pipeline's nodes, and an attached structure's depth entered the
solve only as a scalar lift added to the roller's target. The structure's own
nodes appeared in no contact constraint at all. So the reaction landed on the
pipe under the roller, the lever arm from the bearing point to the connector
had no path, and the frame — meshed, stiffened and tied to the pipe by its
connectors — carried nothing but its own weight. On F1 Case 1 at the position
where the deep section's leading edge sits on the roller, that roller carried
394 kN with a 1.000 m arm to the single connector, and the frame's own
bending moment was **7.1 kN·m, at that position and at every one of the 18
swept positions**. The pipe's moment peaked at the *roller*, 1.2 m from the
connector, where the published model puts the peak at the connector.

**The size of it was right before it was tried.** On the section's own
moment–curvature curve (§6.0.1), adding the missing 394 kN·m to the measured
1185 kN·m moves the section from 0.302% to 2.624% strain — because past yield
the curve is flat, a 33% moment change is an 8.7× strain change. The
published value is 2.30% against the 0.889% then being computed.

**What the correction did.** A station whose contact surface a structure owns
now bears on that structure's nodes, so the load crosses the frame as bending
and enters the pipe at the connectors. *X*~c~ moved to −7.3% to −21.2%, and
the spread across the four cases fell from 47 points to 14. *X*~i~, high by
+35.7% to +55.1%, became −5.2% to +27.2%. Nothing was fitted: the normal
target each station asks for is the same number as before, and only the node
it is applied to changed. EA-ST is untouched — a top structure is never
contacted — and plain pipe, thick pipe and shroud are bit-identical, which is
53 of the 57 comparisons unchanged.

**What is still open is *X*~e~, and it moved the wrong way**: from a scatter
of −16.7% to −45.5% to a uniform −54.9% to −57.5% across all four cases. A
disagreement that is the same size on four different geometries is a
definition rather than a physics error, and the *X*~e~ boundary is already
known to be contested — the source study's text says "pipeline outside the
structures" while its figures draw *X*~e~ running up to where *X*~c~ begins.
That is the next thread, and it is a narrower one than the family had before.

Three modelling choices remain open and are recorded rather than resolved:
the frame's top chord lies along the pipe axis where the source study's
analysis model has the pipeline itself as the top chord; *k*~B~ is applied to
each member rather than to the frame as a unit, so the assembled two-chord
frame is about 61 × *EI*~pipe~ where the label says 3.1; and the archetype
places the frame's top face on the pipe centreline, which makes the connector
zero-length. None of the three could change an answer while the frame carried
no load. All three can now.

Two of the published configurations use a **deadband** connector. These are
**refused rather than approximated**. A deadband needs an active set as well
as a co-rotating frame; implemented with the frame alone it would behave as
an always-closed connector, which is a different joint silently answering a
different question. A refusal that is recorded is a result; a substitution
that is not recorded is a defect.

![**Figure 17.** EA-ST F2 Case 1 — a top structure at *P*~c1~ = 10 D, *k*~T~ = 2.22, R = 85 m, 100 MT. The frame bears on the rollers and reaches the pipe only at its two connectors, which is the shielding the source study describes. Artifact `fig14_east_f2c1`; the envelope, 0.8866%, reproduces the ledger's 0.887%.](figures/fig17_east_deformed.png)

![**Figure 18.** EA-SB F2 Case 2 — a base structure at *P*~l1~ = 10 D, *P*~v~ = 2 D, *k*~B~ = 3.1, R = 85 m, 100 MT. The base stiffens the pipe and holds it off the arc at the same time, which is why it is mechanically unlike EA-ST. Artifact `fig15_easb_f2c2`, at the position it peaks on, 1.9744%; the case's reported *X*~c~ of 2.224% is the envelope over the whole passage, which no single position has to equal. This case is the *best* of the four EA-SB cases, at −7.3%.](figures/fig18_easb_deformed.png)

**Table 8 — EA-ST and EA-SB connector-region comparison.** Reference Study 2,
R = 85 m, 100 MT. *X*~c~ is the peak within two diameters of a connector.

| Family | Case | Published *X*~c~ | Rebuild *X*~c~ | Δ | Published *X*~e~ | Rebuild *X*~e~ | Δ |
|---|---|---|---|---|---|---|---|
| EA-ST | F2 Case 1 | 0.936% | 0.887% | **−5.3%** | 0.732% | 0.519% | −29.2% |
| EA-ST | F2 Case 2 | 1.410% | 1.534% | **+8.8%** | 1.021% | 0.669% | −34.5% |
| EA-SB | F1 Case 1 | 2.30% | 1.812% | **−21.2%** | 1.41% | 0.633% | −55.1% |
| EA-SB | F2 Case 1 | 2.24% | 2.014% | **−10.1%** | 1.45% | 0.654% | −54.9% |
| EA-SB | F2 Case 2 | 2.40% | 2.224% | **−7.3%** | 1.52% | 0.682% | −55.1% |
| EA-SB | F2 Case 3 | 2.53% | 2.251% | **−11.0%** | 1.60% | 0.680% | −57.5% |

*F1 Case 1 is the only row in which the rebuild's* X~e~ *exceeds its* X~c~,
*inverting the published ordering.*

---

## 7. What the benchmarks exposed

The benchmark campaign did more than generate comparison numbers. It exposed
five defects in the application-layer physics and workflow. **None was in
the solver kernel. None was found by a test, a type checker or a code
review. All five were found by a published number disagreeing with a
computed one**, and in three of the five the computed one had converged,
completed and printed without complaint.

**Table 9 — Defects exposed by benchmark validation**

| Defect | Effect | Correction | Lesson |
|---|---|---|---|
| Contact selected by owner label | Inline component body nodes could not bear on rollers, so a long component never engaged more than one | Select the contact chain by structural line, not by reporting label | A reporting label is not a physics label |
| Truncated passage compared to a complete published value | Five of seven shroud cases were tabulated against the published result having run 61.6% to 93.7% of their travel; nothing in the artifact said so | Completion status written into every artifact, and travel cut back between positions | Every result row needs completion evidence, carried on the row |
| Lay tension fixed to a material point | As the pipe moved through the passage the load stayed bolted to one piece of steel, leaving a free cantilever of travel length with 100 MT on its tip | Apply lay tension at a station, along that station's tangent | A moving-boundary load needs its coordinate system stated explicitly |
| Strain beyond the material table | A case converged to 96.7% strain and reported itself complete | A guard that refuses a converged position whose strain leaves the material data | Convergence is not validity |
| Source-study tension mismatch | All six externally attached cases were run at 120 MT; both source sections state 100 MT | Audit the source paper and re-run | Benchmark provenance must include the parameter block every case shares, not only the per-case table |

The last of these is the one worth dwelling on, because it is the one that no
amount of software discipline would have caught. The 120 MT default was not
a typo: it was carried over from the plain-pipe runners it was written from,
where 120 MT is correct. It was unfalsifiable inside the repository because
the source study was not *in* the repository — only its per-case tables had
been transcribed, and a per-case table is exactly what omits the shared
parameter block. The defect was found by reading the paper, and the paper
had to be supplied by the domain expert before it could be read.

These defects support the paper's central point. Application-level
engineering software can fail even when the underlying solver is sound. The
risk is not only a mathematical formulation error; it can be a contact-chain
definition, a load-coordinate interpretation, an incomplete passage or a
parameter nobody transcribed. LLMs can help find and fix such issues
quickly, but only if the workflow forces them to appear through benchmark
evidence.

![**Figure 19.** The validation-led defect discovery loop, and what it found. A re-run that moves a number nobody asked about is the signal, not a nuisance.](figures/fig19_defect_discovery_loop.png)

---

## 8. Simplified models for conceptual design

The rebuilt program also supports simplified inline-structure models. The
reduction replaces a detailed component with three engineering quantities:
an equivalent bending stiffness, an effective length, and a contact lift or
shroud offset. This is useful for conceptual design, because it allows fast
exploration without defining every structural detail, and for
machine-learning features, because it links complex geometry to a small set
of physical parameters.

**These are not external validation.** They are internal comparisons between
a detailed and a reduced representation inside the same program, against the
same benchmark cases. Nothing in this section is measured against a
published value.

### 8.1 What the reduction costs

Fifteen cases were run in both representations across three component
families. Over a factor of seven in stiffness ratio, the peak-strain error
of the one-parameter reduction stays inside ±4% for two of the three
families. That was the obvious thing to fear of such a reduction, and it is
not what happens.

**Table 10 — Simplified against detailed representation, peak strain**

| Family | Offset body? | n | Mean Δ | Band | One sign? |
|---|---|---|---|---|---|
| Thick pipe (GD-TP) | yes, covering | 9 | **−2.17%** | −3.3% to −1.0% | **yes, all low** |
| Top structure (EA-ST) | no | 2 | +1.50% | −0.8% to +3.8% | no |
| Base structure (EA-SB) | yes, non-covering | 3 | **+8.37%** | +6.5% to +10.2% | **yes, all high** |

*The thick-pipe family's 40 D case is excluded from its mean as a separate
outlier at +9.4%; it is the case in which the body and the pipeline have
stopped being two readings of one thing (Section 6.2).*

**Each family has its own one-signed signature, and they do not share one.**
A tight one-signed band within a family says there is one mechanism in that
family; it says nothing about which, and nothing that carries across. The
thick-pipe reduction reads about 2% low, the base-structure reduction about
8% high, and the top-structure reduction needs no correction at all. Those
are the usable numbers.

The same fifteen cases show the Section 6.0 split again, internally this
time: over the thick-pipe family the simplified **moment** scatters about
zero at −1.0% to +0.8% with a mean of +0.05%, while the **strain** is a
systematic offset, low in nine cases of nine.

### 8.2 Eliminating mechanisms, and what survives

Four candidate explanations have been proposed for the thick-pipe family's
offset and three have been eliminated by direct test:

| Candidate | Status |
|---|---|
| The shroud standing in for the original's cylinder | **Refuted.** The base-structure family also has one and biases the opposite way; one mechanism cannot be negative in one family and positive in another |
| The offset depth | **Eliminated.** Swept sevenfold, from 0.5 to 3.5 diameters of lift, the bias moves between +5.8% and +6.4% while the target itself moves by a factor of 2.6 |
| The stiffened span — that the reduction stiffens only between the connectors, where a real base bears along its whole length | **Eliminated as a sole cause.** The bias survives on the matched line where there is no base beyond the connectors at all, mean +4.8%, and it does not order by the overhang |
| **The load path** — the real roller bears on the *frame* and reaches the pipe only at its connectors, while the stand-in is clamped and transfers roller load continuously over 8.7 to 23.7 diameters | **The only one left** |

**Being the last candidate standing is a statement about the list, not about
the mechanism.** It is recorded here as such and is not claimed as a cause.
What makes this worth reporting is the shape of the evidence: a withdrawn
hypothesis, two sweeps designed to kill a candidate rather than to confirm
one, and a stated per-family correction that a conceptual designer can use
today while the mechanism remains open.

![**Figure 20.** What the reduction keeps and what it discards. The three retained quantities are enough to reproduce the moment; what is discarded is how the load reaches the pipe, and Section 8.2 is about what that costs.](figures/fig20_detail_to_simplified.png)

![**Figure 21.** Simplified against detailed. Left: all fifteen cases, with each family's mean drawn across it and the 40 D outlier hatched and excluded exactly as the ledger excludes it. Right: for the thick-pipe family, strain against moment — the moment is scatter about zero, the strain is an offset.](figures/fig21_simplified_accuracy.png)

---

## 9. Using the program to generate machine-learning training data

A validated analysis program is useful for more than answering one case at
a time. It is a **data source**, and the shortage of data is the reason
machine learning has made less progress in installation engineering than
the method's general success would suggest.

### 9.1 Why the data has to be generated

Overbend response is a strongly nonlinear function of several interacting
parameters — stinger radius, roller spacing, pipe diameter, wall thickness,
lay tension, and whatever inline structure is passing — and a designer at
concept stage wants an answer in seconds, not in the hour a full nonlinear
passage takes. That is a surrogate-modelling problem, and it needs training
data spanning the design space rather than clustered at the few points a
project happened to analyse.

Manually produced FEA data does not span it. Building a commercial-FEA
model of one configuration is a day of skilled work; varying it is more.
The consequence is familiar: a published study reports tens of cases
chosen to make a point, every one of them modelled by hand, and each is
valuable precisely because it was expensive. Both reference studies behind
this paper are of that kind — between them they publish 50 cases. Fifty
cases is enough to validate a program and far too few to fit a surrogate
over five interacting parameters.

**A validated program removes the cost and keeps the physics.** Once the
case definition is a set of numbers and the runner is a command, the
marginal cost of a case is machine time: the passages behind Section 6 run
in seconds to minutes each, so a run of over a thousand is an overnight
job on a few cores rather than a year of modelling. What the data then
inherits is the program's validation — its agreement, and its
disagreements, as recorded in Section 6 — rather than anyone's confidence
in it.

This is also where the LLM-assisted workflow pays off a second time. The
parameter sampler, the sharded runner, the result schema, the merge step
and the checks are all exactly the sort of well-specified, programming-heavy
task Section 10.2 identifies as the strength of the approach, and they are
what stands between a solver that can answer a case and a program that can
produce a dataset.

### 9.2 What the program has to record for the data to be usable

Generating cases is the easy half. A dataset is only usable for training if
every row carries enough to decide whether it should be trained on, and
this is a requirement on the *program*, not on the sampler. The rebuilt
program emits, for each case:

**Table 11 — What a generated case records**

| Group | What it carries | Why a surrogate needs it |
|---|---|---|
| Provenance | schema version, case identifier, build commit, timestamp | A row says which build produced it, so a dataset cannot silently mix two |
| Inputs | the swept parameters as given | The design axes |
| Settings | travel, sweep step, vessel spacing, mode, material, reporting window | What was held, and at what |
| **Mesh** | **element length actually used, and the rule that produced it** | Two meshes must never be averaged by accident |
| Derived features | curvature, roller pitch angle, total turn over the stinger, *D*/*t*, *EI*, sag/OD, nominal axial strain, yield strain and ratios | Physics the raw axes do not express; a model should not have to rediscover them |
| Targets | strain, bending moment and roller reaction at each reported station | The quantities to be predicted |
| Target detail | membrane-versus-bending split, local curvature, elements in the reporting window, the traverse position at which each target peaked, contact active/released flags, yield flags | So a target can be interrogated rather than only consumed |
| **Status** | **converged, passage complete, equilibrium residual, material-table validity, elapsed time, error text** | A refusal is data; an unlabelled failure is poison |

Three of those deserve emphasis because each was a decision the program had
to be changed to support.

**A refusal is a result.** A case that does not converge is kept, with its
reason, because the boundary of the valid domain is exactly what a
surrogate must not be asked to extrapolate across. Deleting failures
produces a dataset that looks clean and silently claims the whole space is
solvable.

**A measured zero is not a missing value.** A roller that lifts away from
the pipe carries zero reaction, and that zero is a physical fact. Writing a
blank would teach a model that the quantity is sometimes unknown when in
fact it is sometimes zero, and the two must be distinguishable in the file.

**Equilibrium is checked per row, not per batch.** The reactions reported
are required to balance the applied load on that case, so a row carries
evidence that its own numbers are consistent rather than inheriting a
batch-level assurance.

![**Figure 22.** The dataset pipeline. The validation anchors are the control: the same build that writes the dataset re-runs the published cases in the same batch, so the data and Section 6 are known to come from one program.](figures/fig22_ml_pipeline.png)

### 9.3 A pilot run, and what is deferred

A pilot study has been initiated on the simplest configuration — **plain
pipelay, no inline structure** — as a nested factorial over stinger radius,
roller spacing, pipe size, wall schedule and lay tension, giving
**about 1500 cases**, with the published plain-pipe cases re-run inside the
same batch as anchors.

**Its results are deliberately not reported here.** The dataset, the
surrogate fitted to it, the feature analysis and the mesh-resolution study
that the pilot provoked belong to a separate paper and are left to future
work. What the pilot establishes for the purposes of *this* paper is
narrower and is the point of the section: a validated application program,
built the way Sections 4 and 5 describe, can produce engineering data of
this volume as a by-product of having been built properly, and the
provenance and status fields in Table 11 are what make that data
trainable rather than merely abundant.

The natural extension, once plain pipelay is characterised, is the same
treatment for the inline-structure families of Section 6 — where the
design space is larger, the manual-modelling cost per case is higher, and
the shortage of data is correspondingly worse.

---

## 10. Discussion

### 10.1 Main engineering finding

An existing benchmarked nonlinear beam solver can be adapted into a
practical S-lay overbend analysis program, and the quality of the result is
not uniform across the quantities it reports. **Global bending moment is
reproduced to a median 2.3% and qualitative trends are reproduced almost
everywhere. Local peak strain is reproduced to a median 13.1% and is where
the remaining work is.** That split is consistent across four component
families, it appears again internally in the simplified-model comparison of
Section 8, and it points at strain recovery, mesh resolution, envelope
definition and region reporting rather than at the mechanics.

**Part of that split is not a defect at all, and Section 6.0.1 measures
how much.** Past yield the section's moment–curvature curve flattens, so a
relative difference in moment appears as a several-times larger relative
difference in strain; over this benchmark set the amplification runs from
1 to 13. The observed ratio of the two median disagreements, 6.1, falls
near the middle of that range, so the strain spread is close to what the
moment spread implies once plasticity is accounted for. **The practical
consequence is that the bending moment is the better conformance metric
for a problem in this regime**, and a strain-only comparison overstates
how far apart two models are.

That is a sufficiency argument, not an exoneration. Of the remaining
candidates, one is already quantified here: Section 6.3 shows region
reporting resolving to a single element, and in one configuration to none
at all. The other three — mesh resolution, the envelope against a single
position, and extreme-fibre against nominal strain — are named but not yet
measured, and measuring them is the most useful next experiment this paper
can point to. All three are measurable with the program as it stands.

### 10.2 Main LLM finding

The LLM was most useful where the task was well specified but
programming-heavy: building modules, refactoring scripts, adding runners,
preparing validation ledgers, creating tests and maintaining documentation.
It was less suitable as an independent judge of physics. The domain expert
still had to decide what the program should represent and what evidence
counted as validation.

The defect record of Section 7 sharpens that. **Five defects, none in the
solver, none found by a test, all five found by a published number
disagreeing with a computed one.** Three of them produced results that
converged, completed and printed without complaint, which is the specific
failure mode an LLM-assisted workflow should be expected to produce: code
that is syntactically clean, internally consistent, well tested against its
own assumptions, and answering a slightly different question than the one
asked. A test suite written by the same agent that wrote the code tests the
same misunderstanding twice.

There is a second observation, less comfortable. The single most consequential
correction in the campaign required the source paper to be read, and the
agent did not have it. For most of this project's life the two reference
studies were not in the repository at all — only their case tables had been
transcribed — and no control in Section 4.2 could have detected it. The
boundary of what the workflow can verify is the boundary of what has been
put inside it.

### 10.3 Generalisation beyond S-lay

The broader lesson is that benchmarked solvers can be customised for other
engineering situations using a similar workflow: lifting and rigging checks,
installation-aid assessment, simplified structural screening, pipeline free
spans, frame idealisation, concept-stage component assessment. The solver
provides the mathematical core; the domain expert defines the physical
idealisation; the LLM implements the application layer and its supporting
software; the published benchmark decides whether the result may be used.

This matters for engineering organisations. Many useful internal tools do
not require a new solver from first principles. They require careful
adaptation of existing validated methods into repeatable workflows. LLMs can
reduce the programming barrier for that adaptation, **provided the
benchmark gate exists before the first line of application code is
written** — because, as Section 7 shows, it is the gate and not the code
review that finds what is wrong.

![**Figure 23.** The generalised pattern. Solid: demonstrated here. Dashed: the same pattern, not yet done.](figures/fig23_generalised_pattern.png)

---

## 11. Limitations

1. **The validation is against the present author's own earlier published
   studies**, not against a commercial FE model produced independently for
   this paper. The comparison is a reproduction by an independently rebuilt
   program; it is not third-party validation, and the two sides share
   whatever modelling assumptions the earlier work made.
2. **Local peak strain disagreements remain unresolved in several families**,
   most sharply where the comparison is against arithmetic rather than
   against another FEA: the excess of local strain over pure bending is
   roughly twice the published value at all three diameters.
3. **The externally attached base-structure family read −14.4% to −61.3%
   low** on connector-region strain until a defect in the contact load path
   was found: a roller bearing on the structure was pushing the pipe
   beneath it, so the frame carried none of the reaction and the lever arm
   to its connectors had no path. Corrected, the family reads −7.3% to
   −21.2% and its spread falls from 47 points to 14. The region *outside*
   the connectors is now the open question, and the uniformity of its
   disagreement across four geometries points at the region boundary.
4. **Two published configurations are refused rather than computed**,
   because they need a deadband connector that is not implemented. They are
   absent from the comparison, not approximated into it.
5. **Some benchmark quantities are sensitive to mesh, region definition and
   envelope extraction.** The deep-section region holds a single element in
   nine of twelve shroud cases and none at all in one configuration.
6. **Mesh resolution has not been established for the benchmark cases
   reported here.** All of them are 16 in pipe, where the element length
   happens to equal twice the diameter, but no refinement study is
   presented for them and none of the Section 6 numbers carries a
   discretisation error bar.
7. **The simplified-model work is an internal comparison, not external
   validation**, and its surviving mechanism is the last candidate on a
   list rather than a demonstrated cause.
8. **The data-generation argument of Section 9 is a capability claim, not
   a result.** The pilot has been run; nothing about the quality of a
   surrogate fitted to it is demonstrated in this paper.
9. **The case study is one solver, one engineering domain, one domain
   expert and one LLM-assisted workflow.** Nothing here establishes how the
   result varies across any of those four.

---

## 12. Conclusions

This paper reframes LLM-assisted engineering software development as solver
*customisation* rather than solver *invention*. The nonlinear beam solver
and the plasticity capability were established in earlier benchmarked work.
The contribution here is the adaptation of that kernel into a practical
S-lay overbend program for pipelines and inline components, and the account
of what it took to make the result believable.

The rebuilt tool reproduces important benchmark behaviours: plain-pipe
radius trends, the analytical pure-bending limit to under 1%, short
thick-pipe component moments to −2.1% to +6.0%, multi-roller engagement
after a contact-chain correction, the monotonic rise of shroud strain with
offset depth in all three published configurations, and top-structure
connector-region response within 10%. Across all 57 published comparisons
the moment agrees to a median 2.3% and the strain to a median 13.1% — and
Section 6.0.1 shows those two numbers to be consistent with one another
once plasticity is accounted for, which is why the moment, not the strain,
is the conformance metric this paper recommends for problems in this
regime.

It also shows unresolved differences: local strain amplification roughly
twice the published rate against an analytical reference, no reproduction of
the published saturation of strain with component length, and
base-structure connector-region strain low by up to 61%. These open items
strengthen rather than weaken the methodological point. **Benchmark
comparison is what prevents LLM-assisted programming from becoming
unverified automation**, and in this study it was the only thing that did:
five defects, none in the solver, none caught by a test.

The same program is also a data source, and that is the second reason to
build one this way. Manually modelled FEA is expensive enough that the
published literature on this problem is measured in tens of cases, which
will not support a surrogate over the parameters that matter. A validated
program makes the marginal cost of a case machine time, and inherits its
credibility from the benchmark record rather than from anyone's confidence
in it — provided it records, per case, the provenance, the mesh, the
derived features and the convergence, completion and validity status that
make a row safe to train on. A plain-pipelay pilot of about 1500 cases has
been initiated on that basis; it is reported separately.

The broader conclusion is that domain experts can use LLMs to customise
existing benchmarked solvers into practical engineering tools with much less
direct programming burden. The expert does not need to implement every
software detail personally, but must still define the physics, select the
benchmarks, audit the inputs and judge the results. In this model the LLM is
a powerful programming layer around engineering judgement, not a replacement
for it.

---

## Appendix A — Reproducibility

Every number and every figure in this paper is regenerable from the
repository. This appendix says how.

**Table 12 — Environment and provenance**

| | |
|---|---|
| Repository | `Slay-Overbend-analysis-program.-Version-1.5` |
| Branch | `claude/program-rebuild-status-bya72s` |
| Python | 3.11.17 |
| NumPy / SciPy | 2.4.6 / 1.17.1 |
| Layered application modules / test modules / command-line tools | 40 / 46 / 31 |
| Regression tests, all passing | **828** |
| Section moment–curvature artifact | `rebuild/Papers/data/moment_strain.csv`, from the project's own `j2` curve |
| Validation ledger of record | `docs/validation/VALIDATION_v3.0_2026-10-06.md` |
| Defect and lesson register | `docs/BUILD_LESSONS.yaml`, 132 entries |
| Component and assembly layer | `rebuild/component_spec.py`, `rebuild/ils_builder.py` and `rebuild/fixtures/standard_ils_layouts.json` — mirrored from the upstream toolchain, hashed against a provenance file, never edited here |
| Pilot dataset (reported separately) | `surrogate/plain_dataset_v4.2.csv`, 1518 × 96, with a field-by-field schema and a results document beside it |

**Commands.**

| To regenerate | Run |
|---|---|
| The layer check | `python3 tools/check_layers.py` |
| The test suite | `python3 -m pytest rebuild/tests -q` |
| A published benchmark family | `python3 tools/study_table_x.py`, `…_xi`, `…_xx`, `…_xxiii`, `…_xxvi`, `…_xxxi`, `…_xxxii`, `…_xxxix`; `tools/study_f2.py` and `tools/study_easb_cases.py` for Reference Study 2 |
| The six deformed-case artifacts | `sh rebuild/Papers/emit_paper_profiles.sh` (~15 min) |
| Every figure in this paper | `python3 rebuild/Papers/make_figures.py` |
| Tables 5, 6 and 7 | `python3 rebuild/Papers/make_tables.py` |
| The moment–strain sensitivity artifact | `python3 rebuild/Papers/emit_moment_strain.py` |
| The benchmark transcription check | `python3 rebuild/Papers/check_benchmarks.py` |
| The ILS layout artifacts | `python3 rebuild/Papers/emit_ils_layout.py` |
| The pilot dataset | `python3 surrogate/make_plain_dataset_v4.py`, then `merge_shards.py`, then `make_csv_v4.py` |

**How the figures are constrained.** The figure script imports nothing from
the application package. It cannot solve, cannot build a scene and cannot
ask the model where a roller is; it reads committed CSV and JSONL artifacts
and matplotlib, and nothing else. A figure drawn by a program that re-solves
on every run cannot be checked and cannot be pointed at last week's result.
Under this split a wrong figure is either a wrong file or a wrong plotter,
and a reader can tell which. The generating half — the script that solves
the six benchmark passages and writes them down — is separate, committed,
and listed above.

**How the benchmark tables are constrained.** The per-case comparisons in
Tables 5, 6 and 7 are transcribed once, from the validation ledger, into
`rebuild/Papers/data/benchmarks.csv`. That file carries both the two values
being compared *and* the ledger's own stated difference, and
`check_benchmarks.py` recomputes the difference from the values and refuses
on a mismatch beyond rounding. All 80 differences reproduce. The tables and
the figures then read that one checked file, so a table and a figure in this
paper cannot disagree about a case.

**The six deformed-case artifacts reproduce their validated values.** Each
of the six passages behind Figures 10, 11, 13, 14 and 15 was run through the
same tool the validation campaign used, at the same sweep step, and returns
the ledger's number: 0.8470% against 0.8471%, 1.6418% against 1.6413% and
0.8866% against 0.887%. The EA-SB artifact is the one case where the figure's
number and the ledger's are different quantities rather than the same one —
1.9744% at the position the artifact peaks on, against a reported *X*~c~ of
2.224% enveloped over the passage. Two dimensions had to be
supplied explicitly to get there — a connector span and an assumed frame
width that the validation runners pass and the general-purpose emitter
defaults — which is a small, concrete instance of Section 7's last lesson.

**What is not in the repository.** The per-position geometry table of each
deformed-case artifact totals 67 MB and is excluded; it is regenerated by
the command above. The section, station and member tables *are* committed,
and they carry every strain, moment, region and roller position any figure
here quotes.

---

## Appendix B — Changes from v0.4 and v0.3

**Against v0.5:**

| | |
|---|---|
| **The EA-SB load path, §6.6** | A roller bearing on an attached structure applied its reaction to the PIPELINE's nodes, so the structure never carried it and the lever arm to the connectors had no path. The frame's own bending moment was 7.1 kN·m — its self-weight — at every one of 18 swept positions, against an R × arm of 394 kN·m. Corrected: a station whose contact surface a structure owns now bears on that structure's nodes. |
| **EA-SB results, Table 8** | *X*~c~ −14.4%…−61.3% → **−7.3%…−21.2%**, and the spread across the four cases 47 points → 14. *X*~i~ +35.7%…+55.1% → −5.2%…+27.2%. *X*~e~ moved the wrong way, from a scatter of −16.7%…−45.5% to a uniform −54.9%…−57.5%, which is now read as a region-boundary question rather than a physics one. |
| **The headline split, §6.0** | Strain median 14.1% → **13.1%**, 39% → **40%** inside 10%, over the same 57 comparisons. Moment unchanged at 2.3% and 91%, because the source study publishes no moment for this family. |
| **What did not move** | Plain pipe, thick pipe and shroud are bit-identical and EA-ST is untouched — 53 of the 57 comparisons. The regression tests were written before the change and pass on both sides of it. |
| **Figures redrawn** | 10 (dashboard), 9 (moment–strain sensitivity), 6 (placement) and 18 (EA-SB deformed), from re-emitted artifacts. |

**Against v0.4:**

| | |
|---|---|
| **New §6.0.1** | Why the bending moment is the better conformance metric. The section's moment–curvature curve is integrated fibre by fibre under the project's own material; past yield a 1% moment difference is a 1–13% strain difference over this benchmark set, and the observed ratio of the two median disagreements (6.1) falls near the middle of that range. New Figure 9 and a new table. Carried through §6.2, §6.3, §6.4, §10.1 and §12, and into the abstract. |
| **Moment added to Table 7** | The shroud table now carries the published moment and its difference where Reference Study 1 publishes one — the two shroud-plus-thick-pipe length cases and the three location cases, −12.2% to +1.3%. §6.4 states plainly that Reference Study 2 publishes no moment at all, so the family with the worst strain disagreement is the one that cannot be checked this way. |
| **Strain series split by body** | A profile's sections table holds the pipeline *and* each attached structure's own elements, with overlapping x ranges. v0.4's figures read it unfiltered, so a frame element falling between two pipe elements was drawn as part of the pipe's curve and fed into the colour field — which put apparent spikes either side of each EA-ST connector and made the peak look displaced from it. Each body is now its own series, and the colour field reads the pipeline wherever the pipeline is there. |
| **Strain contour over a thickened body** | A thickened body *replaces* the pipe over its span, so the pipeline has no elements under it and a pipeline-only colour field had a hole there — which an interpolator filled by joining the two junction peaks either side, painting the component at 0.85% and 1.64% when its own elements carry 0.08% and 0.11–0.28%. The lookup is now piecewise constant and layered: the pipe where the pipe exists, a body's own integration points where it does not. The strain panel's pipeline line is cut across the same span rather than ramped through it. Figures 13 and 14. |
| **Strain contour** | The pipeline and any inline component in Figures 13, 14, 17 and 18 are now coloured by extreme-fibre strain, on one shared scale per figure with a colour bar, in both the whole-stinger and the true-scale close-up panel. |
| **Legends moved out of the plots** | Every profile figure's legends now sit above their panel rather than inside it. Placed inside, the free corner depends on the case — on a 40 D component it was over the deck, on an EA-ST case over the frame — so outside is the only placement that cannot cover anything. |
| **Figures renumbered** | 1–23, sequential by appearance, after the insertion of Figure 9. |

**Against v0.3:**

| | |
|---|---|
| **Figures** | All 21 proposed figures generated or superseded; 22 appear, every one drawn from a committed artifact. No figure placeholder remains anywhere in the paper. |
| **Stinger figures corrected** | v0.3's stinger plots were **inverted**. The model's `+y` is DOWN and its `+x` points toward the vessel, so a correct figure inverts the vertical axis and negates nothing; v0.3 did the opposite of both. They are now drawn with the repository's own stinger plotter and its helpers, and a check in the figure script fails the build if the convention is lost again. |
| **Close-up views added** | Every deformed-case figure now carries a true-scale close-up of the component riding over a roller: equal aspect, the roller a circle of its stated radius, the pipe wall a ring, the component the body the assembly says it is. |
| **Attached-structure figures corrected** | The profile artifact's members table was written `r_roller + OD/2` = 0.5032 m below the frame the geometry table is in, so every EA figure drew the structure twice — once as its contact surface and once as a frame hanging half a metre below the pipe it is bolted to. Fixed at source in the reporting layer; no solved quantity moved, and both EA cases re-emitted to their unchanged ledger values. |
| **EA-SB figures corrected** | v0.4's "built versus placed" figure paired the SHIPPED archetype ($P_v$ = 4 D) with the SOLVED published case ($P_v$ = 2 D) and captioned them the same body. Both panels now carry the published F2 Case 2 dimensions. The layout panels also draw the pipe centreline as a labelled datum and mark $V$ and the lift $V-$OD/2 as measured quantities, so neither has to be inferred. |
| **New §5.1 and §5.2** | The component and assembly layer — how component definitions plus assembly rules become a validated 2D structural layout, how that layout is meshed and used to define the contact surface, and how it is placed in the lay model with the pipeline extended either side. Two new figures, both from the real builder. |
| **§9 cut back** | v0.3 reported the machine-learning dataset and its results. Those belong to a separate paper and are removed. §9 is now about the *capability*: why manually modelled FEA cannot supply training data at the needed volume, what a program must record for generated data to be trainable, and the statement that a ~1500-case plain-pipelay pilot has been initiated with results to follow. Four result figures and two result tables were removed with it. |
| **Tables** | Tables 5, 6 and 7 (per-case plain, thick-pipe and shroud comparisons) prepared and generated from a checked data file. All twelve are numbered by order of appearance, so v0.3's Table 5 (externally attached) is now Table 8 and its Table 6 (defects) is now Table 9. Table 4 corrected. |
| **Naming** | "Paper 1 / Paper 2" denoted two different pairs of works in v0.3. Replaced with Stage I / Stage II for the solver work and Reference Study 1 / 2 for the benchmarks, with a note at the front. |
| **New in §6.0** | The headline split — moment to a median 2.3%, strain to 13.1% — computed over all 57 comparisons. v0.3 reported family-by-family ranges only. |
| **Rewritten §8** | v0.3 described the simplified models qualitatively. Now carries the per-family bias (−2.17% / +1.50% / +8.37%), the refuted and eliminated mechanisms, and the two sweeps that eliminated them. |
| **New §10.2 paragraph** | The defect record, read as a statement about what an LLM-assisted workflow fails at. |
| **§11** | Expanded from 7 items to 9, with the self-validation caveat first. |
| **New appendices** | A, reproducibility and the figure/table constraints. B, this table. |
| **Disclosure added** | The reference studies and the knowledge-graph work are by the present author; stated at the front and as Limitation 1. |

---

## References

1. S. Manakkattil Sivaraman and J. Venkataramana Reddy, "Toward AI-Assisted
   Conceptual Design of Subsea Inline Structures: Classification and Strain
   Behaviour of Inline Components during S-Lay Installation,"
   *International Journal for Research in Applied Science and Engineering
   Technology*, vol. 14, no. VII, pp. 1127–, July 2026.
   doi:10.22214/ijraset.2026.84268. — *Reference Study 1; source of the
   plain-pipe, thick-pipe and shroud cases (TABLE X, XI, XX, XXI, XXIII,
   XXIV, XXVI, XXXI, XXXII, XXXIII, XXXIV, XXXIX, XLI).*
2. S. Manakkattil Sivaraman and J. Venkataramana Reddy, "Advancing
   AI-Assisted Conceptual Design of Subsea Inline Structures: Mechanical
   Behaviour of Pipeline-Mounted Structural Assemblies during S-Lay
   Installation," *International Journal for Research in Applied Science and
   Engineering Technology*, vol. 14, no. VIII, pp. 394–, August 2026.
   doi:10.22214/ijraset.2026.84577. — *Reference Study 2; source of the
   externally attached cases and the* X~c~ / X~i~ / X~e~ *region scheme.*
3. S. Sivaraman and J. V. Reddy, "Knowledge-Graph-Governed AI for
   Engineering Design: A Case Study in S-Lay Inline Structures," engrXiv
   preprint 8245, 16 September 2026.
   <https://engrxiv.org/preprint/view/8245>. — *The EDES component layer
   and EDAS assembly layer used in Section 5.1, and the rule records the
   builder's validators cite by name.*
4. Stage I — the nonlinear beam finite-element solver development.
   *Citation to be completed by the author.*
5. Stage II — the plasticity extension, Ramberg–Osgood and incremental J2.
   *Citation to be completed by the author.*

*Entries 4 and 5 are the author's own earlier solver work, referred to
throughout as Stage I and Stage II. Their bibliographic details are not
recorded in the repository and are left for the author to complete; no
number in this paper depends on them.*
