# Papers

Research-paper drafts about this program.

| File | What |
|---|---|
| `SLAY_Overbend_LLM_Paper_Draft_v0_3.docx` | draft v0.3, added 11 Oct 2026 |

## Why the drafts live here and nothing else does

This folder holds **writing about the program**, not writing that the program
reads. Nothing in `rebuild/slay/` or `tools/` imports from it and nothing
here is checked by a test, so a draft can be edited freely without a gate.

**It is not part of the mirror.** `rebuild/` is otherwise flat and its
`component_spec.py`, `ils_builder.py` and
`fixtures/standard_ils_layouts.json` are snapshots hashed against
`fixtures/mirror_provenance.json` and never edited (G7). This folder is ours,
sits beside them, and is excluded from all of that: `tools/check_layers.py`
only walks `rebuild/slay/**/*.py`, and the provenance file names its files
explicitly rather than enumerating a directory, so adding this changed
neither. Checked before it was added — `check_layers` clean at 40 modules and
the mirror tests green.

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
