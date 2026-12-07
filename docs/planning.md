# Planning — Cas d'usage 09 Risque fournisseur

Budget annoncé : **35 h**. Hypothèse : 4 jours de formation × 7 h = 28 h, plus **7 h en autonomie**. À confirmer.

| Créneau | Sprint | Contenu | Sections notebook | Compétences | Sortie attendue |
|---|---|---|---|---|---|
| **Mar 17/11** (reste de la journée) | 1 · Données (a) | Cadrage métier : moment de la décision, coût FN/FP, utilisateurs. Squelette du notebook. Report des analyses RGPD et AI Act déjà faites. | 0 à 4 | C1, C2 | Notebook squelette, sections 2 à 4 rédigées, `decisions.md` à jour |
| **Lun 23/11** (7 h) | 1 · Données (b) | Chargement, exploration (EDA), nettoyage, anti-fuite, feature engineering, jointure avec le référentiel, pipeline bronze/silver/gold | 5 à 7 | C3 | Dataset gold reproductible, journal de bord C3 |
| **Mar 24/11** (7 h) | 2 · Modèle | Baseline, au moins 2 familles de modèles, validation croisée, ROC/PR, seuil métier, explicabilité, variables leurres, régression du délai, équité par taille | 8, 9, 12 (technique) | C4, C5, C8 | Modèle final sérialisé, métriques chiffrées |
| **Mer 25/11** (7 h) | 3 · Mise en exploitation | API de scoring, architecture cible (batch + SRM), suivi (dérive, équité), model card | 10, 11, 13 | C6, C7, C9 | API qui fonctionne, schéma d'architecture, model card |
| **Mer 02/12** | — | **Examen écrit** | — | — | — |
| **Autonomie** (7 h, entre le 26/11 et le 16/12) | 4 · Cohérence et soutenance | Résumé exécutif, conclusion, annexes, relecture du notebook exécuté de bout en bout, support de 30 min, slides de backup, répétition, simulation de jury | 1, 14, 15 | Toutes | Livrables finaux, support, oral répété |
| **Jeu 17/12** | — | **Soutenance orale** (30 min de présentation + 30 min d'échanges) | — | — | — |

## Avancement au 18/11

| Sprint | Fait | Reste |
|---|---|---|
| 1a | Cadrage C1 ; RGPD, AI Act (C2) ; architecture du projet et squelette du notebook ; analyse brute (`notebooks/00_analyse_brute.ipynb`) ; décisions sur le grain, les doublons et le découpage | **Rédiger les sections 2 à 4** du notebook certifiant |
| 1b | Une partie de l'exploration est déjà faite par l'analyse brute (formats, manquants, doublons, temporalité, référentiel) | Pipeline bronze/silver/gold, nettoyage, anti-fuite, features, EDA de la section 6 |

Le travail du 18/11 s'est fait hors des jours planifiés. Est-il pris sur les 7 h d'autonomie ?

## Points ouverts

- **Date limite de remise** du notebook et du support : non précisée dans l'énoncé (vérifié le 02/12, section 5 « Livrables obligatoires »). Le document AELION « Épreuve orale » prévoit une remise une semaine avant la soutenance, soit le 10/12. **Le 07/12, la formatrice a rappelé par mail une remise au 07/12 à 17 h.** Report au 10/12 demandé, réponse en attente. Soutenance du 17/12 confirmée sur l'espace candidat (ADF_20264088).
- **Site web** : en **bonus**, hors budget de 35 h, entièrement généré par IA. À lancer seulement une fois les sprints 1 à 3 terminés.
- **Révision de l'écrit du 02/12** : hors budget ?
