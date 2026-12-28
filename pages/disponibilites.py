"""US09 - Page des disponibilités."""
from datetime import datetime
from itertools import groupby

import streamlit as st

from core.db import connexion
from services.creneau_service import creneaux_libres
from services.medecin_service import get_medecin

st.title("Disponibilités")
medecin_id = st.session_state.get("medecin_id")

if medecin_id is None:
    st.info("Choisissez d'abord un médecin dans la page Médecins.")
    st.stop()

with connexion() as cx:
    medecin = get_medecin(cx, medecin_id)
    libres = creneaux_libres(cx, medecin_id) if medecin else []

if medecin:
    st.write(f"Dr {medecin['prenom']} {medecin['nom']} · {medecin['specialite']}")
if not libres:
    st.info("Aucun créneau libre. Choisissez un autre médecin.")

for jour, groupe in groupby(libres, key=lambda x: x["debut"][:10]):
    st.subheader(datetime.fromisoformat(jour).strftime("%d/%m/%Y"))
    for x in groupe:
        if st.button(x["debut"][11:], key=f"creneau_{x['id']}"):
            st.session_state["creneau_id"] = x["id"]
            st.switch_page("pages/reservation.py")