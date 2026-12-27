"""US05 - Page liste des médecins."""
import sqlite3

import streamlit as st

from services.medecin_service import lister_medecins


def base_exemple() -> sqlite3.Connection:
    """TEMPORAIRE : à remplacer par la connexion de core/db.py."""
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE utilisateur (id INTEGER PRIMARY KEY, nom, prenom, email,
                              telephone, role, actif);
    CREATE TABLE specialite (id INTEGER PRIMARY KEY, nom);
    CREATE TABLE medecin (utilisateur_id, specialite_id, cabinet);
    INSERT INTO utilisateur VALUES
      (1,'Exemple','Amira','a@test.tn','00 000 000','medecin',1),
      (2,'Demo','Sami','s@test.tn','00 000 000','medecin',1);
    INSERT INTO specialite VALUES (1,'Cardiologie'), (2,'Dermatologie');
    INSERT INTO medecin VALUES (1,1,'Cabinet A'), (2,2,'Cabinet B');
    """)
    return c


st.title("Médecins")
medecins = lister_medecins(base_exemple())

if not medecins:
    st.info("Aucun médecin disponible pour le moment. Revenez plus tard.")

for m in medecins:
    with st.container(border=True):
        st.subheader(f"Dr {m['prenom']} {m['nom']}")
        st.write(f"{m['specialite']} · {m['cabinet']}")
        with st.expander("Voir la fiche"):
            st.write(f"E-mail : {m['email']}")
            st.write(f"Téléphone : {m['telephone']}")
        if st.button("Voir les disponibilités", key=f"dispo_{m['id']}"):
            st.session_state["medecin_id"] = m["id"]
            try:
                st.switch_page("pages/disponibilites.py")
            except st.errors.StreamlitAPIException:
                st.info("La page des disponibilités n'est pas encore prête.")