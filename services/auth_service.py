import re
import sqlite3
import time
from core.securite import hacher, verifier


def inscrire(cx, donnees):
    d = {cle: valeur.strip() for cle, valeur in donnees.items() if cle != "mdp"}
    mdp = donnees.get("mdp", "")

    libelles = {"nom": "nom", "prenom": "prénom",
                "email": "e-mail", "telephone": "téléphone"}
    manquants = [texte for cle, texte in libelles.items() if not d.get(cle)]
    if not mdp:
        manquants.append("mot de passe")
    if manquants:
        raise ValueError("Champs obligatoires manquants : " + ", ".join(manquants))

    email = d["email"].lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Format d'e-mail invalide.")
    if len(mdp) < 8:
        raise ValueError("Le mot de passe doit contenir au moins 8 caractères.")
    if len(mdp.encode()) > 72:
        raise ValueError("Le mot de passe est trop long.")

    try:
        curseur = cx.execute(
            "INSERT INTO utilisateur "
            "(nom, prenom, email, telephone, mdp_hash, role, actif) "
            "VALUES (?, ?, ?, ?, ?, 'patient', 1)",
            (d["nom"], d["prenom"], email, d["telephone"], hacher(mdp)),
        )
    except sqlite3.IntegrityError:
        raise ValueError("Impossible de créer le compte : e-mail déjà utilisé ?")
    return curseur.lastrowid

DELAI_INACTIVITE = 15 * 60  # secondes


def connecter(cx, email, mdp):
    ligne = cx.execute(
        "SELECT id, prenom, role, mdp_hash FROM utilisateur "
        "WHERE email = ? AND actif = 1",
        (email.strip().lower(),),
    ).fetchone()
    if ligne is None or not verifier(mdp, ligne[3]):
        return None
    return {"id": ligne[0], "prenom": ligne[1], "role": ligne[2]}


def deconnecter(etat):
    for cle in ("utilisateur", "medecin_id", "creneau_id", "rdv_id",
                "derniere_activite"):
        etat.pop(cle, None)


def session_expiree(etat):
    maintenant = time.time()
    if maintenant - etat.get("derniere_activite", maintenant) > DELAI_INACTIVITE:
        return True
    etat["derniere_activite"] = maintenant
    return False                                    