from datetime import date, datetime

import streamlit as st

from core.db import connexion
from services.planning_service import planning

st.title("Mon planning")

utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "medecin":
    st.warning("Page réservée au médecin.")
    st.stop()

vue = st.radio("Affichage", ["Jour", "Semaine"], horizontal=True)
jour = st.date_input("Date", date.today(), format="DD/MM/YYYY")

with connexion() as cx:
    rdvs = planning(cx, utilisateur["id"], jour, vue)

if not rdvs:
    st.info("Aucun rendez-vous sur cette période. Choisissez une autre date.")
else:
    st.table([{
        "Date et heure": datetime.fromisoformat(r["debut"]).strftime("%d/%m/%Y %H:%M"),
        "Patient": r["patient"],
        "Statut": "❌ Annulé" if r["statut"] == "ANNULE" else "✅ Confirmé",
    } for r in rdvs])