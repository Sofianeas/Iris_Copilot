# 🛠️ IRIS Copilot

# EVOLUTION BACKLOG

Version : 1.0

**Date :** 2026-10-02
**Statut du document :** Brouillon à valider
**Périmètre :** Bugs, changements, améliorations, innovations, dettes techniques et observations d'architecture.

---

# 1. Objectif et gouvernance

Le présent document constitue le registre central des évolutions et observations techniques et fonctionnelles du projet IRIS Copilot.

Il permet de centraliser les constats issus :

* des audits architecturaux ;
* des tests fonctionnels ;
* des analyses de code ;
* des retours utilisateurs ;
* des évolutions métier ;
* des observations techniques ;
* des travaux de maintenance.

Ce backlog constitue un registre intermédiaire. Il ne remplace pas les documents de référence du projet :

* `ARCHITECTURE.md`
* `ROADMAP.md`
* `CHANGELOG.md`
* `DECISIONS.md`
* `DEVELOPMENT_GUIDE.md`

**Principe fondamental : une observation enregistrée ne constitue jamais une décision d'implémentation.**

Chaque évolution suit, selon sa nature, le cycle suivant :

Observation → Analyse → Décision → Planification → Implémentation → Test → Validation → Documentation.

Aucune modification importante ne doit être réalisée sans validation explicite de Sofiane.

---

# 2. Classification

Chaque entrée possède un type principal.

| Type         | Description                                                                   |
| ------------ | ----------------------------------------------------------------------------- |
| BUG          | Dysfonctionnement avéré par rapport au comportement attendu                   |
| CHANGE       | Modification fonctionnelle ou métier souhaitée                                |
| IMPROVEMENT  | Amélioration d'un comportement ou d'un composant existant                     |
| INNOVATION   | Nouvelle capacité ou fonctionnalité envisagée                                 |
| TECH_DEBT    | Dette technique, fragilité ou maintenance différée                            |
| ARCHITECTURE | Observation ou évolution concernant l'architecture et les contrats techniques |

Le type initial est provisoire tant que l'analyse n'a pas permis de confirmer la nature exacte du sujet.

---

# 3. Cycle de vie et statuts

Les statuts suivants sont proposés pour le suivi des entrées.

| Statut      | Signification                                              |
| ----------- | ---------------------------------------------------------- |
| OBSERVED    | Observation enregistrée, pas encore analysée en profondeur |
| ANALYZING   | Analyse technique ou fonctionnelle en cours                |
| APPROVED    | Décision explicite d'accepter l'évolution                  |
| PLANNED     | Évolution intégrée dans un plan de réalisation validé      |
| IMPLEMENTED | Modification réalisée                                      |
| TESTED      | Tests exécutés et résultats disponibles                    |
| VALIDATED   | Résultat explicitement validé par le responsable du projet |
| DOCUMENTED  | Documentation de référence synchronisée                    |
| DEFERRED    | Sujet volontairement reporté                               |
| REJECTED    | Proposition explicitement rejetée                          |

Ces statuts ne forment pas une transition automatique obligatoire. Une évolution peut notamment être reportée ou rejetée après analyse.

Un statut ne peut être attribué que sur la base d'une action réellement effectuée ou d'une décision explicite.

---

# 4. Registre synthétique

| Identifiant | Sujet                                              | Type provisoire | Statut   | Priorité     |
| ----------- | -------------------------------------------------- | --------------- | -------- | ------------ |
| EV-001      | Identité client, enseigne et code Pivot ETAM       | CHANGE          | OBSERVED | À déterminer |
| EV-002      | Gestion contextuelle des pièces jointes            | CHANGE          | OBSERVED | À déterminer |
| EV-003      | Robustesse de la détection client                  | IMPROVEMENT     | OBSERVED | À déterminer |
| EV-004      | Intégration production Documentation / VectorStore | ARCHITECTURE    | OBSERVED | À déterminer |
| EV-005      | Disponibilité d'un VectorStore persistant réel     | TECH_DEBT       | OBSERVED | À déterminer |
| EV-006      | Cohérence des seuils MIN_SCORE / distance_max      | ARCHITECTURE    | OBSERVED | À déterminer |
| EV-007      | Coexistence de deux Rule Engines                   | TECH_DEBT       | OBSERVED | À déterminer |

Aucune priorité chiffrée n'est attribuée à ce stade.

---

# 5. Évolutions détaillées

---

# EV-001 — Identité client, enseigne et code Pivot ETAM

## Métadonnées

* **Identifiant :** EV-001
* **Type :** CHANGE (provisoire)
* **Statut :** OBSERVED
* **Date :** 2026-09-28
* **Origine :** Test fonctionnel de l'analyse d'un mail ETAM
* **Priorité :** À déterminer

## Constat

Lors d'un test fonctionnel portant sur une demande d'intervention ETAM, la détection automatique du client n'a pas correctement identifié le client à partir du mail.

Le mail mentionnait notamment « Etam Lingerie » et la demande a pu être traitée après sélection manuelle du client ETAM.

Les observations métier communiquées indiquent que le référentiel Pivot peut représenter les demandes du groupe avec différentes appellations, notamment :

* Etam ;
* Undiz ;
* Invest21.

Une distinction pourrait être nécessaire entre l'identité du client IRIS, l'enseigne commerciale et le code client du référentiel Pivot.

## Problème

Le modèle actuel de reconnaissance ou de représentation des clients pourrait ne pas couvrir les différentes formes d'identification utilisées dans les communications et les référentiels métier.

Le problème exact reste à établir.

## Comportement actuel

* La détection automatique a échoué lors du test concerné.
* La sélection manuelle d'ETAM a permis de poursuivre le traitement.
* Des informations métier indiquent plusieurs appellations possibles dans Pivot.

Ces observations ne permettent pas encore de conclure sur le mécanisme technique responsable.

## Comportement cible

Disposer d'une représentation cohérente permettant de distinguer, si le besoin est confirmé :

* le client canonique IRIS ;
* l'enseigne ou la marque ;
* les alias reconnus ;
* le code utilisé dans les référentiels opérationnels.

La détection doit être fiable et préserver les distinctions entre des clients potentiellement différents.

## Hypothèses

* Le client canonique pourrait être ETAM.
* UNDIZ pourrait représenter une enseigne rattachée à ce contexte client.
* INVEST21 pourrait correspondre à un code Pivot utilisé dans certains traitements.

Ces associations restent à vérifier dans les sources métier et dans le code.

Une simple conversion en majuscules ne constitue pas une réponse suffisante tant que le modèle d'identité n'a pas été étudié.

## Impact potentiel

* Mauvaise identification client.
* Application de règles métier incorrectes.
* Génération d'un ticket avec un mauvais code.
* Risque de confusion entre plusieurs enseignes ou entités.
* Impact potentiel sur les autres clients si la stratégie de détection est transversale.

## Composants concernés

À vérifier :

* `pages/analyse_mail.py`
* `app/services/parser_service.py`
* `app/services/mail_analysis_service.py`
* `app/services/router_service.py`
* agent ETAM ;
* règles client ;
* référentiels et fichiers métier ETAM.

## Critères d'acceptation

À définir après l'audit.

Les critères devront notamment couvrir :

* la reconnaissance des différentes appellations validées ;
* la séparation entre client, enseigne et code métier ;
* l'absence de confusion avec des clients distincts ;
* la possibilité de corriger manuellement une identification ambiguë.

## Tests à prévoir

* Mail mentionnant Etam.
* Mail mentionnant Undiz.
* Mail contenant uniquement un code métier.
* Mail mentionnant plusieurs entités.
* Mail ambigu.
* Sélection manuelle après échec de détection.
* Tests de non-régression sur les autres clients.

## Décision

À décider après audit.

Aucune modification du modèle d'identification n'est autorisée à ce stade.

## Notes

Cette évolution est distincte d'EV-003 : EV-001 concerne le modèle d'identité et les relations entre les entités ; EV-003 concerne la robustesse du mécanisme de détection.

---

# EV-002 — Gestion contextuelle des pièces jointes

## Métadonnées

* **Identifiant :** EV-002
* **Type :** CHANGE (provisoire)
* **Statut :** OBSERVED
* **Date :** 2026-09-30
* **Origine :** Test fonctionnel et retour utilisateur
* **Priorité :** À déterminer

## Constat

L'interface d'analyse des mails semble imposer une pièce jointe pour certains clients, notamment ETAM, AXE E-SANTE et DYNAMIZ PHARMA.

Or, toutes les demandes reçues ne comportent pas nécessairement de document joint.

Certaines demandes peuvent être suffisamment détaillées dans le corps du mail. D'autres nécessitent des informations contenues dans un formulaire ou un fichier complémentaire.

## Problème

Une exigence de pièce jointe appliquée systématiquement à un client pourrait empêcher le traitement de demandes pour lesquelles le mail contient suffisamment d'informations.

À l'inverse, rendre toutes les pièces jointes facultatives pourrait conduire à traiter des demandes incomplètes.

## Comportement actuel

Les observations indiquent l'existence de conditions de traitement liées à certains clients dans l'interface.

La portée exacte de ces conditions, leur justification métier et leur propagation dans les autres composants restent à vérifier.

## Comportement cible

Le traitement doit distinguer trois situations :

* **Facultative :** le mail contient suffisamment d'informations.
* **Enrichissante :** la pièce jointe apporte des informations complémentaires utiles.
* **Obligatoire :** une règle métier ou un type de demande impose le document.

L'absence d'un fichier ne doit pas bloquer inutilement le traitement.

Si le document est réellement obligatoire, l'application doit expliquer la raison du blocage et indiquer ce qui est attendu.

## Hypothèses

* Les exigences peuvent varier selon le client.
* Elles peuvent également varier selon le type de demande.
* Les pièces jointes peuvent être des formulaires métier ou des fichiers d'enrichissement.
* Certaines contraintes actuellement codées dans l'interface pourraient être trop générales.

À confirmer par audit.

## Impact potentiel

* Blocage injustifié de demandes.
* Perte de temps pour les agents Help Desk.
* Traitement de demandes incomplètes.
* Incohérences entre les règles métier et l'interface.

## Composants concernés

À vérifier :

* `pages/analyse_mail.py`
* `app/services/parser_service.py`
* `app/services/mail_analysis_service.py`
* agents clients ;
* règles métier relatives aux documents ;
* éventuels services de validation.

## Critères d'acceptation

À définir après validation des exigences métier.

Ils devront couvrir les trois situations : facultative, enrichissante et obligatoire.

## Tests à prévoir

* Mail seul, informations suffisantes.
* Mail seul, informations insuffisantes.
* Mail accompagné d'un formulaire valide.
* Mail accompagné d'un document inutilisable.
* Pièce jointe obligatoire absente.
* Pièce jointe facultative absente.
* Plusieurs pièces jointes.

## Décision

À décider après audit métier et technique.

Aucune suppression générale des contrôles de pièces jointes n'est autorisée à ce stade.

## Notes

L'objectif est de rendre les exigences contextuelles, pas de supprimer les contrôles de complétude.

---

# EV-003 — Robustesse de la détection client

## Métadonnées

* **Identifiant :** EV-003
* **Type :** IMPROVEMENT (provisoire)
* **Statut :** OBSERVED
* **Date :** 2026-09-28
* **Origine :** Échec de détection lors du test fonctionnel ETAM
* **Priorité :** À déterminer

## Constat

Lors du test du mail ETAM, la détection automatique n'a pas identifié correctement le client alors que le contenu mentionnait son nom sous la forme « Etam ».

La sélection manuelle a permis de poursuivre le traitement.

## Problème

Le mécanisme de détection pourrait être insuffisamment robuste face aux variations de casse, de formulation, aux alias ou aux contextes ambigus.

Le mécanisme responsable de l'échec reste à identifier.

## Comportement actuel

Un cas d'échec est observé sur le mail de référence ETAM.

Aucune conclusion générale sur les performances de la détection ne peut être tirée à partir de ce seul exemple.

## Comportement cible

Améliorer la détection du client tout en préservant :

* la précision ;
* la gestion des ambiguïtés ;
* la traçabilité du résultat ;
* la possibilité de sélection ou de correction manuelle ;
* l'absence de fausses identifications.

## Hypothèses

Les causes potentielles à examiner sont :

* normalisation textuelle ;
* règles de reconnaissance ;
* alias incomplets ;
* ordre d'exécution des traitements ;
* conflits entre plusieurs noms de clients ;
* dépendance au contexte du mail.

Aucune de ces causes n'est confirmée.

## Impact potentiel

* Sélection du mauvais agent.
* Application de règles client inadaptées.
* Échec de traitement.
* Corrections manuelles répétées.
* Risque de régression lors d'une modification transversale.

## Composants concernés

À vérifier :

* `app/services/router_service.py`
* `app/services/parser_service.py`
* `app/services/mail_analysis_service.py`
* `pages/analyse_mail.py`
* agents et référentiels clients.

## Critères d'acceptation

À établir à partir d'un jeu de tests représentatif.

Il devra inclure des variations textuelles, des cas ambigus et des situations dans lesquelles le client n'est pas identifiable.

## Tests à prévoir

* Variations de casse.
* Alias connus.
* Noms d'enseignes.
* Mentions multiples.
* Noms proches.
* Absence de mention du client.
* Détection correcte sur plusieurs clients existants.
* Gestion des cas ambigus.

## Décision

À décider après audit.

Aucune modification de l'algorithme de détection n'est autorisée à ce stade.

## Notes

EV-003 porte sur le mécanisme de détection. EV-001 porte sur la structure des identités et leurs relations.

---

# EV-004 — Intégration production Documentation / VectorStore

## Métadonnées

* **Identifiant :** EV-004
* **Type :** ARCHITECTURE
* **Statut :** OBSERVED
* **Date :** 2026-09-30
* **Origine :** Audit du Documentation Workflow
* **Priorité :** À déterminer

## Constat

Les composants du Documentation Workflow ont été identifiés :

* contrats Provider ;
* contrats Repository ;
* implémentations de providers ;
* implémentations de repositories ;
* workflow de documentation ;
* adaptateur vers le service VectorStore.

Les audits précédents n'ont pas identifié de composition de production reliant effectivement ces composants dans l'application.

## Problème

La présence des composants et de leurs contrats ne garantit pas leur utilisation opérationnelle.

Une intégration incomplète pourrait empêcher le recours au nouveau workflow depuis les interfaces ou les services de l'application.

## Comportement actuel

Selon les recherches déjà effectuées :

* `DocumentationWorkflow` existe ;
* `VectorStoreDocumentationProvider` existe ;
* `DocumentationRepository` existe ;
* aucun instanciement de production de la chaîne n'a été identifié ;
* aucun chemin de persistance de production n'a été identifié.

Ces constats restent soumis à une vérification sur l'état actuel du dépôt.

## Comportement cible

Disposer d'une intégration explicite, testable et documentée du workflow de documentation, lorsque les prérequis techniques et fonctionnels auront été validés.

Cette intégration devra respecter les responsabilités des couches existantes et préserver la séparation entre UI, orchestration, providers, repositories et infrastructure.

## Hypothèses

Le framework pourrait être prêt au niveau des contrats et des composants, mais incomplet au niveau de la composition de production.

Cette hypothèse ne signifie pas que tous les composants sont déjà prêts pour la production.

## Impact potentiel

* Fonctionnalité de documentation non accessible depuis l'application.
* Multiplication de chemins de traitement concurrents.
* Difficulté à tester le comportement réel.
* Risque de divergence entre architecture déclarée et fonctionnement effectif.

## Composants concernés

* `app/providers/`
* `app/repositories/`
* `app/workflows/`
* `app/services/vectorstore_service.py`
* points d'entrée et composition de l'application ;
* configuration de l'environnement.

## Critères d'acceptation

À définir après validation de l'architecture cible.

Les critères devront notamment couvrir :

* l'initialisation contrôlée des composants ;
* la configuration des dépendances ;
* la gestion des erreurs ;
* la traçabilité ;
* l'absence de dépendance directe à Streamlit dans le workflow ;
* des tests d'intégration reproductibles.

## Tests à prévoir

* Construction du workflow avec dépendances contrôlées.
* Exécution avec repository contenant une réponse.
* Exécution avec fallback provider.
* Provider indisponible.
* Résultat vide.
* Erreur de configuration.
* Test d'intégration avec un VectorStore de test.

## Décision

À décider après audit et définition des prérequis.

Aucun wiring de production n'est autorisé à ce stade.

## Notes

EV-004 porte sur la composition et l'intégration applicative.

EV-005 porte sur l'existence et la disponibilité de l'infrastructure persistante et des données nécessaires.

---

# EV-005 — Disponibilité d'un VectorStore persistant réel

## Métadonnées

* **Identifiant :** EV-005
* **Type :** TECH_DEBT (provisoire)
* **Statut :** OBSERVED
* **Date :** 2026-09-30
* **Origine :** Audit de l'infrastructure VectorStore
* **Priorité :** À déterminer

## Constat

Le service `vectorstore_service.py` contient des fonctions d'ingestion et de recherche reposant sur ChromaDB.

Cependant, les audits réalisés n'ont pas identifié de corpus métier local réellement configuré ni de chemin de persistance opérationnel dans la composition de production.

Les sources métier attendues sont décrites dans le code, mais leur présence physique dans l'environnement audité n'a pas été établie.

## Problème

Sans corpus disponible, stratégie de persistance et configuration explicite, l'infrastructure de récupération documentaire ne peut pas être considérée comme opérationnelle en production.

## Comportement actuel

Les constats précédents indiquent :

* service d'ingestion existant ;
* collections organisées par client ;
* embeddings configurés dans le code ;
* chemins de sources fournis en paramètres ;
* absence de chemin de persistance de production identifié ;
* absence de corpus métier identifié dans l'environnement audité.

## Comportement cible

Disposer d'une infrastructure documentaire reproductible, persistante, traçable et exploitable par les workflows autorisés.

Le cycle devra préciser :

* les sources officielles ;
* la validation des documents ;
* la stratégie d'ingestion ;
* la persistance ;
* la mise à jour ;
* la gestion des versions ;
* les contrôles de qualité ;
* la stratégie de restauration ou de reconstruction.

## Hypothèses

* Les sources métier pourraient être conservées hors du dépôt local.
* Le corpus pourrait être disponible dans un autre environnement.
* La stratégie de construction actuelle pourrait nécessiter des améliorations avant toute exploitation réelle.

Ces hypothèses restent à vérifier.

## Impact potentiel

* Documentation indisponible.
* Réponses sans source fiable.
* Difficultés de reproduction.
* Incohérences entre les documents et les données indexées.
* Risque de reconstruction destructive non maîtrisée.

## Composants concernés

* `app/services/vectorstore_service.py`
* `app/config/rag_settings.py`
* `scripts/construire_vectorstore.py`
* corpus métier ;
* configuration et environnement d'exécution ;
* stockage persistant ChromaDB.

## Critères d'acceptation

À définir après audit des données et de l'infrastructure.

Ils devront notamment vérifier :

* l'identification des sources officielles ;
* la reproductibilité de la construction ;
* la séparation des données par client ;
* la cohérence des métadonnées ;
* la persistance des collections ;
* la capacité de recherche ;
* la sécurité des opérations de mise à jour.

## Tests à prévoir

* Audit de corpus.
* Ingestion sur environnement de test.
* Reconstruction contrôlée.
* Recherche par client.
* Vérification des métadonnées.
* Contrôle des résultats après redémarrage.
* Vérification du comportement en cas de source manquante.

## Décision

À décider après clarification du corpus, de l'environnement et de la stratégie de persistance.

Aucune construction réelle n'est autorisée à ce stade.

## Notes

La reconstruction complète actuellement décrite dans le service ne doit pas être assimilée à une stratégie incrémentale de mise à jour.

---

# EV-006 — Cohérence des paramètres MIN_SCORE et distance_max

## Métadonnées

* **Identifiant :** EV-006
* **Type :** ARCHITECTURE
* **Statut :** OBSERVED
* **Date :** 2026-09-30
* **Origine :** Audit de la configuration RAG et du Documentation Workflow
* **Priorité :** À déterminer

## Constat

Le fichier `app/config/rag_settings.py` définit notamment :

* `MIN_SCORE = 0.0`
* `MAX_RESULTS = 3`
* `ENABLE_RAG = True`

Le provider `VectorStoreDocumentationProvider` utilise quant à lui un paramètre `distance_max`, facultatif, pour contrôler l'acceptation des résultats.

Les audits précédents n'ont pas établi de lien fonctionnel direct entre `MIN_SCORE` et `distance_max` dans le nouveau workflow.

## Problème

La coexistence de plusieurs paramètres de pertinence peut créer une ambiguïté sur la manière dont les résultats sont filtrés.

Le nom `MIN_SCORE` ne permet pas, à lui seul, de déterminer si la valeur représente une similarité, un score normalisé ou une distance.

## Comportement actuel

* `MIN_SCORE` est défini dans la configuration.
* `distance_max` existe au niveau du provider.
* La calibration réelle de ces valeurs n'a pas été établie.
* Leur utilisation exacte doit être vérifiée dans toutes les chaînes RAG concernées.

## Comportement cible

Disposer d'une stratégie de pertinence cohérente et documentée.

Elle devra préciser :

* la métrique utilisée ;
* le sens de variation du score ;
* les seuils ;
* les paramètres applicables à chaque workflow ;
* les conditions de rejet ;
* les modalités de calibration ;
* les différences entre anciens et nouveaux mécanismes RAG.

## Hypothèses

* Les deux paramètres pourraient appartenir à des générations différentes de l'architecture.
* `MIN_SCORE` pourrait être un reliquat d'une configuration antérieure.
* `distance_max` pourrait être le paramètre réellement utilisé par le nouveau provider.

Ces hypothèses sont à vérifier.

## Impact potentiel

* Acceptation de résultats non pertinents.
* Rejet de résultats utiles.
* Comportements incohérents entre workflows.
* Difficulté à interpréter les scores et à justifier les réponses.

## Composants concernés

* `app/config/rag_settings.py`
* `app/providers/`
* `app/services/vectorstore_service.py`
* anciens services RAG ;
* tests de pertinence.

## Critères d'acceptation

À définir après inspection des métriques et évaluation sur un jeu de requêtes de référence.

Les critères devront mesurer la qualité de récupération et les effets des seuils sur les résultats.

## Tests à prévoir

* Résultats très pertinents.
* Résultats peu pertinents.
* Aucun résultat.
* Distances à la limite du seuil.
* Comparaison des comportements entre workflows.
* Tests de non-régression après calibration.

## Décision

À décider après audit et expérimentation.

Aucune valeur de seuil ne doit être modifiée ou déclarée optimale à ce stade.

## Notes

La pertinence des résultats est une propriété empirique. La simple cohérence des noms ou des paramètres ne suffit pas à démontrer une bonne qualité de récupération.

---

# EV-007 — Coexistence de deux Rule Engines

## Métadonnées

* **Identifiant :** EV-007
* **Type :** TECH_DEBT (provisoire)
* **Statut :** OBSERVED
* **Date :** 2026-09-30
* **Origine :** Audit de l'architecture des règles
* **Priorité :** À déterminer

## Constat

Deux fichiers d'implémentation du moteur de règles ont été identifiés :

* `app/rules/rule_engine.py`
* `app/services/rule_engine.py`

Les audits précédents indiquent que la version située dans `app/services/` est utilisée par plusieurs agents et par le service d'analyse des mails.

La version située dans `app/rules/` semble correspondre à une implémentation harmonisée plus récente, mais aucun usage applicatif direct n'a été identifié lors des recherches précédentes.

## Problème

La coexistence de deux moteurs aux responsabilités potentiellement proches peut provoquer :

* une ambiguïté sur l'implémentation de référence ;
* une duplication de logique ;
* des écarts de comportement ;
* une complexité de maintenance ;
* des difficultés lors de l'évolution des contrats de règles.

Cependant, l'existence de deux fichiers ne suffit pas à démontrer qu'il s'agit d'une duplication inutile.

## Comportement actuel

Les observations antérieures indiquent :

* une version active dans `app/services/` ;
* une version dans `app/rules/` sans import applicatif direct identifié ;
* des différences d'implémentation et de contrats à analyser ;
* des tests principalement associés à la version active.

## Comportement cible

Disposer d'une architecture de règles claire, dont les responsabilités, les contrats et l'implémentation de référence sont explicitement documentés.

Toute convergence ou suppression éventuelle devra être justifiée par l'analyse des usages et de l'impact.

## Hypothèses

* Le fichier dans `app/rules/` pourrait être une implémentation préparatoire ou un reliquat d'évolution.
* Les deux versions pourraient contenir des comportements différents.
* Certains usages indirects ou dynamiques pourraient ne pas être détectés par une recherche textuelle simple.

Aucune de ces hypothèses n'est confirmée.

## Impact potentiel

* Régressions métier.
* Incohérences de règles.
* Complexité accrue de maintenance.
* Confusion lors de futures évolutions.
* Couverture de tests insuffisante sur certaines règles.

## Composants concernés

* `app/rules/rule_engine.py`
* `app/services/rule_engine.py`
* `app/rules/base_rule.py`
* `app/rules/client_rule.py`
* `app/rules/priority_rule.py`
* agents clients ;
* `app/services/mail_analysis_service.py`
* tests associés.

## Critères d'acceptation

À définir après cartographie des dépendances et comparaison des comportements.

Ils devront notamment garantir :

* la conservation des règles métier validées ;
* la couverture des usages existants ;
* l'absence de régression ;
* une responsabilité clairement attribuée à chaque composant.

## Tests à prévoir

* Cartographie statique des imports.
* Recherche des usages indirects.
* Comparaison des résultats des deux moteurs sur des cas de référence.
* Tests des règles client et priorité.
* Tests d'isolation des erreurs.
* Tests de non-régression des agents concernés.

## Décision

À décider après audit d'impact.

Aucune suppression, fusion ou migration n'est autorisée à ce stade.

## Notes

La présence d'un composant sans import direct identifié n'est pas une preuve suffisante de son inutilité.

---

# 6. Règles de mise à jour du backlog

Chaque nouvelle entrée doit posséder un identifiant unique et stable.

Une entrée existante ne doit pas être supprimée simplement parce que le sujet est résolu ou abandonné. Son statut et ses notes doivent être mis à jour pour préserver l'historique utile.

Les évolutions importantes peuvent entraîner une mise à jour d'autres documents de référence, mais uniquement après validation.

Une évolution validée doit être traçable jusqu'aux changements réalisés et aux tests correspondants.

Les observations doivent être réévaluées lorsque de nouvelles preuves techniques ou métier apparaissent.

---

# 7. Gouvernance et audit officiel

Le backlog s'inscrit dans la grille d'audit officielle du projet :

A. Référentiel documentaire
↓
B. Architecture réelle
↓
C. VectorStore / Documentation
↓
D. Phase 2
↓
E. Synchronisation documentaire

Aucune divergence ne doit entraîner automatiquement une modification.

Il faut d'abord établir si elle correspond à :

* une évolution architecturale légitime ;
* un écart documentaire ;
* un défaut technique ;
* une dette historique ;
* ou une décision qui reste à prendre.

---

# 8. Historique du document

| Version | Date       | Description                                                                                |
| ------- | ---------- | ------------------------------------------------------------------------------------------ |
| 1.0     | 2026-10-02 | Première proposition de registre, sept observations initiales, gouvernance et cycle de vie |

**État :** proposition en attente de validation explicite avant intégration dans le dépôt.
