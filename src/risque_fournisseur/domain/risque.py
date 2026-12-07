"""Règles métier du risque fournisseur : coût des erreurs et niveaux d'alerte. Sans dépendance technique."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CoutErreurs:
    """Coût relatif d'une erreur. Hypothèse non sourcée : un FN coûte 10 fois un FP (docs/decisions.md)."""

    faux_negatif: float = 10.0
    faux_positif: float = 1.0

    def total(self, nb_fn: int, nb_fp: int) -> float:
        return self.faux_negatif * nb_fn + self.faux_positif * nb_fp


@dataclass(frozen=True)
class Seuils:
    """Deux niveaux (décision du 07/12) : 'alerte' -> audit ou mitigation ; 'vigilance' -> suivi rapproché."""

    alerte: float
    vigilance: float

    def __post_init__(self) -> None:
        if not 0 < self.vigilance <= self.alerte < 1:
            raise ValueError("attendu : 0 < vigilance <= alerte < 1")

    def niveau(self, score: float) -> str:
        """Le modèle hiérarchise ; l'humain décide de l'action."""
        if score >= self.alerte:
            return "alerte"
        if score >= self.vigilance:
            return "vigilance"
        return "normal"


# Plafond de capacité d'audit : part maximale du panel au niveau « alerte » (hypothèse à valider avec les achats).
CAPACITE_ALERTE = 0.30
