import os

import streamlit as st

from core.db import connexion, initialiser
from ui.theme import appliquer

st.set_page_config(page_title="MediRDV", page_icon="➕", layout="wide")
initialiser()
appliquer()

# Mode démo, pour tester avant que la connexion soit prête : RDV_DEMO=patient ou medecin
demo = os.getenv("RDV_DEMO")
if demo in ("patient", "medecin") and "utilisateur" not in st.session_state:
    with connexion() as cx:
        u = cx.execute("SELECT id, prenom, role FROM utilisateur WHERE role=?", (demo,)).fetchone()
    if u:
        st.session_state.utilisateur = dict(u)


def page(fichier, titre, **options):
    return st.Page(f"pages/{fichier}.py", title=titre, **options)


utilisateur = st.session_state.get("utilisateur")
if not utilisateur:
    pages = [page("accueil", "Accueil", default=True), page("inscription", "Créer un compte"),
             page("connexion", "Se connecter")]
elif utilisateur["role"] == "medecin":
    pages = [page("accueil_medecin", "Accueil", default=True),
             page("medecin_creneaux", "Mes créneaux")]
else:
    pages = [page("accueil", "Accueil", default=True), page("medecins", "Médecins"),
             page("disponibilites", "Disponibilités"), page("reservation", "Réservation"),
             page("historique", "Mes rendez-vous"), page("gerer_rdv", "Gérer un rendez-vous"),
             page("profil", "Mon profil")]

st.navigation(pages).run()
