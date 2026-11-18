"""Scoring du risque de défaut fournisseur.

Architecture en couches (clean architecture) ; les dépendances pointent vers l'intérieur :

    interfaces  ->  application  ->  domain
    infrastructure  ->  domain (implémente les ports)

- ``domain`` : concepts métier et ports (interfaces abstraites). Aucune dépendance technique.
- ``application`` : cas d'usage (préparer les données, entraîner, scorer le panel, évaluer).
- ``infrastructure`` : adaptateurs techniques (fichiers CSV, couches bronze/silver/gold, scikit-learn, sérialisation).
- ``interfaces`` : points d'entrée (API de scoring, CLI de scoring batch).
"""

__version__ = "0.1.0"
