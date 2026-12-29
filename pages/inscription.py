import streamlit as st

from core.db import connexion
from ui.theme import ASSETS, puce
from services.auth_service import inscrire

visuel, formulaire = st.columns([1, 1.1], gap="large")
with visuel:
    st.image(str(ASSETS / "hero_accueil.png"), width="stretch")
    puce("calendar-check", "Réservez en quelques clics")
    puce("shield-check", "Mot de passe protégé", "vert")
    puce("bell", "Confirmations et rappels", "violet")
with formulaire:
    st.title("Créez votre espace patient", anchor=False)
    with st.form("inscription"):
        donnees = {
            "nom": st.text_input("Nom *"),
            "prenom": st.text_input("Prénom *"),
            "email": st.text_input("E-mail *"),
            "telephone": st.text_input("Téléphone *"),
            "mdp": st.text_input("Mot de passe * (8 caractères minimum)", type="password"),
        }
        envoyer = st.form_submit_button("Créer mon compte", type="primary", width="stretch")

    if envoyer:
        try:
            with connexion() as cx:
                inscrire(cx, donnees)
        except ValueError as erreur:
            st.error(str(erreur))
        else:
            st.success("Compte créé. Vous pouvez maintenant vous connecter.")
