"""Jointure avec le référentiel et feature engineering (passage silver -> gold)."""

import numpy as np
import pandas as pd

_CRITICITE = {"Faible": 1, "Moyenne": 2, "Elevee": 3}


def joindre_referentiel(silver: pd.DataFrame, referentiel: pd.DataFrame) -> pd.DataFrame:
    ref = referentiel.copy()
    ref["categorie_achat"] = ref["categorie_achat"].str.strip()
    return silver.merge(ref, on="categorie_achat", how="left", validate="many_to_one")


def construire_features(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les variables construites. Chacune n'utilise que des informations connues à la revue."""
    out = df.copy()
    # Part du CA du fournisseur réalisée avec nous (volume <= CA, vérifié en section 7).
    out["ratio_volume_ca"] = out["volume_annuel_keur"] / out["chiffre_affaires_keur"]
    # Interaction santé x dépendance (énoncé, C3) : un fournisseur fragile ET dépendant de nous.
    out["fragilite_x_dependance"] = (100 - out["sante_financiere_note"]) * out["dependance_ca_pct"] / 100
    # Écart au taux de défaut qualité de référence de la catégorie.
    out["ecart_defaut_ref"] = out["taux_defaut_qualite_pct"] - out["taux_defaut_ref_pct"]
    out["criticite_niveau"] = out["criticite"].map(_CRITICITE).astype(float)
    # Certification exigée par la catégorie mais absente chez le fournisseur.
    exige = out["exigence_certif"].str.strip().str.lower().eq("oui")
    out["certif_manquante"] = np.where(
        out["certifie_iso"].isna(), np.nan, (exige & out["certifie_iso"].eq(0)).astype(float)
    )
    return out
