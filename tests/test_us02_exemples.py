"""US-02 — Payer le stationnement : un test par exemple de la story
(docs/stories/US-02-payer-le-stationnement.md, tableau des exemples)."""
import datetime

import pytest

from app.service import Conflit, RegleNonRespectee


def h(heures=0, minutes=0):
    return datetime.timedelta(hours=heures, minutes=minutes)


EXEMPLES = [
    # n°    durée       achat   dernière sortie  ticket   statut       décision          code HTTP
    #                   boutique  avant l'entrée  perdu
    ("1",   h(0, 20),   None,   None,            False,   "EN_COURS",  "0,000 DT",       201),
    ("2",   h(0, 30),   None,   None,            False,   "EN_COURS",  "0,000 DT",       201),
    ("3",   h(0, 31),   None,   None,            False,   "EN_COURS",  "1,500 DT",       201),
    ("4",   h(1, 1),    None,   None,            False,   "EN_COURS",  "3,000 DT",       201),
    ("5",   h(8, 10),   None,   None,            False,   "EN_COURS",  "12,000 DT",      201),
    ("6",   h(26),      None,   None,            False,   "EN_COURS",  "15,000 DT",      201),
    ("7",   h(1, 45),   50,     None,            False,   "EN_COURS",  "0,000 DT",       201),
    ("8",   h(2, 1),    50,     None,            False,   "EN_COURS",  "4,500 DT",       201),
    ("9",   h(0, 20),   None,   h(1, 59),        False,   "EN_COURS",  "1,500 DT",       201),
    ("10",  h(0, 20),   None,   h(2, 0),         False,   "EN_COURS",  "0,000 DT",       201),
    ("11",  h(1, 1),    None,   None,            True,    "EN_COURS",  "8,000 DT",       201),
    ("16",  h(2, 1),    50,     None,            True,    "EN_COURS",  "9,500 DT",       201),
    ("N2",  h(1, 1),    None,   None,            False,   "PAYEE",     "déjà payée",     409),
    ("N3",  h(1, 1),    None,   None,            False,   "SORTIE",    "déjà sortie",    409),
]

par_exemple = pytest.mark.parametrize(
    "n, duree, achat, sortie_precedente, ticket_perdu, statut, attendu, code", EXEMPLES,
    ids=[f"exemple {e[0]}" for e in EXEMPLES])


def en_dt(montant):
    """3.0 devient « 3,000 DT », comme dans la story."""
    return f"{montant:.3f}".replace(".", ",") + " DT"


def decision(service, id_session, ticket_perdu):
    """Le montant encaissé, ou le message de refus (qui dit pourquoi)."""
    try:
        return en_dt(service.payer_stationnement(id_session, ticket_perdu).montantDT)
    except (RegleNonRespectee, Conflit) as refus:
        return str(refus)


@par_exemple
def test_regle(service, garer, n, duree, achat, sortie_precedente, ticket_perdu, statut, attendu, code):
    """Le Service, sans HTTP : la bonne décision, pour la bonne règle."""
    id_session = garer(duree, achat_boutique=achat, sortie_precedente=sortie_precedente, statut=statut)
    assert attendu in decision(service, id_session, ticket_perdu)


@par_exemple
def test_contrat(client, garer, n, duree, achat, sortie_precedente, ticket_perdu, statut, attendu, code):
    """L'API : même demande, même code HTTP que dans la story."""
    id_session = garer(duree, achat_boutique=achat, sortie_precedente=sortie_precedente, statut=statut)
    reponse = client.post("/paiements", json={"idSession": id_session, "ticketPerdu": ticket_perdu})
    assert reponse.status_code == code
    if code == 201:
        assert en_dt(reponse.json()["montantDT"]) == attendu


def test_contrat_exemple_n1_id_session_absent(client):
    """Exemple N1 : idSession absent. La séquence de US-02 place ce contrôle dans l'API,
    avant tout appel au Service : il n'a donc pas de test_regle."""
    reponse = client.post("/paiements", json={"ticketPerdu": False})
    assert reponse.status_code == 400
    assert "idSession" in reponse.json()["message"]
