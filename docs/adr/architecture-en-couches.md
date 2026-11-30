# ADR-001 : Architecture en couches

**Statut :** Accepté

## Contexte
Développement de la version 1.0 du système de gestion d'un parking payant de 300 places (réservé aux voitures, paiement en espèces, tarif horaire et validations des boutiques).

## Décision
Adopter une architecture stricte en **4 couches** :
1. **API** : Reçoit les requêtes HTTP (`POST /sessions/entree`, `POST /paiements`, `GET /occupation`), valide le format des entrées et renvoie les codes HTTP (`200`, `201`, `400`, `409`).
2. **Service** : Applique toutes les règles métier (capacité de 300 places, calcul du tarif, franchises, délai de sortie de 15 minutes) et orchestre les traitements.
3. **Dépôt** : Lit et enregistre les données sans aucune logique métier.
4. **Base de données** : Stocke l'historique durable des véhicules, sessions, paiements et interventions.

## Règle d'architecture et conséquences
* Chaque couche appelle **uniquement** la couche située juste en dessous.
* L'automobiliste, l'agent, le commerçant et la directrice communiquent exclusivement avec l'API.
* Les règles métier sont isolées dans la couche **Service**, ce qui permet de les tester facilement sans dépendre du protocole HTTP.