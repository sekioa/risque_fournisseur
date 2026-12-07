"""Lecture des sources et écriture des couches bronze / silver / gold (CSV, lisibles sans outil)."""

from pathlib import Path

import pandas as pd

from risque_fournisseur import config

SOURCE_PANEL = "risque_fournisseur_complet.csv"
SOURCE_REFERENTIEL = "referentiel_categorie_achat.csv"


def lire_source_brute(nom: str = SOURCE_PANEL) -> pd.DataFrame:
    """Tout en texte, cellules vides gardées comme chaînes vides : rien n'est interprété à la lecture."""
    return pd.read_csv(config.SOURCE_DIR / nom, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def lire_referentiel() -> pd.DataFrame:
    return pd.read_csv(config.SOURCE_DIR / SOURCE_REFERENTIEL, encoding="utf-8-sig")


def ecrire_couche(df: pd.DataFrame, couche: str, nom: str) -> Path:
    dossier = {"bronze": config.BRONZE_DIR, "silver": config.SILVER_DIR, "gold": config.GOLD_DIR}[couche]
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{nom}.csv"
    df.to_csv(chemin, index=False, encoding="utf-8")
    return chemin


def lire_couche(couche: str, nom: str, **kwargs) -> pd.DataFrame:
    dossier = {"bronze": config.BRONZE_DIR, "silver": config.SILVER_DIR, "gold": config.GOLD_DIR}[couche]
    return pd.read_csv(dossier / f"{nom}.csv", encoding="utf-8", **kwargs)
