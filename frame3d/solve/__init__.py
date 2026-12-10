"""solve -- layer 5. Displacements and reactions.

OWNS
  * Linear static solve: factorise K_ff once (scipy.sparse.linalg.splu),
    back-substitute every load case (spec section 7.3).
  * Reactions R = K_rf U_f + K_rr U_r - F_r.
  * Combinations by linear superposition of load-case displacement vectors.
  * Solve diagnostics: singular K_ff (mechanism) is detected and reported
    with the offending DOFs, never returned as a garbage answer.

DOES NOT OWN
  * Anything per member. Member forces are `post`.

RESERVED for v2: linear buckling (K_g) and modal (M), both via eigsh.
WORKFLOW: permitted -- this is the first layer that runs a sequence.
"""
