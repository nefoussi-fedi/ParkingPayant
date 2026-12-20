"""Les classes du modèle du domaine (docs/diagrammes/modele-domaine.png).
Elles servent aussi de schémas au contrat d'API (docs/api/openapi.yaml)."""
import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

ID_SESSION = r"^S-[0-9]{6}$"  # un identifiant de session écrit « S-000125 »


class SessionStationnement(BaseModel):
    """Le cycle entrée → paiement → sortie d'une voiture (REQ-F-01 à REQ-F-04)."""
    idSession: str
    immatriculation: str
    heureEntree: datetime.datetime
    numeroTicket: str
    statut: Literal["EN_COURS", "PAYEE", "SORTIE"] = "EN_COURS"
    heurePaiement: Optional[datetime.datetime] = None
    heureSortie: Optional[datetime.datetime] = None


class ValidationBoutique(BaseModel):
    """Validation enregistrée avec l'entrée, une seule fois par session (D-04, RM-06, RM-08)."""
    idSession: str
    boutique: str
    montantAchatDT: float
    dateHeure: datetime.datetime


class Paiement(BaseModel):
    """Un encaissement, jamais modifié ni supprimé (REQ-F-05, RM-10)."""
    idPaiement: str
    idSession: str
    montantDT: float
    mode: Literal["especes"] = "especes"
    dateHeure: datetime.datetime


class DemandePaiement(BaseModel):
    """Ce que la borne envoie avec POST /paiements. Le montant n'est jamais envoyé :
    le Service le calcule."""
    idSession: str = Field(pattern=ID_SESSION)
    ticketPerdu: bool = False

    model_config = {"json_schema_extra": {"examples": [
        {"idSession": "S-000125", "ticketPerdu": False}]}}


class Erreur(BaseModel):
    message: str
