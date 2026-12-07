"""Cas d'usage : réglage Optuna borné (TPE + pruning) du HistGradientBoosting, essais suivis dans MLflow."""

import mlflow
import numpy as np
import optuna
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import average_precision_score

from risque_fournisseur import config
from risque_fournisseur.application.evaluer import cv_stratifiee


def _espace(trial: optuna.Trial) -> dict:
    return {
        "clf__learning_rate": trial.suggest_float("learning_rate", 0.01, 0.2, log=True),
        "clf__max_depth": trial.suggest_int("max_depth", 2, 8),
        "clf__max_iter": trial.suggest_int("max_iter", 100, 600, step=50),
        "clf__min_samples_leaf": trial.suggest_int("min_samples_leaf", 10, 100, log=True),
        "clf__l2_regularization": trial.suggest_float("l2_regularization", 1e-3, 10.0, log=True),
    }


def optimiser(pipe, X: pd.DataFrame, y: pd.Series, n_trials: int = 30, timeout: float = 600) -> optuna.Study:
    plis = list(cv_stratifiee().split(X, y))

    def objectif(trial: optuna.Trial) -> float:
        params = _espace(trial)
        scores = []
        for i, (tr, va) in enumerate(plis, 1):
            m = clone(pipe).set_params(**params).fit(X.iloc[tr], y.iloc[tr])
            scores.append(average_precision_score(y.iloc[va], m.predict_proba(X.iloc[va])[:, 1]))
            trial.report(float(np.mean(scores)), step=i)
            if trial.should_prune():
                raise optuna.TrialPruned()
        with mlflow.start_run(run_name=f"optuna-{trial.number}", nested=True):
            mlflow.set_tag("role", "essai_optuna")
            mlflow.log_params(trial.params)
            mlflow.log_metrics({"pr_auc_cv": float(np.mean(scores)), "pr_auc_ecart_type": float(np.std(scores))})
        return float(np.mean(scores))

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(
        direction="maximize",
        sampler=optuna.samplers.TPESampler(seed=config.SEED, n_startup_trials=5),
        pruner=optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=1),
    )
    study.optimize(objectif, n_trials=n_trials, timeout=timeout)
    return study


def parametres_pipeline(study: optuna.Study) -> dict:
    return {f"clf__{k}": v for k, v in study.best_params.items()}
