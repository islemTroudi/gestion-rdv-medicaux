"""US05 - Page liste des médecins."""
import streamlit as st

from core.db import connexion
from services.medecin_service import lister_medecins
from ui.theme import carte

st.title("Médecins")
with connexion() as cx:
    medecins = lister_medecins(cx)

if not medecins:
    st.info("Aucun médecin disponible pour le moment. Revenez plus tard.")

for m in medecins:
    carte(f"Dr {m['prenom']} {m['nom']}", f"{m['specialite']} · {m['cabinet']}")
    with st.expander("Voir la fiche"):
        st.write(f"E-mail : {m['email']}")
        st.write(f"Téléphone : {m['telephone']}")
    if st.button("Voir les disponibilités", key=f"dispo_{m['id']}"):
        st.session_state["medecin_id"] = m["id"]
        st.switch_page("pages/disponibilites.py")