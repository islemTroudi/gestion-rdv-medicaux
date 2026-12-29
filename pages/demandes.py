"""US14 • Répondre aux demandes de rendez-vous."""
from datetime import datetime
import sqlite3

import streamlit as st
from core.db import connexion
from services.decision_service import demandes, decider
from ui.theme import puce

u = st.session_state.get("utilisateur") or {}
if u.get("role") != "medecin" or not u.get("id"):
    st.error("Cette page est réservée aux médecins.")
    st.stop()

uid = u["id"]
st.title("Demandes de rendez-vous")
st.caption("Accepter confirme le rendez-vous. Refuser libère le créneau et prévient le patient.")
avis = st.session_state.pop("avis_decision", None)
if avis and avis[0] == uid:
    st.success(avis[1])

try:
    with connexion() as cx:
        liste = demandes(cx, uid)
    puce("clock", f"En attente ({len(liste)})", "orange")
    if not liste:
        st.info("Aucune demande en attente.")
    for r in liste:
        debut, fin = (datetime.fromisoformat(r[k]) for k in ("debut", "fin"))
        cle = f"{uid}_{r['id']}_{r['creneau_id']}"
        with st.container(border=True):
            st.subheader(f"{debut:%d/%m/%Y} · {debut:%H:%M} – {fin:%H:%M}", anchor=False)
            st.text(f"{r['prenom']} {r['nom']} · Demande n° {r['id']}")
            a, b = st.columns(2)
            oui = a.button("Accepter", key="oui_"+cle, type="primary", icon=":material/check:")
            non = b.button("Refuser", key="non_"+cle, icon=":material/close:")
            if oui or non:
                with connexion() as cx:
                    decider(cx, uid, r["id"], r["creneau_id"], "CONFIRME" if oui else "REFUSE")
                action = "confirmé" if oui else "refusé"
                st.session_state["avis_decision"] = (uid, f"Rendez-vous du {debut:%d/%m/%Y à %H:%M} {action}.")
                st.rerun()
except ValueError as erreur:
    st.warning(str(erreur))
except sqlite3.Error:
    st.error("Impossible de traiter la demande. Actualisez la page et vérifiez son état.")
