import streamlit as st

from core.db import connexion
from ui.theme import ASSETS, puce
from services.auth_service import connecter

visuel, formulaire = st.columns([1, 1.1], gap="large")
with visuel:
    st.image(str(ASSETS / "hero_accueil.png"), width="stretch")
    puce("calendar-check", "Réservez en quelques clics")
    puce("shield-check", "Mot de passe protégé", "vert")
    puce("bell", "Confirmations et rappels", "violet")
with formulaire:
    st.title("Heureux de vous revoir", anchor=False)
    with st.form("connexion"):
        email = st.text_input("E-mail")
        mdp = st.text_input("Mot de passe", type="password")
        envoyer = st.form_submit_button("Se connecter", type="primary", width="stretch")
    st.page_link("pages/mot_de_passe.py", label="Mot de passe oublié")

    if envoyer:
        with connexion() as cx:
            utilisateur = connecter(cx, email, mdp)
        if utilisateur is None:
            st.error("E-mail ou mot de passe incorrect.")
        else:
            st.session_state["utilisateur"] = utilisateur
            st.rerun()
