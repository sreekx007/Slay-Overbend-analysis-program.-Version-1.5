"""element -- layer 3. One member in isolation.

OWNS
  * The 12x12 local stiffness of a two-node Timoshenko frame element,
    DOF order (u, v, w, rx, ry, rz) at i then at j (spec section 6.1).
    Phi_y = 12 E Iz / (G Asy L^2), Phi_z = 12 E Iy / (G Asz L^2); Phi = 0
    recovers Euler-Bernoulli exactly, which is how the EB option is
    provided -- one element, not two.
  * The 12x12 transformation from the 3x3 direction-cosine matrix.
  * End releases by static condensation (spec section 6.3).
  * Rigid end offsets by the rigid-link transformation (spec section 6.4).
  * Fixed-end forces for member loads (spec section 6.5).

DOES NOT OWN
  * Global DOF numbering or any knowledge of other members.

FRAME: member local (x, y, z) in, global out via T.
WORKFLOW: forbidden. Pure functions of one member.
"""
