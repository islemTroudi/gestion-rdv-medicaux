import streamlit as st

from ui.theme import banniere, carte

u = st.session_state.get("utilisateur")
banniere(f"Bonjour, {u['prenom']} !" if u else "Bienvenue sur MediRDV",
         "Prenez, modifiez et annulez vos rendez-vous médicaux en ligne.")
if u:
    if st.button("Créer un RDV", type="primary"):
        st.switch_page("pages/medecins.py")
else:
    carte("Pour commencer", "Créez un compte ou connectez-vous depuis le menu.")
