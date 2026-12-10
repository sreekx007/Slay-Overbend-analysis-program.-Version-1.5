"""section -- layer 1. Cross sections: properties and the section mesh.

OWNS
  * The section library: I/H, channel, angle, RHS/SHS, CHS/pipe, solid
    rectangle and circle, plate-built (welded) I, and custom polygon with
    holes (spec section 5.2).
  * Section properties used by the element: A, Iy, Iz, Iyz, J, Iw, shear
    areas Asy and Asz, centroid, shear centre. Computed with
    sectionproperties (a 2D FE analysis of the section), never by
    closed-form shortcut for J or shear areas -- closed forms for those are
    approximations whose error depends on the shape.
  * The section MESH, kept with the section, because `post` needs it again
    for stress recovery and `viz` needs its outline for extrusion.

AXES (spec section 4.3): section plane coordinates (xs, ys) map to member
local (y, z). The out-of-plane axis xs x ys is member local x. Moments
therefore map component-for-component: Mxx_s = My, Myy_s = Mz, Mzz_s = T.

DOES NOT OWN
  * Where a section sits in space (that is `model`), or what forces act on
    it (that is `post`).

THIRD-PARTY: sectionproperties and shapely are first allowed here.
WORKFLOW: forbidden.
"""
