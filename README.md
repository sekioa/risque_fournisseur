# Risque fournisseur

Cas d'usage 09 de la certification « Concevoir et implémenter une solution d'intelligence artificielle » : scoring du risque de défaut fournisseur, outil d'aide à la décision pour la revue de panel achats.

## Structure

```
CasUsage/        énoncé (référence, lecture seule)
datas/           données fournies par l'énoncé (sources, jamais modifiées)
data/            couches bronze / silver / gold produites par le pipeline
notebooks/       notebook certifiant : il raconte et montre, il ne porte pas la logique
src/risque_fournisseur/
  domain/          concepts métier et ports, sans aucune dépendance technique
  application/     cas d'usage : préparer, entraîner, scorer, évaluer
  infrastructure/  adaptateurs : CSV, bronze/silver/gold, scikit-learn, sérialisation
  interfaces/      points d'entrée : API de scoring, CLI batch
  config.py        chemins relatifs et seed
models/          modèles sérialisés
reports/         figures et rapports générés
tests/           tests, dont un garde-fou d'architecture
docs/            journal de décisions, planning, analyse AI Act
```

Règle de dépendance : `interfaces -> application -> domain` ; `infrastructure` implémente les ports du `domain`. Le test `tests/test_architecture.py` vérifie que le domaine n'importe aucune couche externe.

## Commandes

```bash
uv sync
```

```bash
uv run pytest
```

Exécuter un notebook en place : sous Windows, forcer le mode UTF-8 de Python. Sinon, `jupyter execute --inplace` relit le fichier en cp1252 et corrompt les accents (« donnÃ©es »).

```bash
PYTHONUTF8=1 uv run jupyter execute notebooks/risque_fournisseur.ipynb --inplace
```

```powershell
$env:PYTHONUTF8=1; uv run jupyter execute notebooks/risque_fournisseur.ipynb --inplace
```

## Livrables (remise)

- `notebooks/risque_fournisseur.ipynb` : notebook certifiant exécuté (sections 0 à 15).
- `livrables/support_soutenance_risque_fournisseur.pptx` : support de soutenance ; chaque chiffre renvoie à une cellule `In [n]` du notebook.
- `models/` : modèle sérialisé avec ses seuils (`modele_risque_fournisseur.joblib`), métadonnées et model card.
- `datas/` : jeux de données utilisés.

Suivi des expériences : `uv run mlflow ui --backend-store-uri sqlite:///mlflow.db`.
