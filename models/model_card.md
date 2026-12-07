# Model card : risque fournisseur v1.0.0

- **Usage prévu** : hiérarchiser le panel de fournisseurs par risque de défaut, à la revue mensuelle, pour prioriser surveillance et mitigation. Aide à la décision ; l'acheteur décide.
- **Usages exclus** : déréférencement automatique ; évaluation de personnes ; usage hors relation commerciale.
- **Données** : 5000 fournisseurs (photo unique du panel), 20 features ; exclues : fuites (mise_en_defaut_effective, incident_rupture_constate), cible secondaire, commentaire acheteur, taille, identifiants, leurres.
- **Modèle** : régression logistique (C = 0.01), imputation médiane + indicateurs, standardisation, one-hot.
- **Seuils** : alerte 0.31 (plafond de 30 % du panel), vigilance 0.08 (coût 10 FN + FP minimal), choisis hors pli.
- **Performance (test, 1000 fournisseurs)** : ROC-AUC 0.844, PR-AUC 0.698, rappel au seuil alerte 0.69, précision 0.57.
- **Équité (test, seuil alerte)** : taux de faux positifs par taille : TPE 0.19, PME 0.19, ETI 0.13, GE 0.13.
- **Limites** : label subjectif (avis acheteur), pas d'horizon défini, pas de validation temporelle, ratio de coût et plafond de capacité hypothétiques, chiffre d'affaires proxy de la taille.
- **Suivi** : PSI mensuel, équité par taille, performance à chaque revue ; ré-entraînement validé par un humain.
- **Traçabilité** : run MLflow 75d9af25cb5142a7b238240ab72d2fe2 ; seed 42.
- **Coût environnemental** : comparaison des familles, Optuna et entraînement final : 42.0 mg CO2eq au total (CodeCarbon, mix France).
