"""Les données de départ de chaque test. pytest les recrée avant chaque test."""
import datetime

import pytest
from fastapi.testclient import TestClient

from app.depot import Depot
from app.main import creer_app
from app.modeles import SessionStationnement, ValidationBoutique
from app.service import ServiceParking

# L'heure du paiement dans tous les tests : la borne calcule à cet instant.
MAINTENANT = datetime.datetime(2026, 11, 17, 12, 0)


def horloge():
    return MAINTENANT


@pytest.fixture
def depot():
    """Étant donné : un parking de 300 places, sans voiture. Chaque test y gare
    la ou les voitures de son exemple (fixture garer)."""
    return Depot()


@pytest.fixture
def garer(depot):
    """Gare une voiture entrée depuis `duree` (comptée jusqu'à MAINTENANT) et renvoie
    l'identifiant de sa session.
    - achat_boutique : montant d'un achat validé par une boutique (RM-06) ;
    - sortie_precedente : temps écoulé entre la dernière sortie de la voiture et
      cette entrée (RM-07) ;
    - statut : EN_COURS, PAYEE ou SORTIE."""
    def garer(duree, achat_boutique=None, sortie_precedente=None, statut="EN_COURS",
              id_session="S-000125", immatriculation="123TU4567"):
        entree = MAINTENANT - duree
        if sortie_precedente is not None:
            sortie = entree - sortie_precedente
            depot.ajouter_session(SessionStationnement(
                idSession="S-000100", immatriculation=immatriculation, numeroTicket="T-000100",
                heureEntree=sortie - datetime.timedelta(hours=1), statut="SORTIE",
                heurePaiement=sortie - datetime.timedelta(minutes=5), heureSortie=sortie))
        depot.ajouter_session(SessionStationnement(
            idSession=id_session, immatriculation=immatriculation,
            numeroTicket="T-" + id_session[2:], heureEntree=entree, statut=statut,
            heurePaiement=MAINTENANT - datetime.timedelta(minutes=5) if statut != "EN_COURS" else None,
            heureSortie=MAINTENANT - datetime.timedelta(minutes=1) if statut == "SORTIE" else None))
        if achat_boutique is not None:
            depot.ajouter_validation(ValidationBoutique(
                idSession=id_session, boutique="Boutique 12", montantAchatDT=achat_boutique,
                dateHeure=entree + datetime.timedelta(minutes=10)))
        return id_session
    return garer


@pytest.fixture
def service(depot):
    """Le Service seul, sans HTTP."""
    return ServiceParking(depot, horloge)


@pytest.fixture
def client(depot):
    """Un client qui envoie de vraies requêtes HTTP à l'API."""
    return TestClient(creer_app(depot, horloge))
