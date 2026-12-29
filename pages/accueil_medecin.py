"""US17 - Accueil du médecin (SCRUM-45)."""
from datetime import date, datetime, timedelta

import streamlit as st

from core.db import connexion
from services.decision_service import demandes
from services import notification_service as ns
from services.creneau_service import lister_creneaux
from ui.theme import carte, heros, ligne_rdv, profil, tuiles

utilisateur = st.session_state.get("utilisateur")
if not utilisateur or utilisateur["role"] != "medecin":
    st.error("Page réservée aux médecins.")
    st.stop()

uid = utilisateur["id"]
with connexion() as cx:
    attente = len(demandes(cx, uid))
    creneaux = lister_creneaux(cx, uid)
    notifications = ns.lister(cx, uid)
    agenda = cx.execute(
        """SELECT c.debut, r.patient_id, u.nom, u.prenom FROM rendez_vous r
           JOIN creneau c ON c.id=r.creneau_id JOIN utilisateur u ON u.id=r.patient_id
           WHERE c.medecin_id=? AND r.statut='CONFIRME' ORDER BY c.debut""", (uid,)).fetchall()
maintenant = datetime.now().isoformat(" ", "minutes")
jour, semaine = date.today().isoformat(), (date.today() + timedelta(days=7)).isoformat()
with connexion() as cx:
    en_attente = cx.execute(
        """SELECT COUNT(*) FROM rendez_vous r JOIN creneau c ON c.id=r.creneau_id
           WHERE c.medecin_id=? AND r.statut='EN_ATTENTE' AND c.debut>?""", (uid, maintenant)).fetchone()[0]
non_lues = sum(not n["lue"] for n in notifications)

_, cloche, nom = st.columns([6, 1, 1.6], vertical_alignment="center")
if cloche.button(str(non_lues), icon=":material/notifications:", help="Notifications"):
    st.switch_page("pages/notifications.py")
with nom:
    profil(f"Dr {utilisateur['prenom']}")
heros("hero_medecin", f"Bonjour, Dr {utilisateur['prenom']} !",
      "Gérez vos rendez-vous et suivez votre agenda en toute simplicité.", "hero_medecin")
tuiles(("calendar-days", sum(r["debut"][:10] == jour for r in agenda), "Rendez-vous aujourd’hui", "bleu"),
       ("users", len({r["patient_id"] for r in agenda}), "Total patients", "vert"),
       ("calendar-check", sum(jour <= r["debut"][:10] < semaine for r in agenda), "Rendez-vous sur 7 jours", "violet"),
       ("clock", sum(not c["reserve"] for c in creneaux), "Créneaux libres à venir", "orange"))

if st.button(f"Demandes en attente ({attente})", icon=":material/pending_actions:"):
    st.switch_page("pages/demandes.py")
if st.button(f"Demandes à traiter : {en_attente}", icon=":material/pending_actions:", width="stretch"):
    st.switch_page("pages/demandes.py")

gauche, droite = st.columns([1.8, 1], gap="medium")
with gauche.container(border=True):
    st.subheader("Mon agenda", anchor=False)
    futurs = [r for r in agenda if r["debut"] > maintenant][:4]
    if not futurs:
        st.info("Aucun rendez-vous à venir.")
    for r in futurs:
        ligne_rdv(r["debut"], f"{r['prenom']} {r['nom']}", "Consultation")
    if st.button("Gérer mes créneaux", type="primary", icon=":material/schedule:"):
        st.switch_page("pages/medecin_creneaux.py")
with droite.container(border=True):
    st.subheader("Notifications", anchor=False)
    for n in notifications[:3]:
        carte(n["message"], n["cree_le"][:16])
    if not notifications:
        st.write("Aucune notification.")
    if st.button("Voir toutes", icon=":material/arrow_forward:"):
        st.switch_page("pages/notifications.py")
