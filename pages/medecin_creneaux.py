"""US07 - Le médecin gère ses créneaux."""
import sqlite3
from datetime import date, datetime, time, timedelta

import streamlit as st

from services import creneau_service as service


def base_exemple() -> sqlite3.Connection:
    """TEMPORAIRE : à remplacer par la connexion de core/db.py."""
    if "base_creneaux" not in st.session_state:
        c = sqlite3.connect(":memory:", check_same_thread=False)
        c.executescript("""
        CREATE TABLE creneau (id INTEGER PRIMARY KEY, medecin_id, debut, fin);
        CREATE TABLE rendez_vous (creneau_id, statut);
        """)
        st.session_state["base_creneaux"] = c
    return st.session_state["base_creneaux"]


def executer(action, message):
    try:
        action()
    except ValueError as erreur:
        st.error(str(erreur))
    else:
        st.session_state["message"] = message
        st.rerun()


def saisie(cle, debut: datetime, duree=30):
    jour = st.date_input("Date", debut.date(), format="DD/MM/YYYY", key=f"j{cle}")
    heure = st.time_input("Heure", debut.time(), key=f"h{cle}")
    minutes = st.number_input("Durée (min)", 10, 120, duree, step=5, key=f"d{cle}")
    d = datetime.combine(jour, heure)
    return d, d + timedelta(minutes=minutes)


st.title("Mes créneaux")
conn = base_exemple()
# TEMPORAIRE : médecin 1 tant que la connexion médecin (US17) n'existe pas.
medecin = (st.session_state.get("utilisateur") or {}).get("id", 1)

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

with st.form("ajout"):
    st.subheader("Ajouter")
    debut, fin = saisie("ajout", datetime.combine(date.today() + timedelta(1), time(9)))
    semaines = st.number_input("Nombre de semaines", 1, 12, 1)
    if st.form_submit_button("Ajouter", type="primary"):
        executer(lambda: service.ajouter_creneaux(conn, medecin, debut, fin, semaines),
                 "Créneau ajouté.")

creneaux = service.lister_creneaux(conn, medecin)
if not creneaux:
    st.info("Aucun créneau. Ajoutez-en un avec le formulaire.")

for c in creneaux:
    d = datetime.fromisoformat(c["debut"])
    duree = int((datetime.fromisoformat(c["fin"]) - d).total_seconds() // 60)
    etat = "réservé" if c["reserve"] else "libre"
    with st.expander(f"{d:%d/%m/%Y %H:%M} ({duree} min) · {etat}"):
        nouveau, nouvelle_fin = saisie(c["id"], d, duree)
        if st.button("Modifier", key=f"m{c['id']}"):
            executer(lambda: service.modifier_creneau(
                conn, medecin, c["id"], nouveau, nouvelle_fin), "Créneau modifié.")
        if st.button("Supprimer", key=f"s{c['id']}"):
            executer(lambda: service.supprimer_creneau(conn, medecin, c["id"]),
                     "Créneau supprimé.")
            