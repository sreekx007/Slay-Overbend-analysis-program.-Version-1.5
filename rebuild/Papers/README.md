# Papers

Research-paper drafts about this program.

| File | What |
|---|---|
| `SLAY_Overbend_LLM_Paper_Draft_v0_4.docx` | **current draft**, 11 Oct 2026. 43 pages, 24 figures, 13 tables, no placeholders |
| `SLAY_Overbend_LLM_Paper_Draft_v0_4.md` | the source the `.docx` is built from. **Edit this, not the `.docx`** |
| `SLAY_Overbend_LLM_Paper_Draft_v0_3.docx` | draft v0.3, added 11 Oct 2026. Superseded; kept unchanged |
| `make_figures.py` | every figure, drawn from committed artifacts. Imports nothing from `slay` |
| `make_tables.py` | the three per-case comparison tables, from `data/benchmarks.csv` |
| `check_benchmarks.py` | re-derives every delta in `data/benchmarks.csv` from the two values it compares |
| `emit_paper_profiles.sh` | solves the six deformed-case passages and writes them down. The generator half |
| `data/benchmarks.csv` | the 57 published comparisons, transcribed once from the validation ledger |
| `data/simplified.csv` | the 15 detailed-vs-simplified comparisons, from ledger section 6 |
| `data/profiles/` | the six solved passages. The geometry table is `.gitignore`d at 67 MB and is regenerated |
| `figures/` | 24 PNGs at 300 dpi, all regenerable |
| `tables.md` | generated; spliced into the paper source |

## Rebuilding the draft

```sh
sh  rebuild/Papers/emit_paper_profiles.sh     # ~15 min, only if profiles are missing
python3 rebuild/Papers/check_benchmarks.py    # must pass before anything below
python3 rebuild/Papers/make_figures.py
python3 rebuild/Papers/make_tables.py > rebuild/Papers/tables.md
cd rebuild/Papers && pandoc SLAY_Overbend_LLM_Paper_Draft_v0_4.md \
    -o SLAY_Overbend_LLM_Paper_Draft_v0_4.docx --toc --toc-depth=2 --resource-path=.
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
