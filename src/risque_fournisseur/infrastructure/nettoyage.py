"""Conversion des colonnes brutes en types propres (passage bronze -> silver)."""

import re

import numpy as np
import pandas as pd

from risque_fournisseur.domain import colonnes as col

_FORMATS_DATE = {
    r"^\d{4}-\d{2}-\d{2}$": "%Y-%m-%d",
    r"^\d{2}/\d{2}/\d{4}$": "%d/%m/%Y",
    r"^\d{2} [A-Za-z]{3} \d{4}$": "%d %b %Y",
}

_VRAI = {"oui", "o", "1"}
_FAUX = {"non", "n", "0"}

# Graphie canonique : celle du référentiel pour les catégories d'achat.
_PAYS = {"france": "France", "ue": "UE", "hors-ue": "Hors-UE"}


def texte_vers_nombre(s: pd.Series) -> pd.Series:
    """'47,3%', '2171.5 k€', ' 12 ' -> float. Vide -> NaN."""
    propre = (
        s.astype("string")
        .str.strip()
        .str.replace("k€", "", regex=False)
        .str.replace("%", "", regex=False)
        .str.replace(",", ".", regex=False)
        .str.strip()
        .replace("", pd.NA)
    )
    return pd.to_numeric(propre, errors="coerce").astype(float)


def texte_vers_booleen(s: pd.Series) -> pd.Series:
    v = s.astype("string").str.strip().str.lower()
    return v.map(lambda x: 1.0 if x in _VRAI else (0.0 if x in _FAUX else np.nan)).astype(float)


def normaliser_categorie(s: pd.Series, canonique: dict[str, str] | None = None) -> pd.Series:
    v = s.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    v = v.replace("", pd.NA)
    if canonique is None:
        return v.str.lower()
    return v.str.lower().map(canonique)


def parser_dates(s: pd.Series) -> pd.Series:
    v = s.astype("string").str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for motif, fmt in _FORMATS_DATE.items():
        masque = v.fillna("").map(lambda x, m=motif: bool(re.match(m, x)))
        out[masque] = pd.to_datetime(v[masque], format=fmt, errors="coerce")
    return out


def nettoyer(brut: pd.DataFrame, referentiel: pd.DataFrame) -> pd.DataFrame:
    """Bronze (texte brut, doublons exclus) -> silver (types propres, graphies harmonisées)."""
    df = brut.copy()
    numeriques = [*col.NUMERIQUES_SOURCE, *col.FUITES, col.CIBLE_SECONDAIRE, col.CIBLE]
    for c in numeriques:
        df[c] = texte_vers_nombre(df[c])
    df["certifie_iso"] = texte_vers_booleen(df["certifie_iso"])
    df[col.DATE] = parser_dates(df[col.DATE])

    canon_categorie = {c.lower(): c for c in referentiel["categorie_achat"]}
    df["categorie_achat"] = normaliser_categorie(df["categorie_achat"], canon_categorie)
    df["pays_siege"] = normaliser_categorie(df["pays_siege"], _PAYS)
    df["taille_fournisseur"] = normaliser_categorie(df["taille_fournisseur"]).str.upper()
    for c in ("jour_referencement", "couleur_logo", "region_siege"):
        df[c] = normaliser_categorie(df[c])
    df["code_acheteur"] = normaliser_categorie(df["code_acheteur"]).str.upper()
    df["commentaire_acheteur"] = df["commentaire_acheteur"].astype("string").str.strip().replace("", pd.NA)
    df[col.CIBLE] = df[col.CIBLE].astype(int)
    # pd.NA -> np.nan : scikit-learn n'accepte pas pd.NA dans les colonnes texte.
    for c in df.select_dtypes(include="string").columns:
        df[c] = df[c].astype(object).where(df[c].notna(), np.nan)
    return df
