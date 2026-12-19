"""Couche Dépôt : lit et enregistre les données dans la base (ADR-001).
Aucune règle métier ici : le Dépôt ne décide rien."""
import datetime
import sqlite3

from app.modeles import Paiement, SessionStationnement, ValidationBoutique


def _heure(texte):
    return datetime.datetime.fromisoformat(texte) if texte else None


class Depot:
    def __init__(self, fichier=":memory:"):
        self.base = sqlite3.connect(fichier, check_same_thread=False)
        self.base.row_factory = sqlite3.Row
        self.base.executescript("""
            CREATE TABLE IF NOT EXISTS session (
                idSession TEXT PRIMARY KEY, immatriculation TEXT, heureEntree TEXT,
                numeroTicket TEXT, statut TEXT, heurePaiement TEXT, heureSortie TEXT);
            CREATE TABLE IF NOT EXISTS validation (
                idSession TEXT PRIMARY KEY REFERENCES session(idSession), boutique TEXT,
                montantAchatDT REAL, dateHeure TEXT);
            CREATE TABLE IF NOT EXISTS paiement (
                idPaiement TEXT PRIMARY KEY, idSession TEXT REFERENCES session(idSession),
                montantDT REAL, mode TEXT, dateHeure TEXT);
        """)

    # --- Sessions -------------------------------------------------------------

    def ajouter_session(self, session):
        self.base.execute(
            "INSERT INTO session VALUES (?, ?, ?, ?, ?, ?, ?)",
            (session.idSession, session.immatriculation, session.heureEntree.isoformat(),
             session.numeroTicket, session.statut,
             session.heurePaiement.isoformat() if session.heurePaiement else None,
             session.heureSortie.isoformat() if session.heureSortie else None))
        self.base.commit()
        return session

    def lire_session(self, id_session):
        """La session qui porte cet identifiant, ou None si elle n'existe pas."""
        ligne = self.base.execute(
            "SELECT * FROM session WHERE idSession = ?", (id_session,)).fetchone()
        return self._session(ligne) if ligne else None

    def lire_derniere_sortie(self, immatriculation, avant):
        """L'heure de sortie de la session précédente du même véhicule, ou None."""
        ligne = self.base.execute(
            "SELECT MAX(heureSortie) AS sortie FROM session "
            "WHERE immatriculation = ? AND heureSortie IS NOT NULL AND heureSortie <= ?",
            (immatriculation, avant.isoformat())).fetchone()
        return _heure(ligne["sortie"])

    # --- Validations boutique ---------------------------------------------------

    def ajouter_validation(self, validation):
        self.base.execute(
            "INSERT INTO validation VALUES (?, ?, ?, ?)",
            (validation.idSession, validation.boutique, validation.montantAchatDT,
             validation.dateHeure.isoformat()))
        self.base.commit()
        return validation

    def lire_validation(self, id_session):
        """La validation boutique liée à la session, ou None."""
        ligne = self.base.execute(
            "SELECT * FROM validation WHERE idSession = ?", (id_session,)).fetchone()
        if ligne is None:
            return None
        return ValidationBoutique(idSession=ligne["idSession"], boutique=ligne["boutique"],
                                  montantAchatDT=ligne["montantAchatDT"],
                                  dateHeure=_heure(ligne["dateHeure"]))

    # --- Paiements --------------------------------------------------------------

    def prochain_id_paiement(self):
        (nombre,) = self.base.execute("SELECT COUNT(*) FROM paiement").fetchone()
        return f"P-{nombre + 1:06d}"

    def enregistrer_paiement(self, paiement):
        """Enregistre le paiement et l'heure de paiement de la session."""
        self.base.execute(
            "INSERT INTO paiement VALUES (?, ?, ?, ?, ?)",
            (paiement.idPaiement, paiement.idSession, paiement.montantDT, paiement.mode,
             paiement.dateHeure.isoformat()))
        self.base.execute(
            "UPDATE session SET statut = 'PAYEE', heurePaiement = ? WHERE idSession = ?",
            (paiement.dateHeure.isoformat(), paiement.idSession))
        self.base.commit()
        return paiement

    def lire_paiements(self, id_session):
        lignes = self.base.execute(
            "SELECT * FROM paiement WHERE idSession = ? ORDER BY idPaiement", (id_session,)).fetchall()
        return [Paiement(idPaiement=l["idPaiement"], idSession=l["idSession"],
                         montantDT=l["montantDT"], mode=l["mode"], dateHeure=_heure(l["dateHeure"]))
                for l in lignes]

    def _session(self, ligne):
        return SessionStationnement(
            idSession=ligne["idSession"], immatriculation=ligne["immatriculation"],
            heureEntree=_heure(ligne["heureEntree"]), numeroTicket=ligne["numeroTicket"],
            statut=ligne["statut"], heurePaiement=_heure(ligne["heurePaiement"]),
            heureSortie=_heure(ligne["heureSortie"]))
