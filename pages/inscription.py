import streamlit as st

from core.db import connexion
from services.auth_service import inscrire

st.title("Créer un compte")

with st.form("inscription"):
    donnees = {
        "nom": st.text_input("Nom *"),
        "prenom": st.text_input("Prénom *"),
        "email": st.text_input("E-mail *"),
        "telephone": st.text_input("Téléphone *"),
        "mdp": st.text_input("Mot de passe * (8 caractères minimum)", type="password"),
    }
    envoyer = st.form_submit_button("Créer mon compte")

if envoyer:
    try:
        with connexion() as cx:
            inscrire(cx, donnees)
    except ValueError as erreur:
        st.error(str(erreur))
    else:
        st.success("Compte créé. Vous pouvez maintenant vous connecter.")