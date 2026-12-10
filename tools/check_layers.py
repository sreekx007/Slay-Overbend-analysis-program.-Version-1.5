#!/usr/bin/env python3
"""check_layers.py -- enforce the layer dependency rule.

    a module in layer n may import from layer m only where m <= n

Decision D1 put layer membership in a registry (`slay/_layers.py`) rather
than in directory names, which means nothing about a wrong import LOOKS
wrong. This script is the compensation: it turns the rule into a test that
fails, rather than a convention a reviewer has to hold in mind.

It reads imports statically with `ast` -- it never imports the modules it
checks, so a module with a missing third-party dependency or an expensive
import still gets linted.

Imports it cannot place -- stdlib, numpy, pytest -- are IGNORED rather than
guessed at. A guess here would either wave through a real violation or
block a legitimate import, and both are worse than declaring the module in
`EXTERNAL_LAYER` when it genuinely belongs to a layer.

TWO PACKAGES (from 10 Dec 2026). The linter now checks every package listed
in PACKAGES below:

  * `slay`    -- rebuild/slay, registry rebuild/slay/_layers.py. Checked
                 exactly as before; the layer rule only.
  * `frame3d` -- frame3d/, registry frame3d/_layers.py. The layer rule, plus
                 the two rules that registry declares: no import of the slay
                 code or the reference programs (FORBIDDEN_ROOTS), and heavy
                 third-party packages only at or above a named layer
                 (THIRD_PARTY_MIN_LAYER). A registry that does not declare
                 those names simply does not get those checks, which is why
                 slay's behaviour is unchanged.

Each registry is loaded from its file path rather than imported by package
name. Both registries live in packages that would otherwise have to be put
on sys.path together, and loading by path keeps one package's import
machinery from ever touching the other's.

Exit code 0 = clean, 1 = violations found (listed), 2 = a tree could not
be read at all.
"""

from __future__ import annotations

import ast
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

REPO = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Package:
    name: str           # top-level import name, e.g. 'slay'
    root: Path          # the package directory
    import_base: Path   # directory that is on sys.path for this package
    remedy: str         # where to read when a violation is reported


PACKAGES = (
    Package('slay', REPO / 'rebuild' / 'slay', REPO / 'rebuild',
            'docs/SLAY_BUILD_INSTRUCTION.md section 2.2'),
    Package('frame3d', REPO / 'frame3d', REPO,
            'docs/frame3d/FRAME3D_SPEC.md section 3'),
)


def load_registry(pkg: Package) -> ModuleType:
    """Load <pkg>/_layers.py by path, without importing the package."""
    path = pkg.root / '_layers.py'
    spec = importlib.util.spec_from_file_location(
        f'_check_layers_registry_{pkg.name}', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def module_name_of(path: Path, import_base: Path) -> str:
    """Dotted name for a file inside a package, e.g. slay.model.mesh."""
    rel = path.relative_to(import_base).with_suffix('')
    parts = list(rel.parts)
    if parts[-1] == '__init__':
        parts.pop()
    return '.'.join(parts)


def resolve_relative(importer: str, node: ast.ImportFrom) -> str | None:
    """Absolute module name for a relative import, or None if it escapes.

    `from . import x` inside slay.model.mesh resolves against slay.model;
    `from ..scene import y` against slay. Level counting matches Python's
    own: level 1 is the containing package.
    """
    parts = importer.split('.')[:-1] if importer.count('.') else [importer]
    base = parts[:len(parts) - (node.level - 1)] if node.level > 1 else parts
    if not base:
        return None
    return '.'.join(base + ([node.module] if node.module else []))


def imports_of(path: Path, importer: str):
    """(imported_module_name, lineno) for every import in the file."""
    tree = ast.parse(path.read_text(), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
        elif isinstance(node, ast.ImportFrom):
            name = (resolve_relative(importer, node) if node.level
                    else node.module)
            if name:
                yield name, node.lineno


def check_package(pkg: Package) -> tuple[int, list[str]]:
    """(modules checked, violation lines) for one package."""
    reg = load_registry(pkg)
    layer_index = reg.LAYER_INDEX
    forbidden = set(getattr(reg, 'FORBIDDEN_ROOTS', ()))
    min_layer = dict(getattr(reg, 'THIRD_PARTY_MIN_LAYER', {}))

    violations = []
    checked = 0

    for path in sorted(pkg.root.rglob('*.py')):
        rel_parts = path.relative_to(pkg.root).parts
        layer = rel_parts[0] if rel_parts[0] in layer_index else None
        if layer is None:
            continue                      # __init__.py, _layers.py, tests/
        checked += 1
        importer = module_name_of(path, pkg.import_base)
        here = layer_index[layer]
        where = path.relative_to(REPO)

        for name, lineno in imports_of(path, importer):
            root = name.split('.')[0]

            if root in forbidden:
                violations.append(
                    f'{where}:{lineno}: {layer!r} imports {name!r} '
                    f'-- {pkg.name} may not import {root!r} at all')
                continue

            if root in min_layer and here < layer_index[min_layer[root]]:
                violations.append(
                    f'{where}:{lineno}: {layer!r} imports {name!r} '
                    f'-- {root!r} is confined to {min_layer[root]!r} '
                    f'and above')
                continue

            target = reg.layer_of_module(name)
            if target is None:
                continue                  # stdlib / unrestricted third-party
            if layer_index[target] > here:
                violations.append(
                    f'{where}:{lineno}: '
                    f'{layer!r} imports {name!r} from {target!r} '
                    f'-- {target!r} is an OUTER layer')

    return checked, violations


def main() -> int:
    total_checked = 0
    failed = False

    for pkg in PACKAGES:
        if not pkg.root.is_dir():
            print(f'check_layers: package not found at {pkg.root}',
                  file=sys.stderr)
            return 2

        checked, violations = check_package(pkg)
        total_checked += checked

        if violations:
            failed = True
            print(f'LAYER VIOLATIONS in {pkg.name} ({len(violations)}):\n')
            for v in violations:
                print('  ' + v)
            print('\nA module may import only from its own layer or an '
                  'inner one.')
            print('If the import is genuinely needed, the design is wrong, '
                  f'not the rule -- see {pkg.remedy}.\n')
        else:
            print(f'check_layers: {pkg.name} OK -- {checked} modules, '
                  f'no violations')

    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
