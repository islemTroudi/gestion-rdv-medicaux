import os

import streamlit as st

from core.db import connexion, initialiser
from services.auth_service import deconnecter, session_expiree
from services.notification_service import creer_rappels, nombre_non_lues
from ui.theme import ASSETS, appliquer

st.set_page_config(page_title="MediRendez", page_icon=str(ASSETS / "icons" / "calendar-check.svg"), layout="wide")
initialiser()
appliquer()

# US02 : fermeture de la session après 15 minutes d'inactivité
if st.session_state.get("utilisateur") and session_expiree(st.session_state):
    deconnecter(st.session_state)
    st.warning("Session expirée. Veuillez vous reconnecter.")

# Mode démo, pour tester avant que la connexion soit prête : RDV_DEMO=patient ou medecin
demo = os.getenv("RDV_DEMO")
if demo in ("patient", "medecin") and "utilisateur" not in st.session_state:
    with connexion() as cx:
        u = cx.execute("SELECT id, prenom, role FROM utilisateur WHERE role=?", (demo,)).fetchone()
    if u:
        st.session_state.utilisateur = dict(u)


ICONES = {"accueil": "home", "accueil_medecin": "home", "inscription": "person_add", "connexion": "login",
          "medecins": "add_circle", "disponibilites": "schedule", "reservation": "event_available",
          "historique": "calendar_month", "gerer_rdv": "edit_calendar", "profil": "person",
          "medecin_creneaux": "schedule", "demandes": "pending_actions", "mot_de_passe": "lock_reset",
          "admin": "manage_accounts", "planning_medecin": "calendar_month"}


def page(fichier, titre, **options):
    return st.Page(f"pages/{fichier}.py", title=titre, icon=f":material/{ICONES[fichier]}:", **options)


utilisateur = st.session_state.get("utilisateur")
if not utilisateur:
    pages = [page("accueil", "Accueil", default=True), page("inscription", "Créer un compte"),
             page("connexion", "Se connecter"),
             page("mot_de_passe", "Mot de passe oublié", visibility="hidden")]
elif utilisateur["role"] == "admin":
    pages = [page("admin", "Administration", default=True)]
elif utilisateur["role"] == "medecin":
    pages = [page("accueil_medecin", "Accueil", default=True),
             page("demandes", "Demandes"),
             page("planning_medecin", "Mon planning"),
             page("medecin_creneaux", "Mes créneaux")]
else:
    pages = [page("accueil", "Accueil", default=True), page("medecins", "Médecins"),
             page("disponibilites", "Disponibilités"), page("reservation", "Réservation"),
             page("historique", "Mes rendez-vous"), page("gerer_rdv", "Gérer un rendez-vous"),
             page("profil", "Mon profil")]

if utilisateur:
    with connexion() as cx:
        creer_rappels(cx, utilisateur["id"])
        non_lues = nombre_non_lues(cx, utilisateur["id"])
    pages.append(st.Page("pages/notifications.py", url_path="notifications", icon=":material/notifications:",
                         title=f"Notifications ({non_lues})" if non_lues else "Notifications"))

navigation = st.navigation(pages, position="sidebar" if utilisateur else "top")
if utilisateur:
    st.sidebar.button("Se déconnecter", on_click=deconnecter, args=(st.session_state,),
                      icon=":material/logout:", width="stretch")
    st.sidebar.image(str(ASSETS / ("menu_medecin.png" if utilisateur["role"] == "medecin" else "menu_patient.png")))
navigation.run()
