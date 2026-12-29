import streamlit as st

from core.db import connexion
from services import notification_service as ns
from ui.theme import carte

u = st.session_state.get("utilisateur")
if not u:
    st.error("Connectez-vous pour voir vos notifications.")
    st.stop()


def marquer():
    with connexion() as cx:
        ns.tout_marquer_lu(cx, u["id"])


def regler():
    with connexion() as cx:
        ns.regler_rappels(cx, u["id"], st.session_state["rappels"])
    st.toast("Préférence enregistrée.")


st.title("Notifications")
st.info("Démonstration : aucun e-mail réel n'est envoyé. Chaque message ci-dessous simule un e-mail.")
with connexion() as cx:
    liste = ns.lister(cx, u["id"])
    actifs = ns.rappels_actifs(cx, u["id"])
if u["role"] == "patient":
    st.toggle("Recevoir les rappels 24 h avant", value=actifs, key="rappels", on_change=regler)
if any(not n["lue"] for n in liste):
    st.button("Tout marquer comme lu", on_click=marquer)
if not liste:
    st.write("Aucune notification pour le moment.")
for n in liste:
    carte(("Nouveau : " if not n["lue"] else "") + n["message"], f"Envoyée le {n['cree_le'][:16]}")
