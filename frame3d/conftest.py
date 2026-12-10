"""Put the repo root on sys.path so `import frame3d` works under pytest.

Only the repo root, deliberately. `rebuild/` is NOT added: frame3d must not
be able to import the slay code by accident during a test any more than in
production (linter rule 1, `frame3d/_layers.py`). A test that needed
`rebuild/` on the path would be a test that frame3d depends on slay.
"""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
