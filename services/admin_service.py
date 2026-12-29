from datetime import datetime
from pathlib import Path

from services.auth_service import inscrire

JOURNAL = Path("data/journal_admin.log")


def liste_utilisateurs(cx):
    lignes = cx.execute(
        "SELECT id, nom, prenom, email, role, actif FROM utilisateur ORDER BY nom")
    cles = ("id", "nom", "prenom", "email", "role", "actif")
    return [dict(zip(cles, ligne)) for ligne in lignes]


def creer_compte(cx, donnees, role="patient", specialite_id=None, cabinet=""):
    if role not in ("patient", "medecin"):
        raise ValueError("Rôle invalide.")
    if role == "medecin" and (not specialite_id or not cabinet.strip()):
        raise ValueError("Spécialité et cabinet obligatoires pour un médecin.")
    id_ = inscrire(cx, donnees)
    if role == "medecin":
        cx.execute("UPDATE utilisateur SET role = 'medecin' WHERE id = ?", (id_,))
        cx.execute("INSERT INTO medecin (utilisateur_id, specialite_id, cabinet) "
                   "VALUES (?, ?, ?)", (id_, specialite_id, cabinet.strip()))
    return id_


def changer_etat(cx, utilisateur_id, actif):
    curseur = cx.execute(
        "UPDATE utilisateur SET actif = ? WHERE id = ? AND role != 'admin'",
        (int(actif), utilisateur_id))
    if curseur.rowcount == 0:
        raise ValueError("Ce compte ne peut pas être modifié.")


def journaliser(admin_id, action, cible_id, fichier=JOURNAL):
    fichier.parent.mkdir(exist_ok=True)
    with fichier.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} admin={admin_id} "
                f"{action} compte={cible_id}\n")