import streamlit as st

from core.db import connexion
from services.historique_service import historique
from services.notification_service import nombre_non_lues
from ui.theme import heros, ligne_rdv, profil, tuiles

u = st.session_state.get("utilisateur")
if not u:
    zone = heros("hero_public", "Prenez vos rendez-vous médicaux en toute simplicité",
                 "Une solution rapide et sécurisée pour gérer vos rendez-vous chez vos professionnels de santé.",
                 "hero_accueil")
    a, b = zone.columns(2)
    if a.button("Prendre un rendez-vous", type="primary", width="stretch", icon=":material/calendar_month:"):
        st.switch_page("pages/connexion.py")
    if b.button("Créer un compte", width="stretch", icon=":material/person_add:"):
        st.switch_page("pages/inscription.py")
    tuiles(("zap", "Rapide", "Réservez en quelques clics", "bleu"),
           ("shield-check", "Sécurisé", "Mot de passe protégé", "vert"),
           ("calendar-days", "Flexible", "Modifiez ou annulez facilement", "violet"),
           ("users", "Accessible", "Pour tous les patients", "orange"))
    st.subheader("Comment ça marche ?", anchor=False, text_alignment="center")
    tuiles(("user", "1", "Créez votre compte", "bleu"),
           ("calendar-days", "2", "Choisissez un médecin et une date", "bleu"),
           ("calendar-check", "3", "Envoyez votre demande", "vert"))
    st.markdown('<div class="pied">MediRendez<small>Votre santé, notre priorité</small></div>',
                unsafe_allow_html=True)
    st.stop()

with connexion() as cx:
    non_lues = nombre_non_lues(cx, u["id"])
a_venir, passes = historique(u["id"])
prochains = sorted((r for r in a_venir if r["statut"] in ("CONFIRME", "EN_ATTENTE")), key=lambda r: r["debut"])

_, cloche, nom = st.columns([6, 1, 1.4], vertical_alignment="center")
cloche.page_link("pages/notifications.py", label=str(non_lues), icon=":material/notifications:")
with nom:
    profil(u["prenom"])
zone = heros("hero_patient", f"Bonjour, {u['prenom']} !",
             "Bienvenue sur votre espace patient. Gérez vos rendez-vous facilement et en toute sécurité.",
             "hero_patient")
if zone.button("Prendre un rendez-vous", type="primary", icon=":material/calendar_month:"):
    st.switch_page("pages/medecins.py")
tuiles(("calendar-days", len(prochains), "Rendez-vous à venir", "bleu"),
       ("clock", len(passes), "Rendez-vous passés", "vert"),
       ("bell", non_lues, "Notifications non lues", "violet"))

attente = sum(r["statut"] == "EN_ATTENTE" for r in a_venir)
if attente:
    st.page_link("pages/historique.py", label=f"Demandes en attente ({attente})", icon=":material/pending_actions:")

liste, aide = st.columns([2.6, 1], gap="medium")
with liste.container(border=True):
    st.subheader("Mes prochains rendez-vous", anchor=False)
    if not prochains:
        st.info("Aucun rendez-vous confirmé à venir.")
    for r in prochains[:3]:
        ligne_rdv(r["debut"], r["specialite"], f"Dr {r['prenom']} {r['nom']},", r["statut"])
    st.page_link("pages/historique.py", label="Voir tous mes rendez-vous", icon=":material/arrow_forward:")
with aide.container(border=True):
    st.subheader("Besoin d’aide ?", anchor=False)
    st.write("Notre équipe est là pour vous aider.")
    with st.popover("Nous contacter", icon=":material/mail:", width="stretch"):
        st.write("Adresse de démonstration : contact@medirendez.example")
    st.page_link("pages/profil.py", label="Voir mon profil", icon=":material/person:")
