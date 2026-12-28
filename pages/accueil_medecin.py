"""US17 - Accueil du médecin (SCRUM-45)."""
import streamlit as st

from core.db import connexion
from services.creneau_service import lister_creneaux
from ui.theme import banniere

utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "medecin":
    st.error("Page réservée aux médecins.")
    st.stop()

with connexion() as cx:
    creneaux = lister_creneaux(cx, utilisateur["id"])
reserves = sum(c["reserve"] for c in creneaux)

banniere(f"Bonjour, Dr {utilisateur['prenom']} !", "Gérez vos disponibilités.")
gauche, droite = st.columns(2)
gauche.metric("Créneaux libres à venir", len(creneaux) - reserves, border=True)
droite.metric("Créneaux réservés à venir", reserves, border=True)

if st.button("Gérer mes créneaux", type="primary"):
    st.switch_page("pages/medecin_creneaux.py")
