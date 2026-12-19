"""Couche API : reçoit les requêtes HTTP et renvoie les réponses (ADR-001).
Aucune règle métier ici : elles sont toutes dans le Service."""
import datetime

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

from app.depot import Depot
from app.modeles import DemandePaiement, Erreur, Paiement, SessionStationnement, ValidationBoutique
from app.service import Conflit, RegleNonRespectee, ServiceParking


def reponse_refus(description):
    """Une réponse d'erreur du contrat : un objet Erreur, avec sa description."""
    return {"model": Erreur, "description": description}


def creer_app(depot, horloge=datetime.datetime.now):
    service = ServiceParking(depot, horloge)
    app = FastAPI(title="Gestion du parking payant", version="1.0.0")

    @app.exception_handler(RequestValidationError)
    def demande_mal_ecrite(requete, erreur):
        # 1. idSession valide ? (séquence US-02 : vérifié par l'API, sans lecture)
        return JSONResponse(status_code=400, content={
            "message": "Demande invalide : idSession est obligatoire et s'écrit S-000125."})

    @app.post("/paiements", summary="Calculer et enregistrer un paiement (US-02)", status_code=201,
              response_model=Paiement, response_description="Paiement enregistré",
              responses={400: reponse_refus("Identifiant de session absent ou mal écrit"),
                         409: reponse_refus("Session non payable dans son état actuel "
                                            "(déjà payée ou déjà sortie)")})
    def payer(demande: DemandePaiement):
        try:
            return service.payer_stationnement(demande.idSession, demande.ticketPerdu)
        except RegleNonRespectee as refus:
            return JSONResponse(status_code=400, content={"message": str(refus)})
        except Conflit as refus:
            return JSONResponse(status_code=409, content={"message": str(refus)})

    app.openapi = lambda: contrat(app)
    return app


def contrat(app):
    """Le contrat affiché sur /docs. FastAPI y ajoute une réponse 422 que notre
    contrat n'a pas (une demande mal écrite reçoit 400) : on la retire."""
    if app.openapi_schema is None:
        schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
        for operations in schema["paths"].values():
            for operation in operations.values():
                operation["responses"].pop("422", None)
        for nom in ("HTTPValidationError", "ValidationError"):
            schema["components"]["schemas"].pop(nom, None)
        app.openapi_schema = schema
    return app.openapi_schema


def depot_de_demonstration():
    """Quelques sessions pour essayer POST /paiements sur /docs.
    Elle revient à chaque redémarrage."""
    depot = Depot()
    maintenant = datetime.datetime.now().replace(microsecond=0)
    depot.ajouter_session(SessionStationnement(
        idSession="S-000125", immatriculation="123TU4567", numeroTicket="T-000125",
        heureEntree=maintenant - datetime.timedelta(hours=1, minutes=1)))
    depot.ajouter_session(SessionStationnement(
        idSession="S-000126", immatriculation="200TU1234", numeroTicket="T-000126",
        heureEntree=maintenant - datetime.timedelta(hours=2, minutes=1)))
    depot.ajouter_validation(ValidationBoutique(
        idSession="S-000126", boutique="Boutique 12", montantAchatDT=50,
        dateHeure=maintenant - datetime.timedelta(hours=1)))
    return depot


# L'application lancée par : uvicorn app.main:app --reload
app = creer_app(depot_de_demonstration())
