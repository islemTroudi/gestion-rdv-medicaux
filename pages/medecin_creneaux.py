"""US07 - Le médecin gère ses créneaux."""
from datetime import date, datetime, time, timedelta

import streamlit as st

from core.db import connexion
from services import creneau_service as service


def executer(action, message):
    try:
        with connexion() as cx:
            action(cx)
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
utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "medecin":
    st.error("Page réservée aux médecins.")
    st.stop()
medecin = utilisateur["id"]

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

with st.form("ajout"):
    st.subheader("Ajouter")
    debut, fin = saisie("ajout", datetime.combine(date.today() + timedelta(1), time(9)))
    semaines = st.number_input("Nombre de semaines", 1, 12, 1)
    if st.form_submit_button("Ajouter", type="primary"):
        executer(lambda cx: service.ajouter_creneaux(cx, medecin, debut, fin, semaines),
                 "Créneau ajouté.")

with connexion() as cx:
    creneaux = service.lister_creneaux(cx, medecin)
if not creneaux:
    st.info("Aucun créneau. Ajoutez-en un avec le formulaire.")

for c in creneaux:
    d = datetime.fromisoformat(c["debut"])
    duree = int((datetime.fromisoformat(c["fin"]) - d).total_seconds() // 60)
    etat = "réservé" if c["reserve"] else "libre"
    with st.expander(f"{d:%d/%m/%Y %H:%M} ({duree} min) · {etat}"):
        nouveau, nouvelle_fin = saisie(c["id"], d, duree)
        if st.button("Modifier", key=f"m{c['id']}"):
            executer(lambda cx: service.modifier_creneau(
                cx, medecin, c["id"], nouveau, nouvelle_fin), "Créneau modifié.")
        if st.button("Supprimer", key=f"s{c['id']}"):
            executer(lambda cx: service.supprimer_creneau(cx, medecin, c["id"]),
                     "Créneau supprimé.")