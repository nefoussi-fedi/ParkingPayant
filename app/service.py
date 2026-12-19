"""Couche Service : applique les règles métier (ADR-001).
Les montants sont calculés en millimes (1 DT = 1000 millimes) pour éviter les
erreurs d'arrondi, puis renvoyés en DT."""
import datetime
import math

from app.modeles import Paiement

# Le barème de la v1 (TP2, règles RM-01 à RM-09)
FRANCHISE_ORDINAIRE = datetime.timedelta(minutes=30)    # RM-01
TARIF_HEURE = 1500                                      # RM-02 : 1,500 DT par heure entamée
PLAFOND_PERIODE = 12000                                 # RM-03 : 12 DT par période de 24 h
PERIODE = datetime.timedelta(hours=24)                  # RM-03
DELAI_SORTIE = datetime.timedelta(minutes=15)           # RM-05
ACHAT_MINIMUM_DT = 50                                   # RM-06
FRANCHISE_BOUTIQUE = datetime.timedelta(hours=2)        # RM-06
DELAI_REENTREE = datetime.timedelta(hours=2)            # RM-07
FRAIS_TICKET_PERDU = 5000                               # RM-09 : 5 DT

UNE_HEURE = datetime.timedelta(hours=1)


class RegleNonRespectee(Exception):
    """La demande elle-même est fausse : code 400."""


class Conflit(Exception):
    """La demande est correcte, mais l'état actuel l'empêche : code 409."""


def heures_entamees(duree):
    """1 h 01 donne 2 : chaque heure commencée compte (RM-02)."""
    return math.ceil(duree / UNE_HEURE)


def montant_stationnement(duree, franchise):
    """Le montant normal en millimes, pour une durée comptée depuis l'entrée.
    Dans la franchise : 0 (RM-01, RM-06, RM-07). Au-delà : chaque heure entamée depuis
    l'entrée est due (RM-02), plafonnée à 12 DT par période de 24 h ; la période
    suivante se paie de la même façon, sans nouvelle gratuité (RM-03, D-03)."""
    if duree <= franchise:
        return 0
    total = 0
    reste = duree
    while reste > datetime.timedelta(0):
        periode = min(reste, PERIODE)
        total += min(heures_entamees(periode) * TARIF_HEURE, PLAFOND_PERIODE)
        reste -= periode
    return total


class ServiceParking:
    def __init__(self, depot, horloge=datetime.datetime.now):
        self.depot = depot
        self.horloge = horloge  # l'heure du paiement ; les tests la fixent

    def franchise(self, session, validation, derniere_sortie):
        """La durée gratuite de cette session."""
        if validation is not None and validation.montantAchatDT >= ACHAT_MINIMUM_DT:
            return FRANCHISE_BOUTIQUE                    # RM-06, valable même à la réentrée
        if derniere_sortie is not None and session.heureEntree - derniere_sortie < DELAI_REENTREE:
            return datetime.timedelta(0)                 # RM-07 : réentrée moins de 2 h après
        return FRANCHISE_ORDINAIRE                       # RM-01

    def payer_stationnement(self, id_session, ticket_perdu=False):
        """US-02 — plan : docs/diagrammes/seq-us02-paiement.png
        (l'API a déjà vérifié que idSession est bien écrit)."""
        maintenant = self.horloge()

        # 1. Lire la session. Payable ?
        session = self.depot.lire_session(id_session)
        if session is None:
            raise RegleNonRespectee(f"La session {id_session} n'existe pas.")
        if session.statut == "PAYEE":
            raise Conflit(f"La session {id_session} est non payable : elle est déjà payée.")
        if session.statut == "SORTIE":
            raise Conflit(f"La session {id_session} est non payable : la voiture est déjà sortie.")

        # 2. Lire la validation et la dernière sortie du véhicule.
        validation = self.depot.lire_validation(id_session)
        derniere_sortie = self.depot.lire_derniere_sortie(session.immatriculation,
                                                          avant=session.heureEntree)

        # 3. Calculer le montant (RM-01 à RM-03, RM-06 à RM-09).
        duree = maintenant - session.heureEntree
        montant = montant_stationnement(duree, self.franchise(session, validation, derniere_sortie))
        if ticket_perdu:
            montant += FRAIS_TICKET_PERDU                # RM-08, RM-09 : entrée retrouvée + 5 DT

        # 4. Enregistrer le paiement en espèces (D-01). Il ne sera plus modifié (RM-10) ;
        #    l'heure de paiement déclenche le délai de sortie de 15 minutes (RM-05).
        return self.depot.enregistrer_paiement(Paiement(
            idPaiement=self.depot.prochain_id_paiement(), idSession=id_session,
            montantDT=montant / 1000, mode="especes", dateHeure=maintenant))

    def sortie_dans_le_delai(self, id_session, heure_sortie):
        """RM-05 (critère AC-07) : la sortie est autorisée dans les 15 minutes qui suivent
        le paiement. Au-delà, alerte : un agent intervient avec un motif (D-02)."""
        session = self.depot.lire_session(id_session)
        if session is None or session.heurePaiement is None:
            raise Conflit(f"La session {id_session} n'est pas payée.")
        return heure_sortie - session.heurePaiement <= DELAI_SORTIE
