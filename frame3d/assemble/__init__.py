"""assemble -- layer 4. Many members into one system.

OWNS
  * Global DOF numbering: 6 per node, node order after optional reverse
    Cuthill-McKee renumbering (spec section 7.1).
  * Sparse global stiffness K (COO build, CSR result) and load vector F per
    load case, including equivalent nodal loads from member FEFs.
  * Support springs added to K.
  * Boundary conditions by PARTITION into free and restrained sets, not by
    penalty (spec section 7.2). The 2D kernel uses penalty; frame3d does not,
    so that reactions come out exactly rather than as penalty * small number.

DOES NOT OWN
  * Solving. Assembly returns the partitioned system; `solve` factorises it.

WORKFLOW: forbidden.
"""
