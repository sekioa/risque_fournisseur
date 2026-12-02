# Journal de décisions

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
- **Moment et rythme** : scoring périodique, à la revue de panel (énoncé §1, et lignes C6 et C7 du §4). Hypothèse initiale : trimestriel. **Révisée** : une revue tous les 12 mois. À confirmer par l'analyse de la temporalité des données pendant l'EDA.
- **Décision alimentée par le score** : prioriser la surveillance et la mitigation (énoncé §1). L'outil classe les fournisseurs, l'humain choisit l'action. Le déréférencement reste une décision humaine.
- **Cible** : `risque_defaut = 1` signifie que le fournisseur est **en risque** de défaut ou de rupture, pas qu'une rupture a eu lieu (dictionnaire §2.1). L'énoncé ne donne pas d'horizon. Hypothèse provisoire : 12 mois, jusqu'à la revue suivante, ce qui aligne l'horizon sur le rythme de revue. Conséquence : une prédiction ne se vérifie qu'à la revue suivante, soit 12 mois plus tard.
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
