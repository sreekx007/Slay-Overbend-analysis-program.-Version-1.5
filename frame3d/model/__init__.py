"""model -- layer 2. The structural model as the engineer describes it.

OWNS
  * Node (id, x, y, z), Member (id, node_i, node_j, section, material,
    orientation, releases, rigid end offsets), Support (per-DOF fixity or
    spring stiffness, prescribed displacement), LoadCase, Combination.
  * Member local axes (spec section 4.2): x from node i to node j; the
    reference vector lies in the local x-z plane; optional roll angle about
    x applied afterwards. Default reference vector is global Z, or global X
    for a member within 1e-6 rad of vertical.
  * Model validation: dangling nodes, zero-length members, duplicate ids,
    a release pattern that makes a member a mechanism.

DOES NOT OWN
  * Any stiffness. A Member knows its geometry and its section; it does not
    know its 12x12 matrix. That is `element`.

FRAME: global (X, Y, Z), Z up, right-handed.
WORKFLOW: forbidden.
"""
