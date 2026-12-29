"""US04 - Mot de passe oublié (e-mail simulé)."""
import streamlit as st

from core.db import connexion
from services.reinitialisation_service import demander, reinitialiser

st.title("Mot de passe oublié")
st.warning("Simulation : aucun e-mail réel n'est envoyé. Le message s'affiche ici.")

jeton = st.query_params.get("jeton")

if jeton:
    with st.form("nouveau"):
        mdp = st.text_input("Nouveau mot de passe", type="password")
        confirmation = st.text_input("Confirmer le mot de passe", type="password")
        envoyer = st.form_submit_button("Enregistrer", type="primary")
    if envoyer:
        if mdp != confirmation:
            st.error("Les deux mots de passe sont différents.")
        else:
            try:
                with connexion() as cx:
                    reinitialiser(cx, jeton, mdp)
            except ValueError as erreur:
                st.error(str(erreur))
            else:
                st.success("Mot de passe modifié. Vous pouvez vous connecter.")
    st.page_link("pages/connexion.py", label="Retour à la connexion")
else:
    with st.form("demande"):
        email = st.text_input("E-mail")
        envoyer = st.form_submit_button("Recevoir le lien", type="primary")
    if envoyer:
        with connexion() as cx:
            nouveau = demander(cx, email)
        st.success("Si un compte existe pour cet e-mail, un lien a été envoyé.")
        if nouveau:
            st.info("E-mail simulé, lien valable 24 heures : "
                    f"[Réinitialiser mon mot de passe](mot_de_passe?jeton={nouveau})")