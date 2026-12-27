"""US09 - Page des disponibilités."""
import sqlite3
from datetime import datetime, timedelta
from itertools import groupby

import streamlit as st

from services.creneau_service import creneaux_libres


def base_exemple(medecin_id: int) -> sqlite3.Connection:
    """TEMPORAIRE : à remplacer par la connexion de core/db.py."""
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE creneau (id INTEGER PRIMARY KEY, medecin_id, debut, fin);
    CREATE TABLE rendez_vous (creneau_id, statut);
    """)
    demain = datetime.now() + timedelta(days=1)
    for i, (jour, heure) in enumerate([(0, 9), (0, 10), (1, 14)], start=1):
        debut = (demain + timedelta(days=jour)).replace(hour=heure, minute=0)
        fin = debut + timedelta(minutes=30)
        c.execute("INSERT INTO creneau VALUES (?,?,?,?)",
                  (i, medecin_id, f"{debut:%Y-%m-%d %H:%M}",
                   f"{fin:%Y-%m-%d %H:%M}"))
    return c


st.title("Disponibilités")
medecin_id = st.session_state.get("medecin_id")

if medecin_id is None:
    st.info("Choisissez d'abord un médecin dans la page Médecins.")
    st.stop()

libres = creneaux_libres(base_exemple(medecin_id), medecin_id)
if not libres:
    st.info("Aucun créneau libre. Choisissez un autre médecin.")

for jour, groupe in groupby(libres, key=lambda x: x["debut"][:10]):
    st.subheader(datetime.fromisoformat(jour).strftime("%d/%m/%Y"))
    for x in groupe:
        if st.button(x["debut"][11:], key=f"creneau_{x['id']}"):
            st.session_state["creneau_id"] = x["id"]
            try:
                st.switch_page("pages/reservation.py")
            except st.errors.StreamlitAPIException:
                st.info("La page de réservation n'est pas encore prête.")