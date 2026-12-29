"""Données fictives : python -m core.seed"""
from datetime import date, datetime, time, timedelta

from core.db import connexion, initialiser
from core.securite import hacher

MEDECINS = [("Ben Ali", "Sami", "Cardiologie"), ("Trabelsi", "Amira", "Pédiatrie"),
            ("Gharbi", "Karim", "Dermatologie"), ("Jaziri", "Leila", "Médecine générale")]
PATIENTS = [("Test", "Alice"), ("Test", "Bilel")]


def ajouter(cx, nom, prenom, role, mdp):
    email = f"{prenom}.{nom}@exemple.tn".lower().replace(" ", "")
    cx.execute("INSERT OR IGNORE INTO utilisateur(nom,prenom,email,telephone,mdp_hash,role)"
               " VALUES(?,?,?,?,?,?)", (nom, prenom, email, "00000000", mdp, role))
    return cx.execute("SELECT id FROM utilisateur WHERE email=?", (email,)).fetchone()["id"]


def remplir():
    initialiser()
    mdp = hacher("Demo1234!")  # comptes de démonstration uniquement
    with connexion() as cx:
        ajouter(cx, "Systeme", "Admin", "admin", mdp)
        for nom, prenom in PATIENTS:
            ajouter(cx, nom, prenom, "patient", mdp)
        for nom, prenom, spec in MEDECINS:
            mid = ajouter(cx, nom, prenom, "medecin", mdp)
            cx.execute("INSERT OR IGNORE INTO specialite(nom) VALUES(?)", (spec,))
            sid = cx.execute("SELECT id FROM specialite WHERE nom=?", (spec,)).fetchone()["id"]
            cx.execute("INSERT OR IGNORE INTO medecin VALUES(?,?,?)", (mid, sid, f"Cabinet {nom}"))
            for j in range(1, 15):
                for h in (9, 10, 11, 14):
                    d = datetime.combine(date.today() + timedelta(days=j), time(h))
                    cx.execute("INSERT OR IGNORE INTO creneau(medecin_id,debut,fin) VALUES(?,?,?)",
                               (mid, d.isoformat(" ", "minutes"), (d + timedelta(minutes=30)).isoformat(" ", "minutes")))


if __name__ == "__main__":
    remplir()
    print("Base prête : data/rdv.db")
