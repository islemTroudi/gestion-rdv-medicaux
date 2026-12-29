from datetime import datetime

import streamlit as st

from core.db import connexion
from services.gestion_rdv_service import (
    FORMAT, annuler, creneaux_proposes, modifier, rdv_a_venir)


def afficher(date):
    return datetime.strptime(date, FORMAT).strftime("%d/%m/%Y à %H:%M")


st.title("Gérer un rendez-vous")

utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "patient":
    st.warning("Connectez-vous en tant que patient.")
    st.stop()

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

with connexion() as cx:
    rdvs = rdv_a_venir(cx, utilisateur["id"])
if not rdvs:
    st.info("Aucun rendez-vous à venir. Réservez-en un depuis la page Médecins.")
    st.stop()

ids = list(rdvs)
choisi = st.session_state.get("rdv_id")
rdv_id = st.selectbox(
    "Rendez-vous", ids,
    index=ids.index(choisi) if choisi in ids else 0,
    format_func=lambda i: f"Dr {rdvs[i]['medecin']} - {afficher(rdvs[i]['debut'])}")

with connexion() as cx:
    libres = creneaux_proposes(cx, rdvs[rdv_id]["medecin_id"])


def executer(action, message, *args):
    try:
        with connexion() as cx:
            action(cx, *args)
    except ValueError as erreur:
        st.error(str(erreur))
    else:
        st.session_state["message"] = message
        st.rerun()


if rdvs[rdv_id]["statut"] == "EN_ATTENTE":
    st.info("Cette demande attend la réponse du médecin.")
st.subheader("Modifier")
st.caption("Tout changement d’horaire nécessite une nouvelle validation du médecin.")
if libres:
    creneau_id = st.selectbox("Nouveau créneau", list(libres),
                              format_func=lambda i: afficher(libres[i]))
    if st.button("Modifier le rendez-vous"):
        executer(modifier, "Nouvel horaire demandé. En attente de validation.",
                 rdv_id, creneau_id, utilisateur["id"])
else:
    st.info("Aucun autre créneau disponible pour ce médecin.")

st.subheader("Annuler")
confirme = st.checkbox("Je confirme l'annulation", key=f"confirme_{rdv_id}")
if st.button("Annuler le rendez-vous", disabled=not confirme):
    executer(annuler, "Rendez-vous annulé.", rdv_id, utilisateur["id"])
