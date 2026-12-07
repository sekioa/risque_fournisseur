"""Cas d'usage : construire les couches bronze -> silver -> gold à partir des sources."""

from dataclasses import dataclass

import pandas as pd

from risque_fournisseur.infrastructure import features, nettoyage, stockage


@dataclass
class RapportPreparation:
    lignes_source: int
    doublons_supprimes: int
    lignes_gold: int


def preparer() -> tuple[pd.DataFrame, RapportPreparation]:
    brut = stockage.lire_source_brute()
    referentiel = stockage.lire_referentiel()

    # Bronze : copie fidèle de la source, en texte, sans aucune transformation.
    stockage.ecrire_couche(brut, "bronze", "panel")

    # Silver : doublons stricts retirés (décision du 18/11), puis types propres et graphies harmonisées.
    dedoublonne = brut.drop_duplicates().reset_index(drop=True)
    silver = nettoyage.nettoyer(dedoublonne, referentiel)
    stockage.ecrire_couche(silver, "silver", "panel")

    gold = features.construire_features(features.joindre_referentiel(silver, referentiel))
    stockage.ecrire_couche(gold, "gold", "panel")

    rapport = RapportPreparation(len(brut), len(brut) - len(dedoublonne), len(gold))
    return gold, rapport
