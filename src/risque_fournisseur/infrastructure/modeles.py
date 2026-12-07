"""Fabriques de pipelines scikit-learn. Toute transformation est ajustée dans le pipeline, donc sur le train seul."""

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from risque_fournisseur import config


def preprocesseur(numeriques: list[str], categorielles: list[str], standardiser: bool) -> ColumnTransformer:
    etapes_num = [SimpleImputer(strategy="median", add_indicator=True)]
    if standardiser:
        etapes_num.append(StandardScaler())
    cat = make_pipeline(
        SimpleImputer(strategy="constant", fill_value="inconnu"),
        OneHotEncoder(handle_unknown="ignore", sparse_output=False),
    )
    return ColumnTransformer(
        [("num", make_pipeline(*etapes_num), numeriques), ("cat", cat, categorielles)],
        verbose_feature_names_out=False,
    )


def classifieurs(numeriques: list[str], categorielles: list[str]) -> dict[str, tuple[Pipeline, dict]]:
    """Nom -> (pipeline, grille d'hyperparamètres). Grilles volontairement courtes (contrainte de temps)."""
    s = config.SEED
    return {
        "baseline_dummy": (
            Pipeline(
                [("prep", preprocesseur(numeriques, categorielles, False)), ("clf", DummyClassifier(strategy="prior"))]
            ),
            {},
        ),
        "regression_logistique": (
            Pipeline(
                [
                    ("prep", preprocesseur(numeriques, categorielles, True)),
                    ("clf", LogisticRegression(max_iter=2000, random_state=s)),
                ]
            ),
            {"clf__C": [0.01, 0.1, 1.0, 10.0]},
        ),
        "random_forest": (
            Pipeline(
                [
                    ("prep", preprocesseur(numeriques, categorielles, False)),
                    ("clf", RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=s)),
                ]
            ),
            {"clf__max_depth": [6, 12, None], "clf__min_samples_leaf": [1, 5, 20]},
        ),
        "hist_gradient_boosting": (
            Pipeline(
                [
                    ("prep", preprocesseur(numeriques, categorielles, False)),
                    ("clf", HistGradientBoostingClassifier(random_state=s)),
                ]
            ),
            {"clf__learning_rate": [0.03, 0.1], "clf__max_depth": [3, 6], "clf__max_iter": [200, 400]},
        ),
    }


def regresseurs(numeriques: list[str], categorielles: list[str]) -> dict[str, Pipeline]:
    return {
        "baseline_moyenne": Pipeline(
            [("prep", preprocesseur(numeriques, categorielles, False)), ("reg", DummyRegressor(strategy="mean"))]
        ),
        "hist_gradient_boosting": Pipeline(
            [
                ("prep", preprocesseur(numeriques, categorielles, False)),
                ("reg", HistGradientBoostingRegressor(random_state=config.SEED)),
            ]
        ),
    }
