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

## Livrables remis au jury

Le ZIP de remise contient uniquement :

- [Notebook exécuté](notebooks/risque_fournisseur.ipynb), avec ses résultats et le journal de bord.
- [Support de soutenance V2](livrables/support_soutenance_risque_fournisseur_v2.pptx).

## Réexécuter le notebook

Le notebook est consultable tel quel. Pour le réexécuter, récupérer [la révision de référence du code et des données](https://github.com/sekioa/risque_fournisseur/tree/dd290267cf76a4e34f8657132c161ea608273274) sur GitHub (ou télécharger son ZIP depuis le menu **Code**), puis ouvrir un terminal à la racine du dossier extrait. Le dépôt fournit le code (`src/`), les données (`datas/`) et le fichier de verrouillage des dépendances (`uv.lock`). Il n’est pas nécessaire de joindre ces fichiers au ZIP de remise.

Prérequis : [uv](https://docs.astral.sh/uv/getting-started/installation/) et Python 3.13 (version indiquée dans `.python-version`). Exécuter depuis la racine du dépôt. La commande `--inplace` met à jour les résultats de la **copie du notebook dans le dépôt**, pas ceux du fichier remis.

Sous Windows (PowerShell) :

```powershell
uv sync --locked
$env:PYTHONUTF8 = '1'
uv run jupyter execute notebooks/risque_fournisseur.ipynb --inplace
```

Sous macOS ou Linux :

```bash
uv sync --locked
PYTHONUTF8=1 uv run jupyter execute notebooks/risque_fournisseur.ipynb --inplace
```

## Vérifications et suivi

- Tests : `uv run pytest`.
- Suivi des expériences : `uv run mlflow ui --backend-store-uri sqlite:///mlflow.db`.
