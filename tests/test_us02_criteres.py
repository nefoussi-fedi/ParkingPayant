"""US-02 — Payer le stationnement : un test par critère d'acceptation
(docs/stories/US-02-payer-le-stationnement.md, AC-01 à AC-07)."""
import datetime


def h(heures=0, minutes=0):
    return datetime.timedelta(hours=heures, minutes=minutes)


def payer(client, id_session, ticket_perdu=False):
    return client.post("/paiements", json={"idSession": id_session, "ticketPerdu": ticket_perdu})


def test_ac01_30_minutes_sans_validation_0_dt(client, garer):
    # Étant donné : un véhicule entré depuis exactement 30 minutes, sans validation
    id_session = garer(h(0, 30))
    # Quand : le client demande le calcul à la borne
    reponse = payer(client, id_session)
    # Alors : le montant est de 0 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 0


def test_ac02_31_minutes_1500_dt(client, garer):
    # Étant donné : un véhicule entré depuis 31 minutes
    id_session = garer(h(0, 31))
    # Quand : le client demande le calcul
    reponse = payer(client, id_session)
    # Alors : le montant est de 1,500 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 1.5


def test_ac03_1h01_3000_dt(client, garer):
    # Étant donné : un véhicule entré depuis 1 h 01
    id_session = garer(h(1, 1))
    # Quand : le client demande le calcul
    reponse = payer(client, id_session)
    # Alors : le montant est de 3,000 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 3.0


def test_ac04_26_heures_15000_dt(client, garer):
    # Étant donné : un véhicule entré depuis 26 heures
    id_session = garer(h(26))
    # Quand : le client demande le calcul
    reponse = payer(client, id_session)
    # Alors : le montant est de 15,000 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 15.0


def test_ac05_validation_boutique_2h01_4500_dt(client, garer):
    # Étant donné : une validation boutique après un achat de 50 DT et un séjour de 2 h 01
    id_session = garer(h(2, 1), achat_boutique=50)
    # Quand : le montant est calculé
    reponse = payer(client, id_session)
    # Alors : le montant est de 4,500 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 4.5


def test_ac06_ticket_perdu_entree_retrouvee_8_dt(client, garer):
    # Étant donné : un ticket perdu et une entrée retrouvée, avec un montant normal de 3 DT (1 h 01)
    id_session = garer(h(1, 1))
    # Quand : le client paie
    reponse = payer(client, id_session, ticket_perdu=True)
    # Alors : le montant dû est de 8 DT
    assert reponse.status_code == 201
    assert reponse.json()["montantDT"] == 8.0


def test_ac07_sortie_12_minutes_apres_paiement_autorisee(client, service, garer):
    # Étant donné : un paiement effectué
    id_session = garer(h(1, 1))
    reponse = payer(client, id_session)
    assert reponse.status_code == 201
    heure_paiement = datetime.datetime.fromisoformat(reponse.json()["dateHeure"])
    # Quand : la sortie est enregistrée 12 minutes plus tard
    sortie = heure_paiement + datetime.timedelta(minutes=12)
    # Alors : la sortie est autorisée dans le délai prévu (RM-05)
    assert service.sortie_dans_le_delai(id_session, sortie) is True
