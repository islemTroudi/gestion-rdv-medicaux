"""US03 • Modifier le profil (SCRUM-11)."""
import sqlite3

import streamlit as st

from services.profil_service import get_profil, modifier_profil

patient = st.session_state.get("utilisateur") or {}
if patient.get("role") != "patient" or not patient.get("id"):
    st.warning("Connectez-vous avec un compte patient pour accéder à votre profil.")
    st.stop()

st.title("Mon profil")
identifiant = patient["id"]
try:
    profil = get_profil(identifiant)
    if st.session_state.pop("profil_enregistre", None) == identifiant:
        st.success("Vos coordonnées ont été enregistrées.")
    with st.form(f"profil_{identifiant}"):
        nom = st.text_input("Nom", value=profil["nom"])
        prenom = st.text_input("Prénom", value=profil["prenom"])
        telephone = st.text_input("Téléphone", value=profil["telephone"], help="8 chiffres ou format international avec +")
        adresse = st.text_input("Adresse (facultative)", value=profil["adresse"])
        enregistrer = st.form_submit_button("Enregistrer les modifications", type="primary")
    if enregistrer:
        donnees = dict(nom=nom, prenom=prenom, telephone=telephone, adresse=adresse)
        resultat = modifier_profil(identifiant, donnees)
        st.session_state["utilisateur"] = {**patient, **resultat}
        st.session_state["profil_enregistre"] = identifiant
        st.rerun()
except ValueError as erreur:
    st.warning(str(erreur))
except sqlite3.Error:
    st.error("Impossible d’accéder au profil. Réessayez dans un instant.")
