"""Cas d'usage : explicabilité globale (permutation importance, SHAP) et locale (SHAP d'un fournisseur)."""

import numpy as np
import pandas as pd
import shap
from sklearn.inspection import permutation_importance

from risque_fournisseur import config


def importance_permutation(pipe, X: pd.DataFrame, y: pd.Series, repetitions: int = 10) -> pd.DataFrame:
    """Perte de PR-AUC quand on mélange une colonne d'entrée, mesurée sur un jeu non vu."""
    r = permutation_importance(
        pipe, X, y, scoring="average_precision", n_repeats=repetitions, random_state=config.SEED, n_jobs=-1
    )
    return (
        pd.DataFrame({"variable": X.columns, "importance": r.importances_mean, "ecart_type": r.importances_std})
        .sort_values("importance", ascending=False)
        .reset_index(drop=True)
    )


def valeurs_shap(pipe, X_fond: pd.DataFrame, X: pd.DataFrame) -> shap.Explanation:
    """SHAP sur l'espace transformé (après imputation, encodage), avec un fond de 200 fournisseurs du train."""
    prep, clf = pipe.named_steps["prep"], pipe.named_steps["clf"]
    noms = prep.get_feature_names_out()
    fond = pd.DataFrame(prep.transform(X_fond.sample(min(200, len(X_fond)), random_state=config.SEED)), columns=noms)
    Xt = pd.DataFrame(prep.transform(X), columns=noms)
    if hasattr(clf, "coef_"):
        explainer = shap.LinearExplainer(clf, fond)
    else:
        explainer = shap.Explainer(lambda d: clf.predict_proba(d)[:, 1], fond)
    return explainer(Xt)


def facteurs_locaux(exp: shap.Explanation, i: int, n: int = 5) -> pd.DataFrame:
    """Les n facteurs qui pèsent le plus dans le score d'un fournisseur (base du droit de réponse)."""
    v = exp[i]
    ordre = np.argsort(-np.abs(v.values))[:n]
    return pd.DataFrame({"variable": np.array(v.feature_names)[ordre], "contribution": v.values[ordre]})
