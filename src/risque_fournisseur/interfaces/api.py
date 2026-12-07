"""Esquisse d'API de scoring (FastAPI) : un fournisseur en entrée, score, niveau et facteurs en sortie.

Lancement local : ``uv run uvicorn risque_fournisseur.interfaces.api:app``.
"""

from functools import lru_cache

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from risque_fournisseur.application import scorer

app = FastAPI(title="Scoring risque fournisseur", version="1.0.0")


class Fournisseur(BaseModel):
    """Valeurs exportées par le SI achats (texte accepté : "47,3%", "2171.5 k€"). Contrôle de plage minimal."""

    fournisseur_id: str = Field(pattern=r"^FOU-\d{6}$")
    categorie_achat: str
    pays_siege: str | None = None
    taille_fournisseur: str | None = None
    certifie_iso: str | None = None
    sante_financiere_note: str | None = None
    chiffre_affaires_keur: str
    dependance_ca_pct: str | None = None
    anciennete_relation_ans: str | None = None
    retards_livraison_passes_pct: str | None = None
    taux_defaut_qualite_pct: str | None = None
    nb_litiges_12m: str
    note_audit_fournisseur: str | None = None
    capacite_production: str | None = None
    nb_commandes_12m: str
    volume_annuel_keur: str | None = None
    delai_paiement_convenu_jours: str


@lru_cache(maxsize=1)
def _modele() -> scorer.ModeleScoring:
    return scorer.charger()


@app.get("/sante")
def sante() -> dict:
    m = _modele()
    return {
        "statut": "ok",
        "version_modele": m.version,
        "seuils": {"alerte": m.seuils.alerte, "vigilance": m.seuils.vigilance},
    }


@app.post("/score")
def score(f: Fournisseur) -> dict:
    brut = pd.DataFrame([f.model_dump()]).fillna("")
    # Colonnes du fichier source inutiles au modèle : présentes pour réutiliser la même chaîne de préparation.
    for c in (
        "date_referencement",
        "jour_referencement",
        "couleur_logo",
        "code_acheteur",
        "region_siege",
        "commentaire_acheteur",
        "mise_en_defaut_effective",
        "incident_rupture_constate",
        "delai_livraison_moyen_jours",
        "risque_defaut",
    ):
        brut[c] = (
            "0"
            if c
            in ("mise_en_defaut_effective", "incident_rupture_constate", "delai_livraison_moyen_jours", "risque_defaut")
            else ""
        )
    brut["date_referencement"] = "2025-01-01"
    gold = scorer.brut_vers_gold(brut)
    if gold["categorie_achat"].isna().any():
        raise HTTPException(422, "categorie_achat inconnue du référentiel")
    r = _modele().scorer_gold(gold).iloc[0]
    return {
        "fournisseur_id": r.fournisseur_id,
        "score_risque": float(r.score_risque),
        "niveau": r.niveau,
        "version_modele": r.version_modele,
        "avertissement": "Aide à la décision : toute action reste décidée par un acheteur.",
    }
