"""US13 • Mes rendez-vous (SCRUM-21)."""
from datetime import datetime
import sqlite3

import streamlit as st

from services.historique_service import historique

patient = st.session_state.get("utilisateur") or {}
if patient.get("role") != "patient" or not patient.get("id"):
    st.warning("Connectez-vous avec un compte patient pour consulter vos rendez-vous.")
    st.stop()

st.title("Mes rendez-vous")
try:
    a_venir, passes = historique(patient["id"])
except sqlite3.Error:
    st.error("Impossible de charger vos rendez-vous. Réessayez dans un instant.")
    st.stop()

couleurs = {"Confirmé": "green", "Annulé": "red", "Passé": "gray"}


def afficher(liste, message):
    if not liste:
        st.info(message)
        return
    for rdv in liste:
        debut = datetime.fromisoformat(rdv["debut"])
        fin = datetime.fromisoformat(rdv["fin"])
        with st.container(border=True):
            details, action = st.columns([3, 1])
            with details:
                st.markdown(f"**{debut:%d/%m/%Y} · {debut:%H:%M} – {fin:%H:%M}**")
                st.text(f"Dr {rdv['prenom']} {rdv['nom']} · {rdv['specialite']}")
                st.caption(rdv["cabinet"])
            with action:
                etat = rdv["etat"]
                st.markdown(f":{couleurs[etat]}[**{etat}**]")
                if etat == "Confirmé" and st.button("Gérer", key=f"gerer_{rdv['rdv_id']}"):
                    st.session_state["rdv_id"] = rdv["rdv_id"]
                    st.switch_page("pages/gerer_rdv.py")


st.page_link("pages/medecins.py", label="Prendre un rendez-vous")
prochains, precedents = st.tabs([f"À venir ({len(a_venir)})", f"Passés ({len(passes)})"])
with prochains:
    afficher(a_venir, "Aucun rendez-vous à venir. Choisissez un médecin pour réserver.")
with precedents:
    afficher(passes, "Aucun rendez-vous passé à afficher.")
