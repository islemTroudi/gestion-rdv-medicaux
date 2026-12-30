"""US04 - Mot de passe oublié (e-mail simulé)."""
import smtplib

import streamlit as st

from core.db import connexion
from services.email_service import envoyer as envoyer_email
from services.reinitialisation_service import demander, reinitialiser
from services.reinitialisation_service import demander, lien_valide, reinitialiser

st.title("Mot de passe oublié")

def configuration_email():
    try:
        return dict(st.secrets["email"])
    except (KeyError, FileNotFoundError):
        return None


jeton = st.query_params.get("jeton")

if jeton:
    with connexion() as cx:
        valide = lien_valide(cx, jeton)
    if not valide:
        st.error("Lien invalide ou expiré. Faites une nouvelle demande.")
        st.page_link("pages/connexion.py", label="Retour à la connexion")
        st.stop()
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
    if envoyer and not email.strip():
        st.error("Veuillez saisir votre adresse e-mail.")
    elif envoyer:
        with connexion() as cx:
            nouveau = demander(cx, email)
        config = configuration_email()
        if nouveau and config:
            lien = f"{config.get('url', 'http://localhost:8501')}/mot_de_passe?jeton={nouveau}"
            try:
                with st.spinner("Envoi en cours..."):
                    envoyer_email(config, email.strip(), "Réinitialisation de votre mot de passe",
                                  "Bonjour,\n\nPour choisir un nouveau mot de passe, ouvrez ce lien "
                                  f"(valable 24 heures) :\n{lien}\n\nSi vous n'êtes pas à l'origine "
                                  "de cette demande, ignorez ce message.\n\nMediRendez")
            except (OSError, smtplib.SMTPException):
                st.error("L'e-mail n'a pas pu être envoyé. Réessayez plus tard.")
                st.stop()
        st.success("Si un compte existe pour cet e-mail, un lien de réinitialisation a été envoyé.")
        if nouveau and not config:
            st.caption("Envoi d'e-mails non configuré sur ce poste : "
                       f"[ouvrir le lien](mot_de_passe?jeton={nouveau})")
