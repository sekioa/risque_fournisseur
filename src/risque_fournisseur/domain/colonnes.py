"""Rôle de chaque colonne du jeu fournisseur : décisions métier, sans dépendance technique.

Voir `docs/decisions.md`, lot 1 du 07/12 (fuites, leurres) et entrée `taille_fournisseur`.
"""

IDENTIFIANT = "fournisseur_id"
CIBLE = "risque_defaut"
CIBLE_SECONDAIRE = "delai_livraison_moyen_jours"

# Connues seulement après la décision (pièges de fuite) ou porteuses de l'avis humain (circularité).
FUITES = ("mise_en_defaut_effective", "incident_rupture_constate")
CIRCULARITE = ("commentaire_acheteur",)

# Leurres présumés : gardés dans le modèle diagnostique, exclus du modèle final.
LEURRES = ("couleur_logo", "jour_referencement", "code_acheteur", "region_siege")

# Attribut de contrôle : conservé dans les données pour mesurer l'équité, jamais donné au modèle.
ATTRIBUT_CONTROLE = "taille_fournisseur"

# Date brute : résumée par l'ancienneté, exclue des features.
DATE = "date_referencement"

NUMERIQUES_SOURCE = (
    "sante_financiere_note",
    "chiffre_affaires_keur",
    "dependance_ca_pct",
    "anciennete_relation_ans",
    "retards_livraison_passes_pct",
    "taux_defaut_qualite_pct",
    "nb_litiges_12m",
    "note_audit_fournisseur",
    "capacite_production",
    "nb_commandes_12m",
    "volume_annuel_keur",
    "delai_paiement_convenu_jours",
)

# Variables construites (feature engineering, section 7).
NUMERIQUES_CONSTRUITES = (
    "ratio_volume_ca",
    "fragilite_x_dependance",
    "ecart_defaut_ref",
    "criticite_niveau",
    "certif_manquante",
)

BINAIRES = ("certifie_iso",)
CATEGORIELLES = ("categorie_achat", "pays_siege")

FEATURES_NUMERIQUES = NUMERIQUES_SOURCE + NUMERIQUES_CONSTRUITES + BINAIRES
FEATURES_CATEGORIELLES = CATEGORIELLES

FEATURES = FEATURES_NUMERIQUES + FEATURES_CATEGORIELLES
FEATURES_DIAGNOSTIC = FEATURES + LEURRES

EXCLUES = (IDENTIFIANT, *FUITES, *CIRCULARITE, CIBLE_SECONDAIRE, ATTRIBUT_CONTROLE, DATE)
