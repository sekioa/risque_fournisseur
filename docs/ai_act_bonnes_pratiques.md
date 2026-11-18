# AI Act : bonnes pratiques reprises volontairement

> Système hors haut risque (voir `decisions.md`, entrée « AI Act : qualification »).
> Les colonnes **Ma mesure concrète** et **Preuve** sont à remplir.
> La colonne « 1re version » reprend tes réponses du 16/11, à réviser.

**Statut** : ⬜ à faire · 🟡 prévu · ✅ implémenté et prouvé

| # | Obligation (haut risque) | Ce qu'on attend (rappel de cours) | 1re version | Ma mesure concrète | Preuve (cellule, fichier, dashboard) | Statut |
|---|---|---|---|---|---|---|
| 0 | **Maîtrise de l'IA** *(obligatoire pour tous)* | Fournisseur et déployeur forment les utilisateurs aux possibilités, limites et risques du système, de façon adaptée au contexte | — | | | ⬜ |
| 1 | **Gestion des risques** | Risques pour les **personnes** (santé, sécurité, droits fondamentaux) : limites documentées, usages interdits, comportement de repli, gouvernance (qui décide, qui répond) | Maintenabilité du modèle (anti-drift, revues) | | | ⬜ |
| 2 | **Gouvernance et qualité des données** | Représentativité vérifiée avec le métier, biais identifiés, conditions de collecte documentées, transformations tracées | Pipeline bronze/gold, medallion | | | ⬜ |
| 3 | **Documentation technique** | Model card : usage prévu et interdit, données, métriques, limites, risques, versions | Produite et fournie | | | ⬜ |
| 4 | **Journaux (traçabilité)** | Version du modèle, données et seuil rattachés à chaque prédiction ; un request-id ne remplace pas un audit log | Implémentés, visibles dans une interface (Grafana) | | | ⬜ |
| 5 | **Information du déployeur** | Le client sait ce que le score signifie, ses limites et comment l'utiliser | Transférabilité, documentation | | | ⬜ |
| 6 | **Supervision humaine** | Décrite concrètement : seuils multiples et zone d'incertitude, explicabilité pour contester le score, l'humain décide | Incluse | | | ⬜ |
| 7a | **Exactitude** | Métriques adaptées (PR-AUC face à la prévalence, matrice de confusion), seuil justifié par le coût FN/FP, figé avant le test | ? | | | ⬜ |
| 7b | **Robustesse** | Validation des entrées (types, plages), comportement sur données hors distribution, « confiant mais faux » | ? | | | ⬜ |
| 7c | **Cybersécurité** | STRIDE, menaces ML ; contrôles auth, validation, rate limit, taille du payload, audit log, chacun prouvé par un test | ? | | | ⬜ |
| 8 | **Suivi après mise en service** | Covariate drift (PSI, sans labels) et concept drift (avec labels), alerting avec cooldown, SLO et runbook, ré-entraînement contrôlé, équité par taille (C9) | ? | | | ⬜ |

## Sources des rappels (indusense, lecture seule)

- 0, 1 : `docs/01-sprint-1/02-revisions/09-ai-act-europeen-risques-et-calendrier.md`, `docs/02-sprint-2/04-revisions/16-risques-biais-drift-robustesse-ethique-vision.md`
- 2 : fiche 16, `docs/01-sprint-1/02-revisions/10-rgpd-ai-act-et-donnees-pour-ia.md`
- 3, 4, 6 : `docs/model_card.md` (section « Conformité AI Act »), fiche 16
- 7a : `docs/02-sprint-2/04-revisions/06-evaluation-des-modeles.md`
- 7b, 7c : fiche 16, `docs/revisions/securite-api-ia-stride.md`
- 8 : `docs/revisions/derive-donnees-psi-alerting.md`, `docs/revisions/observabilite-prometheus-grafana.md`
