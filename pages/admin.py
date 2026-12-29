import streamlit as st

from core.db import connexion
from services.admin_service import (
    changer_etat, creer_compte, journaliser, liste_utilisateurs)

st.title("Administration")

admin = st.session_state.get("utilisateur")
if not admin or admin["role"] != "admin":
    st.warning("Page réservée à l'administrateur.")
    st.stop()

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

with connexion() as cx:
    utilisateurs = liste_utilisateurs(cx)
    specialites = dict(cx.execute("SELECT id, nom FROM specialite").fetchall())

st.subheader("Utilisateurs")
st.table([{"Nom": u["nom"], "Prénom": u["prenom"], "E-mail": u["email"],
           "Rôle": u["role"], "État": "Actif" if u["actif"] else "Désactivé"}
          for u in utilisateurs])

comptes = {u["id"]: u for u in utilisateurs if u["role"] != "admin"}
if comptes:
    cible = st.selectbox("Compte", list(comptes),
                         format_func=lambda i: comptes[i]["email"])
    nouvel_etat = not comptes[cible]["actif"]
    libelle = "Réactiver" if nouvel_etat else "Désactiver"
    if st.button(libelle):
        with connexion() as cx:
            changer_etat(cx, cible, nouvel_etat)
        journaliser(admin["id"], libelle, cible)
        st.session_state["message"] = "Compte mis à jour."
        st.rerun()

st.subheader("Créer un compte")
role = st.radio("Rôle", ["patient", "medecin"], horizontal=True)
with st.form("creation"):
    champs = {"nom": "Nom", "prenom": "Prénom",
              "email": "E-mail", "telephone": "Téléphone"}
    donnees = {cle: st.text_input(texte) for cle, texte in champs.items()}
    donnees["mdp"] = st.text_input("Mot de passe", type="password")
    specialite_id, cabinet = None, ""
    if role == "medecin":
        specialite_id = st.selectbox("Spécialité", list(specialites),
                                     format_func=specialites.get)
        cabinet = st.text_input("Cabinet")
    envoyer = st.form_submit_button("Créer")

if envoyer:
    try:
        with connexion() as cx:
            nouveau = creer_compte(cx, donnees, role, specialite_id, cabinet)
    except ValueError as erreur:
        st.error(str(erreur))
    else:
        journaliser(admin["id"], "Créer", nouveau)
        st.session_state["message"] = "Compte créé."
        st.rerun()