"""post -- layer 6. Results a structural engineer reads.

OWNS
  * Member end forces in local axes: f = k (T u) - f_FEF.
  * Internal force diagrams N, Vy, Vz, T, My, Mz at stations along each
    member, by equilibrium from the i-end forces plus member loads (spec
    section 8.1). Not by interpolating the end forces -- that is wrong under
    any distributed load.
  * Displacements at stations (for the deformed shape), by element shape
    functions in local axes.
  * Section stress recovery at a station: sigma_x, tau, von Mises over the
    section mesh, from the six stress resultants, using sectionproperties
    (spec section 8.2).
  * Equilibrium check per load case: sum of reactions vs sum of applied.

DOES NOT OWN
  * Any rendering. `post` returns arrays; `viz` draws them.

WORKFLOW: permitted.
"""
