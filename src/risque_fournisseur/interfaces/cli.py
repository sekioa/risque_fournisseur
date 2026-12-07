"""Scoring batch mensuel en ligne de commande.

``uv run python -m risque_fournisseur.interfaces.cli datas/risque_fournisseur_complet.csv reports/scores.csv``
"""

import sys
from pathlib import Path

import pandas as pd

from risque_fournisseur.application import scorer


def main(entree: str, sortie: str) -> None:
    brut = pd.read_csv(entree, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    scores = scorer.scorer_panel_brut(scorer.charger(), brut)
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    scores.to_csv(sortie, index=False, encoding="utf-8")
    print(scores["niveau"].value_counts().to_string())


if __name__ == "__main__":
    main(*sys.argv[1:3])
