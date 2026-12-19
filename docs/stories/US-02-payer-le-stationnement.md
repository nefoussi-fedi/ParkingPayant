# US-02 — Calculer et payer le stationnement

En tant qu'automobiliste, je veux connaître le montant dû et payer à la borne
afin de régler mon stationnement avant de reprendre ma voiture.

**Exigences liées :** REQ-F-02, REQ-F-03, RM-01 à RM-03, RM-05, RM-06 à RM-09

**Contrat :** `POST /paiements` (docs/api/openapi.yaml) · **Séquence :** docs/diagrammes/seq-us02-paiement.png

## Exemples

Situation de départ : parking de 300 places ; 1,500 DT par heure entamée ; gratuité
ordinaire de 30 minutes ; plafond de 12 DT par période de 24 h. Le montant est calculé
à l'heure du paiement, pour la durée écoulée depuis l'entrée.

| #   | Situation                                                         | Résultat attendu                       | Règle        | Code HTTP |
|-----|-------------------------------------------------------------------|----------------------------------------|--------------|-----------|
| 1   | Durée 20 min, sans réentrée ni validation                         | 0 DT                                   | RM-01        | 201 |
| 2   | Durée exactement 30 min                                           | 0 DT                                   | RM-01        | 201 |
| 3   | Durée 31 min                                                      | 1,500 DT                               | RM-02        | 201 |
| 4   | Durée 1 h 01                                                      | 3,000 DT (2 h entamées)                | RM-02        | 201 |
| 5   | Durée 8 h 10, stationnement ordinaire                             | 12,000 DT (plafond atteint)            | RM-03        | 201 |
| 6   | Durée 26 h                                                        | 15,000 DT (12 DT + 2 h × 1,500 DT)     | RM-03        | 201 |
| 7   | Achat boutique de 50 DT ; durée 1 h 45 ; ticket validé            | 0 DT (2 h gratuites)                   | RM-06        | 201 |
| 8   | Achat boutique de 50 DT ; durée 2 h 01 ; ticket validé            | 4,500 DT (3 heures entamées)           | RM-06        | 201 |
| 9   | Sortie à 14 h 00 ; réentrée à 15 h 59 ; séjour de 20 min          | 1,500 DT (pas de gratuité)             | RM-07        | 201 |
| 10  | Sortie à 14 h 00 ; réentrée à 16 h 00 ; séjour de 20 min          | 0 DT (gratuité rétablie)               | RM-07        | 201 |
| 11  | Ticket perdu, entrée retrouvée, montant normal de 3 DT, sans validation | 8 DT (3 DT + 5 DT)               | RM-09        | 201 |
| 16  | Ticket perdu retrouvé, validation de 50 DT liée à l'entrée, durée 2 h 01 | 9,500 DT (4,500 DT + 5 DT)     | RM-06, RM-08, RM-09 | 201 |
| N1  | idSession absent                                                  | Refus : identifiant obligatoire        | Contrat      | 400 |
| N2  | Session déjà payée, voiture encore dans le parking                | Refus : session non payable            | Contrat      | 409 |
| N3  | Session déjà sortie                                               | Refus : session non payable            | Contrat      | 409 |

Les exemples 12 à 15 du TP2 ne passent pas par `POST /paiements` (TP3, section 4.3) :
l'exemple 12 (ticket introuvable, forfait de 20 DT) relève de US-05, les exemples 14 et 15
(sortie dans le délai ou après 15 minutes) relèvent de US-03, et l'exemple 13 (parking
complet) de US-01.

Tests : `tests/test_us02_exemples.py` (un test du Service et un test de l'API par exemple ;
l'exemple N1 est contrôlé par l'API seule, comme dans la séquence).

## Critères d'acceptation

Tests : `tests/test_us02_criteres.py`, un test par critère.

- [x] AC-01. Étant donné un véhicule entré depuis exactement 30 minutes sans validation,
  quand le client demande le calcul à la borne, alors le montant affiché est de 0 DT.
- [x] AC-02. Étant donné un véhicule entré depuis 31 minutes, quand le client demande le
  calcul, alors le montant affiché est de 1,500 DT.
- [x] AC-03. Étant donné un véhicule entré depuis 1 h 01, quand le client demande le calcul,
  alors le montant affiché est de 3,000 DT.
- [x] AC-04. Étant donné un véhicule entré depuis 26 heures, quand le client demande le
  calcul, alors le montant affiché est de 15,000 DT.
- [x] AC-05. Étant donné une validation boutique après un achat de 50 DT et un séjour de
  2 h 01, quand le montant est calculé, alors le montant affiché est de 4,500 DT.
- [x] AC-06. Étant donné un ticket perdu et une entrée retrouvée avec un montant normal de
  3 DT, quand le client paie, alors le montant dû est de 8 DT.
- [x] AC-07. Étant donné un paiement effectué, quand la sortie est enregistrée 12 minutes
  plus tard, alors la sortie est autorisée dans le délai prévu.

## Questions ouvertes

- Une session dont l'identifiant est bien écrit mais introuvable n'apparaît pas dans le
  contrat. Hypothèse retenue, comme pour une salle inexistante dans le TP4 : refus 400.
