"""US13 • Rendez-vous du patient connecté."""
from datetime import datetime

from core.db import connexion


def historique(patient_id, *, maintenant=None):
    """Renvoie deux listes (à venir, passés), de la date la plus récente à la plus ancienne."""
    limite = maintenant or datetime.now()
    a_venir, passes = [], []
    with connexion() as cx:
        lignes = cx.execute("""
            SELECT r.id AS rdv_id, r.statut, c.debut, c.fin, c.medecin_id,
                   u.nom, u.prenom, s.nom AS specialite, m.cabinet
            FROM rendez_vous r
            JOIN utilisateur p ON p.id = r.patient_id
            JOIN creneau c ON c.id = r.creneau_id
            JOIN medecin m ON m.utilisateur_id = c.medecin_id
            JOIN utilisateur u ON u.id = m.utilisateur_id
            JOIN specialite s ON s.id = m.specialite_id
            WHERE r.patient_id = ? AND p.role = 'patient' AND p.actif = 1
            ORDER BY c.debut DESC, r.id DESC
        """, (patient_id,))
        for ligne in lignes:
            rdv = dict(ligne)
            futur = datetime.fromisoformat(rdv["debut"]) > limite
            rdv["etat"] = {
                "ANNULE": "Annulé", "REFUSE": "Refusé",
                "EN_ATTENTE": "En attente" if futur else "Sans réponse",
                "CONFIRME": "Confirmé" if futur else "Passé",
            }[rdv["statut"]]
            (a_venir if futur else passes).append(rdv)
    return a_venir, passes
