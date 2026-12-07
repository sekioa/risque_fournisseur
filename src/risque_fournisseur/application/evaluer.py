"""Cas d'usage : comparer les modèles, choisir le seuil métier, évaluer sur le test, mesurer l'équité et la dérive."""

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict

from risque_fournisseur import config
from risque_fournisseur.domain.risque import CoutErreurs, Seuils


def cv_stratifiee() -> StratifiedKFold:
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=config.SEED)


def comparer_modeles(candidats: dict, X: pd.DataFrame, y: pd.Series) -> tuple[pd.DataFrame, dict]:
    """Recherche d'hyperparamètres en CV 5 plis (critère PR-AUC) ; renvoie le tableau et les meilleurs pipelines."""
    lignes, meilleurs = [], {}
    for nom, (pipe, grille) in candidats.items():
        gs = GridSearchCV(
            pipe,
            grille or {},
            scoring={"pr_auc": "average_precision", "roc_auc": "roc_auc"},
            refit="pr_auc",
            cv=cv_stratifiee(),
            n_jobs=-1,
        )
        gs.fit(X, y)
        i = gs.best_index_
        r = gs.cv_results_
        lignes.append(
            {
                "modele": nom,
                "pr_auc_cv": r["mean_test_pr_auc"][i],
                "pr_auc_ecart_type": r["std_test_pr_auc"][i],
                "roc_auc_cv": r["mean_test_roc_auc"][i],
                "roc_auc_ecart_type": r["std_test_roc_auc"][i],
                "meilleurs_parametres": gs.best_params_,
            }
        )
        meilleurs[nom] = gs.best_estimator_
    tableau = pd.DataFrame(lignes).set_index("modele").sort_values("pr_auc_cv", ascending=False)
    return tableau, meilleurs


def predictions_hors_pli(pipe, X: pd.DataFrame, y: pd.Series) -> np.ndarray:
    return cross_val_predict(clone(pipe), X, y, cv=cv_stratifiee(), method="predict_proba", n_jobs=-1)[:, 1]


def courbe_cout(y: np.ndarray, scores: np.ndarray, cout: CoutErreurs) -> pd.DataFrame:
    seuils = np.round(np.arange(0.01, 1.0, 0.01), 2)
    lignes = []
    for s in seuils:
        pred = (scores >= s).astype(int)
        tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
        lignes.append(
            {
                "seuil": s,
                "fn": fn,
                "fp": fp,
                "tp": tp,
                "tn": tn,
                "cout": cout.total(fn, fp),
                "rappel": tp / (tp + fn),
                "taux_alerte": (tp + fp) / len(y),
            }
        )
    return pd.DataFrame(lignes)


def metriques(y: np.ndarray, scores: np.ndarray, seuil: float, cout: CoutErreurs) -> dict:
    pred = (scores >= seuil).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        "roc_auc": roc_auc_score(y, scores),
        "pr_auc": average_precision_score(y, scores),
        "rappel": recall_score(y, pred),
        "precision": precision_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred),
        "tp": int(tp),
        "fp": int(fp),
        "fn": int(fn),
        "tn": int(tn),
        "taux_alerte": (tp + fp) / len(y),
        "cout": cout.total(fn, fp),
    }


def equite_par_groupe(y: np.ndarray, scores: np.ndarray, seuil: float, groupes: pd.Series) -> pd.DataFrame:
    """Taux de positifs réels, taux d'alerte, rappel et taux de faux positifs par groupe (taille du fournisseur)."""
    df = pd.DataFrame({"y": y, "pred": (scores >= seuil).astype(int), "g": groupes.to_numpy()})
    lignes = []
    for g, d in df.groupby("g"):
        pos, neg = d[d.y == 1], d[d.y == 0]
        lignes.append(
            {
                "groupe": g,
                "effectif": len(d),
                "taux_risque_reel": d.y.mean(),
                "taux_alerte": d.pred.mean(),
                "rappel": pos.pred.mean() if len(pos) else np.nan,
                "taux_faux_positifs": neg.pred.mean() if len(neg) else np.nan,
            }
        )
    return pd.DataFrame(lignes).set_index("groupe")


def psi(reference: pd.Series, courant: pd.Series, bins: int = 10) -> float:
    """Population Stability Index sur des déciles de la référence. Repères usuels : < 0,1 stable ; > 0,25 dérive."""
    ref, cur = reference.dropna(), courant.dropna()
    bornes = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    bornes[0], bornes[-1] = -np.inf, np.inf
    p = np.histogram(ref, bornes)[0] / len(ref)
    q = np.histogram(cur, bornes)[0] / len(cur)
    p, q = np.clip(p, 1e-6, None), np.clip(q, 1e-6, None)
    return float(np.sum((q - p) * np.log(q / p)))


def choisir_seuils(
    y: np.ndarray, scores: np.ndarray, cout: CoutErreurs, capacite: float
) -> tuple[Seuils, pd.DataFrame]:
    """Vigilance : coût minimal. Alerte : coût minimal sous plafond de part du panel alertée."""
    courbe = courbe_cout(y, scores, cout)
    vigilance = float(courbe.loc[courbe["cout"].idxmin(), "seuil"])
    sous_plafond = courbe[courbe["taux_alerte"] <= capacite]
    alerte = float(sous_plafond.loc[sous_plafond["cout"].idxmin(), "seuil"])
    return Seuils(alerte=max(alerte, vigilance), vigilance=vigilance), courbe
