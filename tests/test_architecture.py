"""Garde-fou d'architecture : le domaine ne dépend d'aucune couche externe ni d'aucune librairie technique."""

import ast
from pathlib import Path

import risque_fournisseur

DOMAIN = Path(risque_fournisseur.__file__).parent / "domain"
FORBIDDEN = {
    "pandas",
    "numpy",
    "sklearn",
    "fastapi",
    "joblib",
    "risque_fournisseur.application",
    "risque_fournisseur.infrastructure",
    "risque_fournisseur.interfaces",
}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def test_domain_has_no_outer_dependency():
    violations = [
        (file.name, name)
        for file in DOMAIN.rglob("*.py")
        for name in _imports(file)
        if any(name == f or name.startswith(f + ".") for f in FORBIDDEN)
    ]
    assert violations == []
