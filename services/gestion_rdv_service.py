import sqlite3
from datetime import datetime, timedelta

FORMAT = "%Y-%m-%d %H:%M"


def _rdv_actif(cx, rdv_id, patient_id):
    if not cx.in_transaction:
        cx.execute("BEGIN IMMEDIATE")
    ligne = cx.execute(
        "SELECT r.statut, c.debut, c.medecin_id FROM rendez_vous r "
        "JOIN creneau c ON c.id = r.creneau_id "
        "WHERE r.id = ? AND r.patient_id = ?",
        (rdv_id, patient_id),
    ).fetchone()
    if ligne is None:
        raise ValueError("Rendez-vous introuvable.")
    statut, debut, medecin_id = ligne
    debut = datetime.strptime(debut, FORMAT)
    if statut not in ("CONFIRME", "EN_ATTENTE") or debut <= datetime.now():
        raise ValueError("Ce rendez-vous ne peut plus être changé.")
    return debut, medecin_id


def creneaux_proposes(cx, medecin_id):
    lignes = cx.execute(
        "SELECT id, debut FROM creneau WHERE medecin_id = ? AND debut > ? "
        "AND id NOT IN (SELECT creneau_id FROM rendez_vous "
        "WHERE statut IN ('EN_ATTENTE','CONFIRME')) ORDER BY debut",
        (medecin_id, datetime.now().strftime(FORMAT)),
    ).fetchall()
    return {l[0]: l[1] for l in lignes}


def rdv_a_venir(cx, patient_id):
    lignes = cx.execute(
        "SELECT r.id, c.debut, c.medecin_id, u.nom, r.statut FROM rendez_vous r "
        "JOIN creneau c ON c.id = r.creneau_id "
        "JOIN utilisateur u ON u.id = c.medecin_id "
        "WHERE r.patient_id = ? AND r.statut IN ('EN_ATTENTE','CONFIRME') AND c.debut > ? "
        "ORDER BY c.debut",
        (patient_id, datetime.now().strftime(FORMAT)),
    ).fetchall()
    return {l[0]: {"debut": l[1], "medecin_id": l[2], "medecin": l[3], "statut": l[4]}
            for l in lignes}


def modifier(cx, rdv_id, creneau_id, patient_id):
    debut, medecin_id = _rdv_actif(cx, rdv_id, patient_id)
    if debut - datetime.now() < timedelta(hours=24):
        raise ValueError("Modification impossible à moins de 24 h.")
    if creneau_id not in creneaux_proposes(cx, medecin_id):
        raise ValueError("Ce créneau n'est pas disponible.")
    try:
        cx.execute("UPDATE rendez_vous SET creneau_id = ?, statut = 'EN_ATTENTE' WHERE id = ?",
                   (creneau_id, rdv_id))
    except sqlite3.IntegrityError:
        raise ValueError("Ce créneau vient d'être réservé.")


def annuler(cx, rdv_id, patient_id):
    _rdv_actif(cx, rdv_id, patient_id)
    cx.execute("UPDATE rendez_vous SET statut = 'ANNULE' WHERE id = ?",
               (rdv_id,))
