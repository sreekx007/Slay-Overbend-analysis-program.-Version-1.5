"""data -- layer 0. Units, materials, the input schema.

OWNS
  * Unit system. SI throughout the core: N, m, Pa, kg, rad. No unit
    conversion happens below `viz`; display units are a presentation choice
    (spec section 4.1).
  * `Material` -- E, G (or nu), rho, name. Linear elastic, isotropic.
  * The input schema: the dataclasses a YAML model file is parsed INTO, and
    the validation of their values. Parsing the file itself is `entry`.

DOES NOT OWN
  * Any geometry, any section shape, any matrix.

FRAME: none. Plain values only.
WORKFLOW: forbidden. Nothing here calls anything.
"""
