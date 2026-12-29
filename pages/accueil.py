import streamlit as st

from services.historique_service import historique
from ui.theme import avatar, banniere, carte, tuiles

u = st.session_state.get("utilisateur")
if not u:
    banniere("Prenez vos rendez-vous médicaux en toute simplicité",
             "Une solution rapide et sécurisée pour gérer vos rendez-vous.", avatar("medecin_h"))
    a, b, _ = st.columns([1, 1, 2])
    if a.button("📅 Prendre un rendez-vous", type="primary", width="stretch"):
        st.switch_page("pages/connexion.py")
    if b.button("Créer un compte", width="stretch"):
        st.switch_page("pages/inscription.py")
    tuiles(("⚡", "Rapide", "Réservez en quelques clics"), ("🛡️", "Sécurisé", "Mot de passe protégé"),
           ("📅", "Flexible", "Modifiez ou annulez"), ("👥", "Accessible", "Pour tous les patients"))
    st.subheader("Comment ça marche ?")
    tuiles(("👤", "1", "Créez votre compte"), ("📅", "2", "Choisissez un médecin et une date"),
           ("✅", "3", "Confirmez votre rendez-vous"))
    st.stop()

a_venir, passes = historique(u["id"])
prochains = sorted((r for r in a_venir if r["statut"] == "CONFIRME"), key=lambda r: r["debut"])
banniere(f"Bonjour, {u['prenom']} ! 👋",
         "Gérez vos rendez-vous facilement et en toute sécurité.", avatar("patient"))
if st.button("📅 Prendre un rendez-vous →", type="primary"):
    st.switch_page("pages/medecins.py")
tuiles(("📅", len(prochains), "Rendez-vous à venir"), ("🕒", len(passes), "Rendez-vous passés"))
st.subheader("Mes prochains rendez-vous")
if not prochains:
    st.info("Aucun rendez-vous à venir.")
for r in prochains[:3]:
    carte(f"Dr {r['prenom']} {r['nom']} · {r['specialite']}",
          f"{r['debut'][8:10]}/{r['debut'][5:7]}/{r['debut'][:4]} à {r['debut'][11:16]} · Confirmé")
a, b = st.columns(2)
a.page_link("pages/historique.py", label="Voir tous mes rendez-vous →")
b.page_link("pages/profil.py", label="Voir mon profil →")
