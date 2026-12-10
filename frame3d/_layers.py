"""frame3d/_layers.py -- the layer registry that `tools/check_layers.py` reads.

Same rule, same mechanism as `rebuild/slay/_layers.py`:

    a module in layer n may import from layer m only where m <= n

Layer membership is declared here, not encoded in directory names, and the
linter is what makes the declaration binding. Nothing at runtime reads this
file.

frame3d adds two rules that slay does not need, both enforced by the same
linter (spec docs/frame3d/FRAME3D_SPEC.md section 3):

1. INDEPENDENCE. frame3d is a separate program, not a client of the slay
   code. It may not import the slay package, the frozen 2D kernel
   `nlfea_v4`, or any of the reference programs at the repo root. The 2D
   kernel is 3 DOF per node and frozen under guardrail G6; borrowing from it
   would couple a 3D elastic solver to a 2D nonlinear one and to a freeze
   that has nothing to do with frame3d. Patterns may be copied by hand;
   imports may not.

2. THIRD-PARTY CONFINEMENT. Heavy optional libraries are confined to the
   layers that need them, so that everything up to and including `post` runs
   headless with numpy + scipy + sectionproperties only. A solver run on a
   server, in CI, or inside a batch study must never pull in VTK or Qt just
   because some module near the bottom imported a plotting helper.

To add a layer: insert it in LAYERS at the right depth. Order IS the rule;
the index is derived, never written down twice.
"""

from __future__ import annotations

LAYERS = (
    'data',       # units, materials, input schema -- plain values, no maths
    'section',    # section library; properties; section mesh for stress
    'model',      # nodes, members, local axes, releases, supports, loads
    'element',    # 12x12 Timoshenko frame element; transforms; FEFs
    'assemble',   # DOF numbering, sparse global K and F, BC partition
    'solve',      # linear static solve; load cases and combinations
    'post',       # end forces, station diagrams, section stress recovery
    'viz',        # 3D viewer, 2x2 orthographic viewer, report sheets
    'entry',      # CLI, results file IO
)

LAYER_INDEX = {name: i for i, name in enumerate(LAYERS)}

PACKAGE = 'frame3d'


# Rule 1 -- top-level module names frame3d may never import, from any layer.
FORBIDDEN_ROOTS = (
    'slay',                    # the rebuild package
    'nlfea_v4',                # frozen 2D NL kernel (G6)
    'slay_overbend_v1_50',     # reference programs at the repo root
    'slay_sliding_v0_4',
    'slay_landing_v0_1',
    'dnv_lcc_strain_calc',
    'config',                  # mirrored flat modules in rebuild/
    'component_spec',
    'ils_builder',
)


# Rule 2 -- third-party top-level packages and the LOWEST layer allowed to
# import each. A package absent from this table is unrestricted (numpy,
# scipy, yaml, stdlib).
#
# sectionproperties sits at `section` because the section layer is the only
# place that builds a section mesh; `post` uses it again for stress
# recovery, which the "lowest layer" form permits.
THIRD_PARTY_MIN_LAYER = {
    'sectionproperties': 'section',
    'shapely':           'section',
    'matplotlib':        'viz',
    'pyvista':           'viz',
    'pyvistaqt':         'viz',
    'vtk':               'viz',
    'vtkmodules':        'viz',
    'qtpy':              'viz',
    'PyQt5':             'viz',
    'PyQt6':             'viz',
    'PySide6':           'viz',
    'trame':             'viz',
}


def layer_of_module(name: str) -> str | None:
    """Layer for a fully-qualified module name, or None if it is not ours.

    Only `frame3d.<layer>.<mod>` is ours. frame3d has no flat external
    modules -- that is what rule 1 guarantees.
    """
    parts = name.split('.')
    if parts[0] == PACKAGE and len(parts) > 1 and parts[1] in LAYER_INDEX:
        return parts[1]
    return None
