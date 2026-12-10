"""entry -- layer 8. The outside world.

OWNS
  * Model file reader: YAML -> `data` schema objects -> `model` (spec
    section 4.5).
  * Results file writer and reader: one .npz for arrays plus a .json
    manifest (spec section 8.4).
  * CLI: `python -m frame3d run model.yaml`, `... view results/`,
    `... sheet results/ --case LC1`.

DOES NOT OWN
  * Any analysis logic. entry wires layers together; it decides nothing.

WORKFLOW: permitted.
"""
