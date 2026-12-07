import numpy as np
import pandas as pd
import pytest

from risque_fournisseur.domain import colonnes as col
from risque_fournisseur.domain.risque import CoutErreurs, Seuils
from risque_fournisseur.infrastructure.nettoyage import parser_dates, texte_vers_booleen, texte_vers_nombre


def test_seuils_deux_niveaux():
    s = Seuils(alerte=0.3, vigilance=0.1)
    assert [s.niveau(x) for x in (0.05, 0.1, 0.29, 0.3, 0.9)] == [
        "normal",
        "vigilance",
        "vigilance",
        "alerte",
        "alerte",
    ]


def test_seuils_incoherents_refuses():
    with pytest.raises(ValueError):
        Seuils(alerte=0.1, vigilance=0.3)


def test_cout_fn_dix_fois_fp():
    assert CoutErreurs().total(nb_fn=1, nb_fp=10) == 20


def test_aucune_fuite_dans_les_features():
    interdites = {
        col.IDENTIFIANT,
        col.CIBLE,
        col.CIBLE_SECONDAIRE,
        col.ATTRIBUT_CONTROLE,
        *col.FUITES,
        *col.CIRCULARITE,
    }
    assert interdites.isdisjoint(col.FEATURES)
    assert set(col.LEURRES).isdisjoint(col.FEATURES)


def test_conversion_nombres_texte():
    s = pd.Series(["47,3%", "2171.5 k€", " 12 ", ""])
    assert np.allclose(texte_vers_nombre(s).to_numpy()[:3], [47.3, 2171.5, 12.0])
    assert np.isnan(texte_vers_nombre(s).iloc[3])


def test_booleens_et_dates_multiformats():
    assert texte_vers_booleen(pd.Series(["OUI", "O", "1", "non", "N", "0"])).tolist() == [1, 1, 1, 0, 0, 0]
    d = parser_dates(pd.Series(["2021-09-25", "03/02/2019", "08 Aug 2021"]))
    assert d.dt.strftime("%Y-%m-%d").tolist() == ["2021-09-25", "2019-02-03", "2021-08-08"]
