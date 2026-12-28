"""US03 • Lecture et modification des coordonnées du patient."""
import re

from core.db import connexion


def _lire(cx, patient_id):
    ligne = cx.execute("""
        SELECT id, nom, prenom, telephone, COALESCE(adresse, '') AS adresse
        FROM utilisateur WHERE id = ? AND role = 'patient' AND actif = 1
    """, (patient_id,)).fetchone()
    if not ligne:
        raise ValueError("Compte patient introuvable ou inactif.")
    return dict(ligne)


def get_profil(patient_id):
    with connexion() as cx:
        return _lire(cx, patient_id)


def _nom(valeur, libelle):
    texte = " ".join((valeur or "").split())
    if not texte or not texte[0].isalpha() or not texte[-1].isalpha():
        raise ValueError(f"Vérifiez le {libelle}.")
    if not all(c.isalpha() or c in " -'’" for c in texte):
        raise ValueError(f"Le {libelle} ne peut contenir ni chiffres ni symboles spéciaux.")
    return texte


def modifier_profil(patient_id, donnees):
    nom = _nom(donnees.get("nom"), "nom")
    prenom = _nom(donnees.get("prenom"), "prénom")
    telephone = (donnees.get("telephone") or "").strip()
    telephone = re.sub(r"[ .-]", "", telephone)
    if not re.fullmatch(r"(?:[0-9]{8}|[+][1-9][0-9]{7,14})", telephone):
        raise ValueError("Saisissez 8 chiffres ou un numéro international avec +.")
    adresse = (donnees.get("adresse") or "").strip()
    with connexion() as cx:
        cx.execute("""
            UPDATE utilisateur SET nom = ?, prenom = ?, telephone = ?, adresse = ?
            WHERE id = ? AND role = 'patient' AND actif = 1
        """, (nom, prenom, telephone, adresse or None, patient_id))
        return _lire(cx, patient_id)
