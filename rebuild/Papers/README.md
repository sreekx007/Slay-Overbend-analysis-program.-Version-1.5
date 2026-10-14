# Papers

Research-paper drafts about this program.

| File | What |
|---|---|
| `SLAY_Overbend_LLM_Paper_Draft_v0_6.docx` | **current draft**, 14 Oct 2026. 51 pages, 23 figures, 12 tables. Carries the EA-SB contact load-path correction (tracker item 29, L135) |
| `SLAY_Overbend_LLM_Paper_Draft_v0_6.md` | the source the current `.docx` is built from. **Edit this, not the `.docx`** |
| `SLAY_Overbend_LLM_Paper_Draft_v0_5.docx` | draft v0.5, 11 Oct 2026. Superseded; kept unchanged |
| `SLAY_Overbend_LLM_Paper_Draft_v0_5.md` | the source v0.5 was built from. Superseded by v0.6 |
| `SLAY_Overbend_LLM_Paper_Draft_v0_4.*` | draft v0.4. Superseded; kept unchanged |
| `SLAY_Overbend_LLM_Paper_Draft_v0_3.docx` | draft v0.3, added 11 Oct 2026. Superseded; kept unchanged |
| `make_figures.py` | every figure, drawn from committed artifacts. Imports nothing from `slay` |
| `make_tables.py` | the three per-case comparison tables, from `data/benchmarks.csv` |
| `check_benchmarks.py` | re-derives every delta in `data/benchmarks.csv` from the two values it compares |
| `emit_paper_profiles.sh` | solves the six deformed-case passages and writes them down. The generator half |
| `emit_ils_layout.py` | builds the ILS archetypes and samples each one's section and contact surface. The generator half for Section 5.1 |
| `emit_moment_strain.py` | integrates the benchmark section under the project's own `j2` curve and writes the moment–curvature and the strain/moment amplification. The generator half for Section 6.0.1 |
| `data/benchmarks.csv` | the 57 published comparisons, transcribed once from the validation ledger |
| `data/simplified.csv` | the 15 detailed-vs-simplified comparisons, from ledger section 6 |
| `data/profiles/` | the six solved passages. The geometry table is `.gitignore`d at 67 MB and is regenerated |
| `data/moment_strain.csv` | the section's moment–curvature curve and the amplification A = (δε/ε)/(δM/M), 164 points |
| `data/layouts/` | four ILS archetypes as built: section and contact surface sampled at 601 positions, bodies, connector slots, and the builder's own findings |
| `figures/` | 27 PNGs at 300 dpi, all regenerable. Figures 1-23 are the paper's; 80-83 are the pilot-dataset results, generated and kept but deliberately NOT in this draft |
| `tables.md` | generated; spliced into the paper source |

## Rebuilding the draft

```sh
sh  rebuild/Papers/emit_paper_profiles.sh     # ~15 min, only if profiles are missing
python3 rebuild/Papers/emit_ils_layout.py     # seconds
python3 rebuild/Papers/emit_moment_strain.py  # seconds
python3 rebuild/Papers/check_benchmarks.py    # must pass before anything below
python3 rebuild/Papers/make_figures.py
python3 rebuild/Papers/make_tables.py > rebuild/Papers/tables.md
cd rebuild/Papers && pandoc SLAY_Overbend_LLM_Paper_Draft_v0_6.md \
    -o SLAY_Overbend_LLM_Paper_Draft_v0_6.docx --toc --toc-depth=2 --resource-path=.
```

**Do not pass `--reference-doc=...v0_3.docx`.** That draft carries no usable
Word table style, and pandoc silently renders every table as a column of
single-cell paragraphs. It was tried; the output is unreadable.

**The table of contents is a Word field.** It is empty until Word populates
it, which happens on open or on F9. A PDF converted by LibreOffice shows it
blank; that is the converter, not the document.

## Why the drafts live here and nothing else does

This folder holds **writing about the program**, not writing that the program
reads. Nothing in `rebuild/slay/` or `tools/` imports from it and no pytest
collects from it, so a draft can be edited freely without a gate.

That is not the same as unchecked. `check_benchmarks.py` re-derives all 80
differences in `data/benchmarks.csv` from the two values each compares and
refuses on a mismatch beyond rounding, and it is a precondition of the
rebuild above rather than a test the suite runs for you. Run it after any
edit to that file.

**It is not part of the mirror.** `rebuild/` is otherwise flat and its
`component_spec.py`, `ils_builder.py` and
`fixtures/standard_ils_layouts.json` are snapshots hashed against
`fixtures/mirror_provenance.json` and never edited (G7). This folder is ours,
sits beside them, and is excluded from all of that: `tools/check_layers.py`
only walks `rebuild/slay/**/*.py`, and the provenance file names its files
explicitly rather than enumerating a directory, so adding this changed
neither. Checked before it was added — `check_layers` clean at 40 modules and
the mirror tests green. (The package has since grown to 42; the point
stands — adding this folder moved neither count.)

## Where the numbers in a draft should come from

Not from a draft's own memory. Every figure quoted about this program has a
source of record, and these are the ones to cite:

| Claim | Source of record |
|---|---|
| a published-case comparison | `docs/validation/VALIDATION_v3.0_2026-10-06.md` — versioned and dated, because a configuration ruling moves every number at once |
| why a thing is built the way it is | `docs/BUILD_LESSONS.yaml`, by `L` number |
| what was tried and failed | `docs/TRIAL_LOG.yaml` |
| the machine-learning dataset | `surrogate/RESULTS_plain_surrogate_v4.md`, and its stated limits in §7 and §10 |
| the toolchain and the layering | `docs/TOOLCHAIN.md` |

A paper that restates a number without naming which of these it came from is
the failure mode the registers exist to prevent.

## The one convention that must not be lost

The model's **`+y` is DOWN** and its **`+x` points toward the vessel**. A
stinger figure therefore inverts its vertical axis and negates nothing: the
stinger tip lands on the left, the vessel on the right, the starboard view.

v0.3 of these figures negated `x` AND left `y` alone, which inverted every
stinger plot into something that looked entirely plausible. `make_figures.py`
now imports its drawing helpers from `tools/plot_from_schema.py` — the
repository's own stinger plotter, which owns these conventions — and
`_assert_down()` fails the build if the stinger end is ever drawn
shallower than the deck.

## Figure conventions worth not relearning

**Legends sit ABOVE their panel, never inside it.** Placed inside, the free
corner depends on the case: on a 40 D component it fell over the deck, on
an EA-ST case over the frame. Outside, nothing can be covered.

**The strain contour is one scale per figure.** `strain_at()` builds a
single interpolator from the sections table and every panel of that figure
colours from it, so a point on the whole-stinger panel and the same point
in the close-up are the same number. It is the strain AT THE ENVELOPE
POSITION, not an envelope over the traverse.
