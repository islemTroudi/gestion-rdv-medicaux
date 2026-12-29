"""US10 - Interface de réservation (SCRUM-18)."""
from datetime import datetime
import sqlite3
import streamlit as st

from core.db import connexion
from services.reservation_service import (
    ErreurReservation,
    recapitulatif,
    reserver
)

from ui.theme import carte


def retour():
    if st.session_state.get("medecin_id") is not None:
        st.page_link(
            "pages/disponibilites.py",
            label="Choisir un autre créneau"
        )

    st.page_link(
        "pages/medecins.py",
        label="Choisir un médecin"
    )


def afficher(c):
    debut = datetime.fromisoformat(c["debut"])
    fin = datetime.fromisoformat(c["fin"])

    carte(
        f"Dr {c['prenom']} {c['nom']}",
        f"{c['specialite']} · {c['cabinet']}"
    )

    st.write(f"**Date** · {debut:%d/%m/%Y}")
    st.write(f"**Horaire** · {debut:%H:%M} – {fin:%H:%M}")


st.title("Réservation")

patient = st.session_state.get("utilisateur") or {}

if patient.get("role") != "patient" or not patient.get("id"):
    st.warning("Veuillez vous connecter avec un compte patient.")
    st.stop()

cid = st.session_state.get("creneau_id")

if cid is None:
    st.info("Choisissez un médecin puis un horaire pour prendre rendez-vous.")
    retour()
    st.stop()

try:
    c = recapitulatif(cid)

    if st.session_state.get("medecin_id", c["medecin_id"]) != c["medecin_id"]:
        raise ErreurReservation(
            "Choisissez un créneau pour le médecin sélectionné."
        )

    cle = f"rdv_{patient['id']}_{cid}_{c['medecin_id']}_{c['debut']}_{c['fin']}"

    zone = st.empty()

    with zone.container():
        st.subheader("Vérifiez votre rendez-vous")
        afficher(c)

        confirmer = st.button(
            "Envoyer la demande",
            type="primary",
            key=cle
        )

    if confirmer:
        with connexion() as cx:
            numero = reserver(cx, patient["id"], cid, attendu=c)

        st.session_state.pop("creneau_id", None)

        zone.empty()

        st.success(f"Demande n° {numero} envoyée. En attente de la réponse du médecin.")
        afficher(c)

        st.page_link(
            "pages/accueil.py",
            label="Retour à l'accueil"
        )

    else:
        retour()

except ErreurReservation as erreur:
    st.session_state.pop("creneau_id", None)
    st.warning(str(erreur))
    retour()

except sqlite3.OperationalError:
    st.error(
        "La base de données est momentanément indisponible. "
        "Réessayez dans un instant."
    )
