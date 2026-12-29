"""US17 - Accueil du médecin (SCRUM-45)."""
import streamlit as st

from core.db import connexion
from services.creneau_service import lister_creneaux
from ui.theme import avatar_medecin, banniere, tuiles

utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "medecin":
    st.error("Page réservée aux médecins.")
    st.stop()

with connexion() as cx:
    creneaux = lister_creneaux(cx, utilisateur["id"])
reserves = sum(c["reserve"] for c in creneaux)

banniere(f"Bonjour, Dr {utilisateur['prenom']} !", "Gérez vos disponibilités en toute simplicité.",
         avatar_medecin(utilisateur["prenom"]), bleu=True)
tuiles(("🕒", len(creneaux) - reserves, "Créneaux libres à venir"),
       ("📅", reserves, "Créneaux réservés à venir"))

if st.button("Gérer mes créneaux", type="primary"):
    st.switch_page("pages/medecin_creneaux.py")
