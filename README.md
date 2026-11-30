# Système de Gestion d'un Parking Payant (v1.0)

Projet de Génie Logiciel portant sur l'analyse, la conception et la spécification d'un système de gestion automatisée pour le parking payant d'un centre commercial.

## 1. Informations générales

| Élément | Détail |
| :--- | :--- |
| **Équipe** | Fedi Nefoussi,Amine Yengui,Khalil Jebali,Wael Themri, Charfeddine neyeb |
| **Version** | 1.0 (Première version du système) |
| **Contexte** | Centre commercial (40 boutiques, 6 agents, 1 directrice) |
| **Périmètre** | 300 places réservées exclusivement aux voitures |
| **Architecture** | Architecture en 4 couches strictes (`API` -> `Service` -> `Dépôt` -> `Base de données`) |

## 2. Règles métier principales (v1.0)

* **Tarification ordinaire :** 30 premières minutes gratuites, puis 1,500 DT par heure entamée, plafonné à 12 DT par période de 24 h.
* **Validation boutique :** 2 premières heures gratuites sur validation d'un commerçant pour tout achat >= 50 DT.
* **Contrôle des accès :** Refus d'entrée à 300 véhicules présents ; délai de carence de 2 h avant nouvelle gratuité lors d'une ré-entrée.
* **Sortie et paiement :** Paiement en espèces uniquement ; délai maximum de 15 minutes après paiement pour franchir la sortie.
* **Tickets perdus :** Tarif normal majoré de 5 DT si l'entrée est retrouvée par immatriculation ; forfait fixe de 20 DT avec intervention d'un agent sinon.

## 3. Organisation du dépôt

```text
ParkingPayant/
├── README.md                                  # Présentation générale du projet
├── docs/                                      # Documentation technique et d'architecture
│   ├── adr/
│   │   └── ADR-001-architecture-en-couches.md # Justification de l'architecture en 4 couches
│   ├── api/
│   │   └── openapi.yaml                       # Contrat d'interface REST (OpenAPI 3.0.3)
│   ├── diagrammes/                            # Diagrammes UML (Cas d'utilisation, Domaine, Séquences)
│   │   ├── cas-utilisation.png
│   │   ├── modele-domaine.png
│   │   ├── seq-us01-entree.png
│   │   ├── seq-us02-paiement.png
│   │   └── seq-us10-occupation.png
│   └── reponses-client.md                     # Réponses du client aux questions de cadrage
└── tp/                                        # Livrables des travaux pratiques
    ├── TP1-cadrage.md                         # Vision, parties prenantes, périmètre et exigences
    ├── TP2-backlog-exigences.md               # Spécification fonctionnelle, règles métier et Backlog
    └── TP3-modeles-et-api.md                  # Modèle du domaine, contrats HTTP et traçabilitéQ


Tp1 done
Tp2 done
Tp3 done
Tp4 a venir