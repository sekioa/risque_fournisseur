"""Adaptateurs MLOps : suivi MLflow (local, SQLite) et mesure CodeCarbon (mode offline, mix France)."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

import mlflow

from risque_fournisseur import config

T = TypeVar("T")

TRACKING_URI = f"sqlite:///{(config.PROJECT_ROOT / 'mlflow.db').as_posix()}"
EXPERIENCE = "risque-fournisseur"


def initialiser_mlflow() -> str:
    mlflow.set_tracking_uri(TRACKING_URI)
    mlflow.set_experiment(EXPERIENCE)
    return TRACKING_URI


@dataclass(frozen=True)
class CoutCarbone:
    etape: str
    duree_s: float
    energie_kwh: float
    emissions_kg: float


def mesurer_carbone(fn: Callable[[], T], etape: str) -> tuple[T, CoutCarbone]:
    """Exécute fn sous un OfflineEmissionsTracker (pas d'appel réseau, mix électrique français)."""
    from codecarbon import OfflineEmissionsTracker

    sortie = config.REPORTS_DIR / "codecarbon"
    sortie.mkdir(parents=True, exist_ok=True)
    tracker = OfflineEmissionsTracker(
        project_name="risque-fournisseur",
        country_iso_code="FRA",
        output_dir=str(sortie),
        log_level="error",
        allow_multiple_runs=True,
    )
    tracker.start()
    try:
        resultat = fn()
    finally:
        tracker.stop()
    d = tracker.final_emissions_data
    return resultat, CoutCarbone(etape, float(d.duration), float(d.energy_consumed), float(d.emissions))
