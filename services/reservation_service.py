import sqlite3

"""US10 - Réservation d'un rendez-vous (SCRUM-18)."""

from datetime import datetime
from core.db import connexion


class ErreurReservation(ValueError):
    """Erreur liée à une réservation."""


def _creneau(cx, creneau_id):

    ligne = cx.execute("""
        SELECT c.id, c.medecin_id, c.debut, c.fin,
               u.prenom, u.nom,
               s.nom AS specialite, m.cabinet,
               EXISTS (
                   SELECT 1 FROM rendez_vous r
                   WHERE r.creneau_id = c.id
                   AND r.statut IN ('EN_ATTENTE','CONFIRME')
               ) AS pris

        FROM creneau c
        JOIN medecin m ON m.utilisateur_id = c.medecin_id
        JOIN utilisateur u ON u.id = m.utilisateur_id
        JOIN specialite s ON s.id = m.specialite_id

        WHERE c.id = ?
        AND u.actif = 1
        AND u.role = 'medecin'
    """, (creneau_id,)).fetchone()

    if not ligne:
        raise ErreurReservation(
            "Ce créneau n'est plus disponible."
        )

    if datetime.fromisoformat(ligne["debut"]) <= datetime.now():
        raise ErreurReservation(
            "Ce créneau est déjà passé."
        )

    if ligne["pris"]:
        raise ErreurReservation(
            "Ce créneau est déjà réservé."
        )

    return dict(ligne)


def recapitulatif(creneau_id):
    with connexion() as cx:
        return _creneau(cx, creneau_id)

def reserver(cx, patient_id, creneau_id, *, attendu=None):
    """Réserver un créneau et retourner l'identifiant du rendez-vous."""

    if not cx.in_transaction:
        cx.execute("BEGIN IMMEDIATE")

    patient = cx.execute("""
        SELECT 1 FROM utilisateur
        WHERE id = ?
        AND role = 'patient'
        AND actif = 1
    """, (patient_id,)).fetchone()

    if not patient:
        raise ErreurReservation(
            "Connectez-vous avec un compte patient actif."
        )

    actuel = _creneau(cx, creneau_id)

    if attendu is not None and actuel != attendu:
        raise ErreurReservation(
            "Le créneau a changé. Vérifiez les nouvelles disponibilités."
        )

    try:
        rdv = cx.execute("""
            INSERT INTO rendez_vous(patient_id, creneau_id, statut)
            VALUES (?, ?, 'EN_ATTENTE')
        """, (patient_id, creneau_id))

        return rdv.lastrowid

    except sqlite3.IntegrityError as erreur:
        if (
            erreur.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE
            and "rendez_vous.creneau_id" in str(erreur)
        ):
            raise ErreurReservation(
                "Ce créneau est déjà réservé."
            ) from erreur

        raise ErreurReservation(
            "Impossible d’envoyer cette demande."
        ) from erreur
