import streamlit as st

from core.db import connexion
from services.auth_service import connecter

st.title("Connexion")

with st.form("connexion"):
    email = st.text_input("E-mail")
    mdp = st.text_input("Mot de passe", type="password")
    envoyer = st.form_submit_button("Se connecter")

st.page_link("pages/mot_de_passe.py", label="Mot de passe oublié")

if envoyer:
    with connexion() as cx:
        utilisateur = connecter(cx, email, mdp)
    if utilisateur is None:
        st.error("E-mail ou mot de passe incorrect.")
    else:
        st.session_state["utilisateur"] = utilisateur
        st.rerun()