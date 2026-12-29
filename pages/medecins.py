"""US05 - Page liste des médecins."""
import streamlit as st

from core.db import connexion
from services.medecin_service import lister_medecins
from ui.theme import avatar_medecin, carte

st.title("Médecins")
with connexion() as cx:
    medecins = lister_medecins(cx)

if not medecins:
    st.info("Aucun médecin disponible pour le moment. Revenez plus tard.")

specialite = st.selectbox("Rechercher par spécialité",
                          ["Toutes les spécialités"] + sorted({m["specialite"] for m in medecins}))
if specialite != "Toutes les spécialités":
    medecins = [m for m in medecins if m["specialite"] == specialite]

for m in medecins:
    photo, infos = st.columns([1, 6], vertical_alignment="center")
    photo.image(avatar_medecin(m["prenom"]), width=100)
    with infos:
        carte(f"Dr {m['prenom']} {m['nom']}", f"{m['specialite']} · {m['cabinet']}")
        with st.expander("Voir la fiche"):
            st.write(f"E-mail : {m['email']}")
            st.write(f"Téléphone : {m['telephone']}")
        if st.button("Voir les disponibilités", key=f"dispo_{m['id']}"):
            st.session_state["medecin_id"] = m["id"]
            st.switch_page("pages/disponibilites.py")
