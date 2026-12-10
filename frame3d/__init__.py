"""frame3d -- linear elastic 3D frame analysis with beam elements.

Spec: docs/frame3d/FRAME3D_SPEC.md. Task cards: section 9 of that spec.

Nine layers, inner to outer (registry: `frame3d/_layers.py`):

    data -> section -> model -> element -> assemble -> solve -> post
         -> viz -> entry

frame3d is independent of the slay code in this repository: it imports
nothing from `rebuild/` or from the reference programs at the repo root.
`tools/check_layers.py` enforces both the layer order and that separation.

Status: F0 skeleton. No layer contains an implementation yet.
"""

__version__ = '0.0.0'
