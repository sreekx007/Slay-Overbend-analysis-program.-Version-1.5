"""viz -- layer 7. Everything that draws.

OWNS (spec section 8.3)
  * 3D viewer (PyVista): wireframe, members extruded with their true section
    outline, deformed shape, force diagrams, stress contours on the
    extruded surface. HTML export of a scene.
  * 2D viewer, option A: PyVista 2x2 -- plan, front elevation, side
    elevation, isometric -- parallel projection, cameras locked to their
    axis, zoom and shared-axis pan synchronised across the three
    orthographic views. Grid-line slab filter.
  * Report sheets, option B: matplotlib, three projected views on one sheet,
    PNG and PDF.
  * Section stress panel: 2D contour of one section at one station.

DOES NOT OWN
  * Any number that is not already in a `post` result. If viz needs a
    quantity, post computes it.

THIRD-PARTY: pyvista, pyvistaqt, vtk, Qt bindings, trame and matplotlib are
first allowed here. No layer below may import them (linter rule 2), so the
solver stays headless.
WORKFLOW: permitted.
"""
