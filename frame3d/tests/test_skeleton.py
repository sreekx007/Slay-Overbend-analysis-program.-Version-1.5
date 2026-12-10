"""F0 skeleton tests -- the structure exists and the linter guards it.

Nothing here tests a number; there are no numbers yet. What is tested is
that the three rules in `frame3d/_layers.py` are live:

  * the layer order (inner may not import outer),
  * independence from the slay code (FORBIDDEN_ROOTS),
  * third-party confinement (THIRD_PARTY_MIN_LAYER),

and, for each, that the linter can be made to FAIL. A linter test that only
ever sees a clean tree cannot tell a working linter from a no-op one -- the
same reasoning as `rebuild/tests/test_smoke.py::test_layer_linter_catches_
violation`.
"""

from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import pytest

from frame3d import _layers

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / 'frame3d'
LINTER = REPO / 'tools' / 'check_layers.py'


# --------------------------------------------------------------------------
# Structure
# --------------------------------------------------------------------------

def test_registry_matches_directories():
    """Every declared layer is a directory and every layer-looking directory
    is declared. A directory the registry does not know is a directory the
    linter silently skips."""
    dirs = {p.name for p in PKG.iterdir()
            if p.is_dir() and (p / '__init__.py').exists()}
    assert dirs == set(_layers.LAYERS)


def test_layer_order_is_the_spec_order():
    assert _layers.LAYERS == (
        'data', 'section', 'model', 'element', 'assemble',
        'solve', 'post', 'viz', 'entry')


@pytest.mark.parametrize('layer', _layers.LAYERS)
def test_layer_imports_and_states_its_contract(layer):
    """Each layer imports cleanly with no third-party dependency (it has no
    code yet) and carries its contract in its docstring."""
    mod = importlib.import_module(f'frame3d.{layer}')
    doc = mod.__doc__ or ''
    assert doc.startswith(f'{layer} -- layer {_layers.LAYER_INDEX[layer]}.')
    assert 'OWNS' in doc


def test_confined_layers_exist():
    for pkg, layer in _layers.THIRD_PARTY_MIN_LAYER.items():
        assert layer in _layers.LAYER_INDEX, pkg


def test_layer_of_module():
    assert _layers.layer_of_module('frame3d.post.stress') == 'post'
    assert _layers.layer_of_module('frame3d') is None
    assert _layers.layer_of_module('slay.solve.newton') is None
    assert _layers.layer_of_module('numpy') is None


# --------------------------------------------------------------------------
# Linter -- passes clean, and fails on each kind of violation
# --------------------------------------------------------------------------

def _run_linter():
    return subprocess.run([sys.executable, str(LINTER)],
                          capture_output=True, text=True)


def test_linter_passes_clean():
    r = _run_linter()
    assert r.returncode == 0, r.stdout + r.stderr
    assert 'frame3d OK' in r.stdout


@pytest.mark.parametrize('layer, source, expect', [
    # rule 0 -- inner layer importing an outer one
    ('element', 'from frame3d.post import stress  # noqa\n',
     'is an OUTER layer'),
    ('element', 'from ..solve import linear  # noqa\n',
     'is an OUTER layer'),
    # rule 1 -- independence from the slay code
    ('post', 'import nlfea_v4  # noqa\n', 'may not import'),
    ('entry', 'from slay.solve import newton  # noqa\n', 'may not import'),
    # rule 2 -- third-party confinement
    ('post', 'import pyvista as pv  # noqa\n', 'is confined to'),
    ('model', 'import matplotlib.pyplot as plt  # noqa\n', 'is confined to'),
    ('data', 'from sectionproperties.pre import Geometry  # noqa\n',
     'is confined to'),
])
def test_linter_catches_violation(layer, source, expect):
    probe = PKG / layer / '_violation_probe.py'
    probe.write_text(source)
    try:
        r = _run_linter()
    finally:
        probe.unlink()
    assert r.returncode == 1, r.stdout + r.stderr
    assert 'LAYER VIOLATIONS in frame3d' in r.stdout
    assert expect in r.stdout


@pytest.mark.parametrize('layer, source', [
    ('viz', 'import pyvista as pv  # noqa\n'),
    ('section', 'from sectionproperties.pre import Geometry  # noqa\n'),
    ('post', 'from sectionproperties.analysis import Section  # noqa\n'),
    ('post', 'from frame3d.element import frame  # noqa\n'),
    ('data', 'import numpy as np  # noqa\n'),
])
def test_linter_allows_legal_import(layer, source):
    """The rules must not over-reach either: a linter that blocks legal
    imports gets switched off, which is worse than no linter."""
    probe = PKG / layer / '_legal_probe.py'
    probe.write_text(source)
    try:
        r = _run_linter()
    finally:
        probe.unlink()
    assert r.returncode == 0, r.stdout + r.stderr


def test_importing_frame3d_loads_no_slay_code():
    """Import every layer in a fresh interpreter and confirm that no
    forbidden top-level module ended up in sys.modules.

    The linter proves no frame3d file NAMES a forbidden module; this proves
    nothing reaches one indirectly either (an import hook, a re-export, a
    plugin). Run in a subprocess so modules other tests loaded do not mask
    the answer.
    """
    code = (
        'import importlib, sys\n'
        'from frame3d import _layers\n'
        'for l in _layers.LAYERS:\n'
        '    importlib.import_module("frame3d." + l)\n'
        'bad = sorted(m for m in sys.modules\n'
        '             if m.split(".")[0] in _layers.FORBIDDEN_ROOTS)\n'
        'print(",".join(bad))\n')
    r = subprocess.run([sys.executable, '-c', code], cwd=REPO,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == ''
