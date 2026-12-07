"""Cas d'usage : sérialiser le modèle avec ses seuils et métadonnées, puis scorer un panel brut ou un fournisseur."""

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd

from risque_fournisseur import config
from risque_fournisseur.domain import colonnes as col
from risque_fournisseur.domain.risque import Seuils
from risque_fournisseur.infrastructure import features, nettoyage, stockage

NOM_FICHIER = "modele_risque_fournisseur.joblib"


@dataclass
class ModeleScoring:
    pipeline: object
    seuils: Seuils
    version: str
    features: list[str]
    metriques_test: dict = field(default_factory=dict)
    mlflow_run_id: str | None = None
    entraine_le: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))

    def scorer_gold(self, gold: pd.DataFrame) -> pd.DataFrame:
        score = self.pipeline.predict_proba(gold[self.features])[:, 1]
        out = gold[[col.IDENTIFIANT]].copy()
        out["score_risque"] = score.round(4)
        out["niveau"] = [self.seuils.niveau(s) for s in score]
        out["version_modele"] = self.version
        out["seuil_alerte"] = self.seuils.alerte
        out["seuil_vigilance"] = self.seuils.vigilance
        out["score_le"] = datetime.now(UTC).isoformat(timespec="seconds")
        return out.sort_values("score_risque", ascending=False).reset_index(drop=True)


def sauvegarder(modele: ModeleScoring, dossier: Path = config.MODELS_DIR) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / NOM_FICHIER
    joblib.dump(modele, chemin)
    meta = {k: v for k, v in asdict(modele).items() if k != "pipeline"}
    (dossier / "metadonnees.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False, default=str), "utf-8")
    return chemin


def charger(chemin: Path = config.MODELS_DIR / NOM_FICHIER) -> ModeleScoring:
    return joblib.load(chemin)


def brut_vers_gold(brut: pd.DataFrame) -> pd.DataFrame:
    """Même chaîne qu'à l'entraînement : nettoyage, jointure au référentiel, features."""
    referentiel = stockage.lire_referentiel()
    silver = nettoyage.nettoyer(brut.drop_duplicates(), referentiel)
    return features.construire_features(features.joindre_referentiel(silver, referentiel))


def scorer_panel_brut(modele: ModeleScoring, brut: pd.DataFrame) -> pd.DataFrame:
    """Scoring batch mensuel : un fichier brut du SI achats en entrée, une liste priorisée en sortie."""
    return modele.scorer_gold(brut_vers_gold(brut))
