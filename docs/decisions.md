# Journal de décisions

## 2026-12-09 — Support v2 : retours du point avec Loïc

- **Contexte** : révision du support avant dépôt (30 min de présentation, cible 27–28 min). Notebook et résultats inchangés.
- **Changements** : slide 6 ajoutée (nettoyage avant/après, dimensions vérifiées, fuite expliquée par une ligne du temps) ; explicabilité ramenée à un seul graphique, l'importance SHAP en barres (In [36]), le vocabulaire du TP B7 (révisé le 10/12 : la permutation importance, d'abord retenue, n'a pas été pratiquée en formation), waterfall en annexe A1 ; ruptures présentées comme une concordance rétrospective et non comme des ruptures prédites ; perspective d'historisation ajoutée en slide 13 ; notes orateur sur toutes les slides. Copie : `livrables/support_soutenance_risque_fournisseur_v2.pptx`.
- **Constat à savoir défendre** : `risque_defaut = 1` exactement quand `mise_en_defaut_effective > 0` (In [10]) ; l'hypothèse « avis de l'acheteur » n'est donc pas confirmée par les données.
- **Fiche de révision** : personnelle, demandée explicitement par l'utilisateur (déroge à la règle « aucune fiche » d'`AGENTS.md`), conservée hors dépôt et hors ZIP jury.
- **Part de l'IA** : retours fournis par l'utilisateur (point avec Loïc) ; vérification des chiffres, slides, notes et fiche produites par l'agent ; à relire et valider par l'utilisateur.

## 2026-12-07 — Lot 2 : modèle final, seuils, outils, support

### Outils MLOps de la formation
- **Demande de l'utilisateur** : utiliser les outils vus en formation.
- **Choix** : MLflow (suivi de chaque modèle et de chaque essai, modèle final journalisé), Optuna (réglage borné TPE + pruning du challenger HistGradientBoosting), SHAP (explication locale et globale, en plus de la permutation importance), CodeCarbon (émissions de l'entraînement, mode offline, mix France), FastAPI (esquisse d'API testée en mémoire), model card, PSI pour la dérive. Non mis en œuvre faute de temps et cités en perspective : Prefect, Docker, Prometheus et Grafana, DVC.
- **À savoir justifier** : ce qu'apporte MLflow par rapport à un tableau dans le notebook (traçabilité des runs, paramètres, artefacts, modèle versionné) ; pourquoi Optuna plutôt qu'une grille (exploration guidée, pruning des essais perdants, budget borné).

### Modèle final
- **Constat** (prototype, à confirmer par l'exécution du notebook) : PR-AUC en CV 5 plis : HistGradientBoosting réglé par Optuna 0,745 ; régression logistique 0,734 ; RandomForest 0,734 ; baseline 0,240, avec des écarts-types de 0,016 à 0,022.
- **Options** : (a) régression logistique ; (b) HistGradientBoosting.
- **Choix** : (a). Le HistGradientBoosting reste le challenger, évalué sur le test et tracé dans MLflow.
- **Justification** : l'écart est inférieur à un écart-type, donc non significatif ; à performance égale, le modèle le plus simple l'emporte (parcimonie) : coefficients lisibles par un acheteur, score monotone, plus robuste à la dérive.
- **À savoir justifier** : « pourquoi pas le meilleur score ? » → 0,011 de PR-AUC est dans le bruit de la validation croisée, alors que l'explicabilité est une exigence métier (décision humaine, droit de réponse du fournisseur).

### Seuils : deux niveaux
- **Constat** : avec un FN à 10 FP, le seuil de coût minimal met environ 69 % du panel en alerte (rappel 0,97, précision 0,34), ce qui ne permet plus de prioriser.
- **Options** : (a) deux niveaux ; (b) coût 10:1 pur ; (c) plafond de capacité seul.
- **Choix** : (a). Niveau « alerte » (audit, plan de mitigation) : coût 10:1 minimisé sous un plafond de 30 % du panel alerté (hypothèse de capacité d'audit). Niveau « vigilance » (suivi rapproché, sans action lourde) : seuil de coût 10:1 pur. Les deux seuils sont choisis sur les prédictions hors pli, puis figés avant le test.
- **À savoir justifier** : le plafond de 30 % est une hypothèse de capacité, à fixer avec la direction achats ; il traduit le compromis entre rappel et alertes abusives de l'énoncé. Le ratio 10:1 reste une hypothèse : la sensibilité à 2, 3, 5 et 10 est montrée.

### Constats de l'exécution finale (à savoir défendre)
- **Le challenger fait mieux sur le test** : PR-AUC de 0,725 contre 0,698 pour la régression logistique retenue (section 9). Le choix a été fait en CV, avant le test, et ne doit pas être révisé après coup (sinon le test devient un jeu de sélection). Arguments : écart train-CV de 0,097 pour le challenger contre 0,009 ; seulement 240 positifs dans le test. Recommandation 5 de la conclusion : réévaluer quand des données historisées seront disponibles.
- **Auditer tout le panel coûte moins cher** que le seuil d'alerte sous l'hypothèse 10:1 (760 contre 866, section 12) : le ratio 10:1 seul pousse à tout auditer ; c'est la capacité d'audit qui rend le niveau alerte nécessaire. À capacité égale, le modèle (866) fait beaucoup mieux qu'un tirage au hasard (1 921).
- **Équité** : taux de faux positifs de 0,19 à 0,20 pour les TPE et PME contre 0,13 pour les ETI et GE ; le taux de risque réel est lui aussi plus élevé (0,27 contre 0,20). Biais ou réalité : non tranché, à suivre en production.
- **Preuve** : notebook exécuté de bout en bout le 07/12 (106 cellules, aucune erreur), runs dans `mlflow.db`, `models/model_card.md`.

### Support
- **Choix** : PPTX de 10 à 12 slides, généré à partir du notebook exécuté. Règles de l'utilisateur : peu de texte, numéro de page sur chaque slide, compétences concernées indiquées sur chaque slide.
- **Candidat** : Simon Fuger.

- **Part de l'IA** : constats chiffrés, options et recommandations produits par l'agent ; l'utilisateur a validé les recommandations, demandé l'usage des outils de la formation et fixé les règles du support.

## 2026-12-07 — Lot 1 : fuites, leurres, découpage, modèles

Constats chiffrés de l'agent (AUC univariée de chaque colonne contre `risque_defaut`, après suppression des doublons, 5 000 lignes, 24 % de positifs), repris et exécutés dans le notebook (sections 6 et 7).

### Variables exclues pour fuite ou circularité
- **Options** : (a) exclure `fournisseur_id`, `mise_en_defaut_effective`, `incident_rupture_constate`, `delai_livraison_moyen_jours` et `commentaire_acheteur` ; (b) idem, mais garder le commentaire encodé par thème.
- **Choix** : (a).
- **Justification** : `mise_en_defaut_effective` sépare parfaitement la cible (AUC 1,000) et décrit une défaillance « constatée a posteriori » ; `incident_rupture_constate` est constaté sur « la période suivante » ; le délai est la cible secondaire (§3.2) ; le commentaire est l'avis de l'acheteur, rédigé à la revue où le label est posé : le modèle recopierait l'humain (circularité), et la minimisation RGPD plaide dans le même sens.
- **À savoir justifier** : la différence entre « corrélé » et « connu avant la décision ». Question probable : « pourquoi vous privez-vous d'une variable aussi prédictive que le commentaire ? » → parce qu'au moment du scoring mensuel, le commentaire n'existe pas encore ou reflète déjà l'avis qu'on cherche à éclairer.

### Variables leurres
- **Options** : (a) les garder dans un modèle diagnostique, prouver qu'elles n'apportent rien (permutation importance), puis les exclure ; (b) les exclure d'emblée, sur la seule EDA.
- **Choix** : (a). Variables visées : `couleur_logo`, `jour_referencement`, `code_acheteur`, `region_siege` (48 % de manquants). La date brute est exclue, déjà résumée par l'ancienneté.
- **Justification** : l'énoncé demande d'identifier les leurres « sans les sur-interpréter » ; une importance nulle mesurée vaut mieux qu'une intuition. `code_acheteur` est exclu aussi pour ne pas noter l'acheteur à la place du fournisseur.
- **À savoir justifier** : un écart de taux de positifs de quelques points entre modalités peut être du bruit ; c'est la permutation sur un jeu non vu qui tranche.

### Découpage (révise l'entrée du 18/11)
- **Options** : (a) test de 20 % stratifié, puis validation croisée stratifiée en 5 plis sur les 80 % restants ; (b) 60/20/20 comme décidé le 18/11.
- **Choix** : (a).
- **Justification** : C5 demande une validation croisée ; les prédictions hors pli remplacent le lot de validation pour comparer les modèles et choisir le seuil, avec environ 960 positifs au lieu de 240. Le test n'est touché qu'une fois, seuil figé.
- **À savoir justifier** : pourquoi le seuil est choisi sur les prédictions hors pli et pas sur le test (sinon le test ne mesure plus une performance honnête).

### Modèles, métrique et seuil
- **Options** : (a) baseline Dummy, régression logistique et HistGradientBoosting ; (b) idem avec en plus une RandomForest.
- **Choix** : (b), trois familles plus la baseline.
- **Métrique** : sélection sur la PR-AUC en validation croisée (classe minoritaire à 24 %), ROC-AUC rapportée (exigée par C4).
- **Seuil** : celui qui minimise le coût 10 × FN + 1 × FP sur les prédictions hors pli (hypothèse de coût de l'entrée « Cadrage métier »).
- **Cible secondaire** : régression du délai de livraison par HistGradientBoosting sur les mêmes features (MAE, RMSE, R²), jamais utilisée par le modèle principal.
- **À savoir justifier** : pourquoi une baseline (mesurer ce qu'apporte le modèle par rapport à « ne rien prédire ») ; pourquoi la PR-AUC plutôt que l'accuracy (avec 76 % de négatifs, prédire toujours 0 donne 76 % d'accuracy).

- **Part de l'IA** : constats chiffrés, options et recommandations produits par l'agent ; l'utilisateur a validé les recommandations, sauf pour les modèles, où il a ajouté la RandomForest.

## 2026-12-07 — Passage en mode sprint avec l'agent

- **Contexte** : rappel de la formatrice, remise des livrables le 07/12 à 17 h alors que le notebook n'est qu'un squelette. Report au 10/12 demandé, réponse en attente.
- **Options** : (a) garder le mode « questionner d'abord » ; (b) laisser l'agent analyser, proposer et produire, avec validation des décisions structurantes par l'utilisateur.
- **Choix** : (b).
- **Justification** : tenir l'échéance avec un notebook complet et exécutable plutôt qu'à moitié fini.
- **Conséquence** : à partir de cette date, une part plus importante du travail est produite par l'agent. Chaque décision structurante reste validée par l'utilisateur et tracée ici, avec ce qu'il doit savoir justifier.
- **Part de l'IA** : décision prise par l'utilisateur ; nouvelles règles rédigées par l'agent dans `AGENTS.md`.

## 2026-11-17 — Architecture du projet

- **Contexte** : rendre la structure plus propre qu'indusense, où les modules sont regroupés par fonctionnalité et où les scripts et documents s'accumulent à la racine.
- **Choix** :
  - Clean architecture Python dans `src/risque_fournisseur/`, avec quatre couches :
    - `domain` : concepts métier et ports ;
    - `application` : cas d'usage ;
    - `infrastructure` : adaptateurs techniques ;
    - `interfaces` : API et CLI.
  - Règle de dépendance : vers l'intérieur uniquement. Un test (`tests/test_architecture.py`) vérifie que le domaine n'importe rien d'extérieur.
  - Le notebook unique vit dans `notebooks/`, séparé du code déployé.
  - Les données sources restent dans `datas/` ; les couches dérivées sont dans `data/bronze|silver|gold`.
  - Chemins relatifs et seed centralisés dans `config.py`. Python 3.13, environnement géré avec uv.
- **À savoir justifier** : pourquoi séparer domaine et infrastructure (tester la logique métier sans scikit-learn ni fichiers, remplacer un adaptateur sans toucher au métier) ; pourquoi la logique n'est pas dans le notebook (réutilisée par l'API et le scoring batch).
- **Preuve** : `README.md`, `uv run pytest`, exécution complète du notebook squelette.
- **Part de l'IA** : structure demandée par l'utilisateur, arborescence et squelette produits par l'agent (niveau « produire sur demande »).

## 2026-11-17 — Organisation en 4 sprints

- **Contexte** : planifier les 3 semaines de production prévues par l'énoncé.
- **Choix** : reprendre l'organisation de la formation.
  1. Sprint 1 : données.
  2. Sprint 2 : entraînement du modèle.
  3. Sprint 3 : supervision, déploiement, etc.
  4. Sprint 4 : mise en cohérence et préparation de la soutenance.
- **Calendrier** : formation le 17/11, puis du lundi 23/11 au mercredi 25/11 ; examen écrit le 02/12 ; oral le 17/12. Budget annoncé par les formateurs : 35 h. Planning détaillé dans `planning.md`.
- **Site web** : en bonus, hors budget, entièrement généré par IA. À lancer seulement une fois les sprints 1 à 3 terminés. Le déclarer comme tel au jury (part de l'IA).
- **Points ouverts** : date limite de remise des livrables.
- **Part de l'IA** : organisation en sprints décidée par l'utilisateur ; répartition des créneaux proposée par l'agent, à valider.

## 2026-11-16 — Abandon du « top fournisseurs »

- **Contexte** : idée d'aller au-delà de l'énoncé avec un classement des meilleurs fournisseurs.
- **Options** : (a) ajouter un top fournisseurs ; (b) s'en tenir à la hiérarchisation par risque prévue par l'énoncé.
- **Choix** : (b), abandon du top fournisseurs.
- **Justification** : à formuler par l'utilisateur.
- **Preuve** : —
- **Part de l'IA** : niveau 0 (questions sur la cible, la décision métier visée et le risque éthique). Décision prise par l'utilisateur.

## 2026-11-16 — RGPD : anonymisation des données (révisée)

- **Contexte** : le classement concerne des fournisseurs. Sont-ils informés ? Le RGPD s'applique-t-il ?
- **Options** : (a) anonymiser les données dans tous les cas (choix initial) ; (b) ne pas anonymiser, après examen des données brutes.
- **Choix** : (b) a priori, pas d'anonymisation. Le champ libre `commentaire_acheteur` sera contrôlé pour y repérer d'éventuels noms.
- **Justification** : l'utilisateur ne voit aucune donnée nominative dans le dataset, après lecture de la vue brute de l'échantillon (50 lignes).
- **Réponses de l'utilisateur aux challenges** :
  - Critère « identifiable » plutôt que « nominatif » : ne change pas la réponse.
  - `code_acheteur` et `fournisseur_id` : le client détient les tables de correspondance, c'est sa responsabilité. Rôle du prestataire : devoir de conseil, en rappelant les règles.
  - TPE en entreprise individuelle : l'utilisateur affirmait que la personnalité juridique est distincte. **Corrigé (niveau 3, réponse donnée par l'agent à la demande)** : une EI, micro-entrepreneur compris, n'a pas la personnalité morale. La loi du 14/02/2022 sépare les patrimoines, mais ne crée pas de personne morale. L'EURL et la SASU sont des personnes morales. Les données d'une EI se rapportent donc à une personne physique et relèvent du RGPD (art. 4.1, identité « économique »). La forme juridique est absente du dataset : c'est une limite, à signaler au DPO du client.
  - Nom saisi dans le champ libre : non tranché.
- **Points ouverts** : TPE en entreprise individuelle ; nom dans le champ libre ; rôle RGPD du prestataire (responsable de traitement ou sous-traitant) ; transparence et droit de réponse (C2) ; méthode de contrôle du champ libre sur le jeu complet.
- **Preuve** : —
- **Part de l'IA** : niveau 0 (questions). L'agent a affiché la vue brute à la demande de l'utilisateur, sans analyse. Décision révisée par l'utilisateur. Niveau 1 (pistes de lecture) donné à la demande, sur l'entreprise individuelle et le champ libre. Puis niveau 2 (méthode de vérification, sans exécution ni conclusion) à la demande.

## 2026-11-16 — `taille_fournisseur` : conservée comme attribut de contrôle, exclue des features (révisée)

- **Contexte** : suite de la réflexion RGPD (TPE pouvant être des entreprises individuelles) et biais de taille (C2, C9).
- **Options** : (a) retrait dès le bronze (choix initial) ; (b) retrait au passage de bronze à silver ; (c) conservation dans les données, exclusion de la seule liste des features du modèle.
- **Choix** : (c). La colonne est conservée dans les couches de données mais n'est pas une feature du modèle.
- **Justification** :
  - Pas de feature : ne pas faire reposer le score sur la taille et respecter la confidentialité (motif à préciser).
  - Conservation : elle est nécessaire pour mesurer l'équité par taille, en analyse (C2) puis en monitoring de production (C9). La mesure se fait en rapprochant les prédictions de la taille, sans que le modèle la voie (analogie de la correction anonyme et de la liste tenue par l'administration).
- **Limite reconnue** : exclure la variable n'empêche pas le biais, car d'autres colonnes peuvent servir de proxy de la taille.
- **Points ouverts** : identifier ces proxys pendant l'EDA ; préciser le motif de « confidentialité ».
- **Preuve** : —
- **Part de l'IA** : niveau 0 (questions), avec une analogie pédagogique (correction anonyme) quand l'utilisateur était bloqué, et un indice de niveau 1 sur l'architecture medallion. Décision révisée deux fois par l'utilisateur.

## 2026-11-16 — `commentaire_acheteur` comme feature potentielle (hypothèse)

- **Contexte** : examen du champ libre pour le RGPD, puis question de son utilité pour le modèle.
- **Options** : (a) exclure le champ ; (b) l'utiliser comme feature, après encodage.
- **Choix** : hypothèse (b), à vérifier.
- **Justification** : son contenu paraît utile, d'après l'utilisateur.
- **Points ouverts** : moment de rédaction par rapport à la cible ; disponibilité au moment du scoring ; sens de l'absence de commentaire ; encodage ; circularité (le modèle apprend l'avis de l'acheteur) ; tension avec la minimisation (art. 5.1.c) ; explicabilité.
- **Preuve** : —
- **Part de l'IA** : niveau 0 (challenge par questions). Hypothèse formulée par l'utilisateur.

## 2026-11-17 — Cadrage métier (C1, en cours)

- **Contexte** : pas de client réel. Ce que l'énoncé précise est cité, le reste est posé en hypothèse explicite.
- **Utilisateurs** : la direction achats (énoncé §1). Hypothèse : les acheteurs aussi, puisque la colonne `code_acheteur` rattache chaque fournisseur à un acheteur.
- **Moment et rythme** : scoring périodique, à la revue de panel (énoncé §1, et lignes C6 et C7 du §4). Hypothèse initiale : trimestriel. **Révisée** : une revue tous les 12 mois. À confirmer par l'analyse de la temporalité des données pendant l'EDA. **Constat de l'utilisateur (02/12)** : aucune observation de l'analyse brute (section 7) ne permet de confirmer le rythme d'audit ; il reste une hypothèse. Question ouverte soulevée par l'utilisateur : quel intérêt d'une solution de ML en l'état ?
  - **Fréquence de scoring (02/12, en cours)** : options envisagées par l'utilisateur : annuel, trimestriel ou mensuel, à la demande. « À la demande » est **écarté** parce que l'énoncé (§4, C7) impose un « scoring batch périodique ». Selon l'utilisateur, la fréquence de scoring est indépendante de l'horizon : le score est calculé sur la donnée disponible à date. Argument pour une fréquence plus courte qu'annuelle : avec un score annuel, un fournisseur peut faire défaut avant que le score suivant ne soit calculé. Fréquence non tranchée. **Proposition de l'agent (niveau 3, demandée par l'utilisateur)** : scoring batch **mensuel**, alerte seulement au franchissement du seuil, audit décidé par un humain. Non vérifié : la fréquence réelle de mise à jour des sources. **Retenu par l'utilisateur** (02/12, reporté dans la section 2 du notebook).
  - **Part de l'IA** : niveaux 0 et 1 (questions ; l'agent a rappelé la ligne C7 de l'énoncé et cité les sources sur la temporalité, à la demande de l'utilisateur).
- **Décision alimentée par le score** : prioriser la surveillance et la mitigation (énoncé §1). L'outil classe les fournisseurs, l'humain choisit l'action. Le déréférencement reste une décision humaine.
- **Cible** : `risque_defaut = 1` signifie que le fournisseur est **en risque** de défaut ou de rupture, pas qu'une rupture a eu lieu (dictionnaire §2.1). L'énoncé ne donne pas d'horizon. Hypothèse provisoire : 12 mois, jusqu'à la revue suivante, ce qui aligne l'horizon sur le rythme de revue. Conséquence : une prédiction ne se vérifie qu'à la revue suivante, soit 12 mois plus tard. **Remis en cause par l'utilisateur (02/12)** : l'horizon de 12 mois repose sur un rythme d'audit inconnu. Hypothèse sur l'origine du label : attribué par l'acheteur lors d'un audit, sur des critères inconnus.
- **Coût des erreurs** :
  - FN (fournisseur à risque non signalé) : rupture d'approvisionnement.
  - FP (fournisseur sain signalé) : alertes abusives et déréférencements injustifiés (énoncé, lignes C4 et C5).
  - Hypothèse : un FN coûte **10 fois plus** qu'un FP. Ce rapport servira à choisir le seuil au sprint 2. Justification, par des montants qui sont eux aussi des hypothèses non sourcées : un arrêt de ligne coûte 100 k€ par jour, un audit 10 k€. Le rapport de 10 suppose une rupture d'un seul jour, sans autre coût du côté du FP.
  - À compléter : effet d'un FP sur un fournisseur fortement dépendant du client.
- **Indicateurs de succès (C8)** : ruptures évitées et coût des arrêts de ligne. S'y ajoute la régression du délai de livraison, cible secondaire. Points ouverts : comment mesurer une rupture « évitée » quand l'action a justement empêché qu'elle se produise ; quelle valeur métier apporte la prédiction du délai.
- **Données (section 3)** :
  - Sources et gouvernance : non précisées par l'énoncé, à présenter comme limite. Piste : l'énoncé parle de « gouvernance données achats » (C1) et de « SI achats / SRM » (C7).
  - Référentiel (`referentiel_categorie_achat.csv`), sans dictionnaire dans l'énoncé, donc interprétation des noms de colonnes :
    - `criticite` : à utiliser.
    - `taux_defaut_ref_pct` comparé à `taux_defaut_qualite_pct` : le fournisseur dépasse-t-il le taux de référence de sa catégorie ?
    - `delai_ref_jours` comparé à `retards_livraison_passes_pct` : risque de retard. **Attention** : le comparer à `delai_livraison_moyen_jours`, la cible secondaire, l'introduirait dans le modèle principal, ce que le §3.2 interdit.
    - `exigence_certif` comparé à `certifie_iso` (réponse donnée par l'agent, niveau 3) : la catégorie exige-t-elle une certification que le fournisseur n'a pas ?
  - Données externes : non traité.
- **Part de l'IA** : niveau 0 et 1 (questions, puis renvoi aux sections de l'énoncé). Réponses de l'utilisateur.

## 2026-11-18 — Nature du dataset et découpage

- **Constat de l'utilisateur** : une ligne par fournisseur, hors doublons. Le dataset est une photo du panel, pas un historique de revues.
- **Nuance issue de l'analyse brute (section 7)** : la date de référencement plus l'ancienneté ne donne pas une date d'observation unique. Les points remplissent un triangle borné au 30/06/2025. La date d'observation de chaque ligne reste donc incertaine.
- **Correction apportée par l'agent** : une photo unique n'élimine pas le risque de fuite. La fuite tient aux colonnes connues a posteriori (énoncé §2 et §3.2), pas au nombre de photos.
- **Limite** : pas de validation possible sur une période ultérieure. À reporter dans le suivi (C9).
- **Choix** : découper le dataset gold en 3 lots (entraînement, validation, test), **stratifiés** sur la cible.
- **Points ouverts** :
  - proportions des lots, à chiffrer au sprint 2, en vérifiant le nombre de positifs par lot ;
  - doublons : **supprimés au passage en silver**, donc avant le découpage. Constat de l'analyse brute (sections 4 et 10) : 35 `fournisseur_id` répétés, 35 lignes en trop, toutes des copies strictement identiques. Règle retenue : supprimer les lignes identiques, et montrer le comptage avant et après dans le notebook (§3.2) ;
  - transformations (imputation, encodage) ajustées sur l'entraînement seulement ;
  - articulation avec la validation croisée demandée en C5.
- **Part de l'IA** : explication du rôle du modèle et correction sur la fuite (niveau 3, explicatif) ; choix du découpage par l'utilisateur.

## AI Act : qualification (en cours)

- **Contexte** : analyse AI Act (C2), selon la méthode de la fiche indusense 09.
- **Étape 1, finalité** : mesurer le risque associé à chaque fournisseur, pour un client dont la chaîne de production dépend de ses fournisseurs.
- **Étape 2, rôles** :
  - Déployeur : le client.
  - Fournisseur (*provider*) : le candidat. Le cas d'un outil mis en service sous le nom du client n'est pas tranché.
- **Personnes affectées** : les fournisseurs évalués, qui subissent les conséquences d'un déréférencement. L'utilisateur a d'abord répondu « le client », puis a corrigé.
- **Étape 3, pratiques interdites** : aucune. Justification de l'utilisateur : les fournisseurs sont notés sur leur capacité à livrer, donc à honorer le contrat. La notation sociale viserait plutôt un individu, par exemple un chauffeur chez un fournisseur. À consolider avec les critères de l'interdiction. Contexte : les données sont collectées dans le domaine professionnel de la relation commerciale avec le client, et le score sert à des décisions dans ce même domaine. Il n'y a donc pas de transfert d'un contexte de vie vers un autre, critère de la notation sociale interdite. Argument complet.
- **Étape 4, annexes I et III** : hors annexe III. Point le plus proche identifié par l'utilisateur : la note de crédit ou la solvabilité des personnes physiques. Argument avancé : ce point ne concerne que les personnes physiques. **Tension** : une entreprise individuelle est une personne physique (voir l'entrée RGPD). **Résolue par la finalité** : ce point de l'annexe III protège l'accès des personnes aux services essentiels, pour leur permettre « de participer pleinement à la société ou d'améliorer leur niveau de vie » (considérant cité par l'utilisateur, numéro à vérifier). Le système sécurise les approvisionnements du client, il n'accorde ni crédit ni service essentiel aux fournisseurs : hors annexe III, y compris pour les entreprises individuelles.
- **Bonnes pratiques du haut risque reprises volontairement (première version de l'utilisateur)** :
  1. Gestion des risques : maintenabilité du modèle (anti-drift, revues).
  2. Gouvernance des données : pipeline bronze/gold, architecture medallion.
  3. Documentation technique : produite et fournie.
  4. Traçabilité : journaux implémentés, consultables dans une interface (Grafana par exemple).
  5. Information du déployeur : transférabilité, documentation.
  6. Supervision humaine : incluse.
  7. Exactitude, robustesse, cybersécurité : à définir.
  8. Suivi après mise en service : à définir.
- **Obligation transversale (maîtrise de l'IA)** : documentation fournie et formation des utilisateurs du client.
- **Deuxième version (mesure, preuve, statut)** : saisie dans le formulaire https://claude.ai/artifact/A4Jxm5qEKhfi4MsnscREur, en cours de challenge. Tout est encore au statut « à faire ».
- **Reporté à la conception et à l'implémentation (17/11)** : contenu de la model card (3), traçabilité par prédiction (4), livrables au déployeur (5), ainsi que le détail de 6, 7 et 8. L'utilisateur juge le niveau de détail prématuré pour une première analyse. L'agent est d'accord.
- **Étapes restantes** : 5 (transparence), 6 (GPAI), 8 (documentation).
- **Preuve** : —
- **Part de l'IA** : rappel de cours tiré de la fiche indusense 09, puis niveau 0 (questions). Réponses formulées par l'utilisateur.

## 2026-11-16 — Présentation enrichie : site web

- **Contexte** : volonté de présenter quelque chose de plus abouti qu'un simple notebook et un support.
- **Options** : (a) notebook et support seuls ; (b) en plus, un site web regroupant l'interface client, l'API du modèle, le support et le notebook.
- **Choix** : (b). Le site vient en complément, les livrables obligatoires (notebook unique et support PPT/PDF) restent fournis.
- **Justification** : valorisation de la présentation.
- **Risque démo** : en cas de panne du site, le notebook et le support restent disponibles séparément, hors du site.
- **Points ouverts** : articulation avec C6 (esquisse d'API) et C7 (scoring batch) ; profil de l'utilisateur de l'interface ; budget temps sur les 3 semaines.
- **Preuve** : —
- **Part de l'IA** : niveau 0 (questions sur le périmètre, C6/C7 et le temps). Décision prise par l'utilisateur.
