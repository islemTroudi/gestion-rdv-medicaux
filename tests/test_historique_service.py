"""US13 • Historique, visibilité et transmission du rendez-vous à gérer."""
from datetime import datetime

import pytest
from streamlit.testing.v1 import AppTest

from core import db
from services.historique_service import historique

DATE = datetime(2026, 12, 28, 10)


@pytest.fixture
def planning(tmp_path, monkeypatch):
    monkeypatch.delenv("RDV_DEMO", raising=False)
    monkeypatch.setattr(db, "DB", tmp_path / "historique.db")
    db.initialiser()
    with db.connexion() as cx:
        cx.executemany("""
            INSERT INTO utilisateur VALUES (?, 'Test', ?, ?, '00000000', NULL, 'x', ?, 1)
        """, [(1, "Alice", "a@example.org", "patient"),
              (2, "Bilel", "b@example.org", "patient"),
              (3, "Sami", "s@example.org", "medecin")])
        cx.execute("INSERT INTO specialite VALUES (1, 'Cardiologie')")
        cx.execute("INSERT INTO medecin VALUES (3, 1, 'Cabinet A')")
        for i, jour in enumerate(["2099-01-02", "2099-01-03", "2001-01-01",
                                  "2000-01-01", "2099-01-04", "2099-01-05"], 1):
            cx.execute("INSERT INTO creneau VALUES (?,3,?,?)",
                       (i, jour + " 09:00", jour + " 09:30"))
            statut = "ANNULE" if i in (4, 5) else "CONFIRME"
            cx.execute("INSERT INTO rendez_vous(id,patient_id,creneau_id,statut) VALUES (?,?,?,?)",
                       (100 + i, 2 if i == 6 else 1, i, statut))


def test_filtre_et_tri(planning):
    futurs, passes = historique(1, maintenant=DATE)
    assert [r["rdv_id"] for r in futurs] == [105, 102, 101]
    assert [r["rdv_id"] for r in passes] == [103, 104]
    assert [r["rdv_id"] for r in historique(2, maintenant=DATE)[0]] == [106]
    assert futurs[0]["specialite"] == "Cardiologie"
    assert futurs[0]["prenom"] == "Sami"


def test_statuts_sans_modifier_la_base(planning):
    futurs, passes = historique(1, maintenant=DATE)
    assert [r["etat"] for r in futurs] == ["Annulé", "Confirmé", "Confirmé"]
    assert [r["etat"] for r in passes] == ["Passé", "Annulé"]
    assert passes[0]["statut"] == "CONFIRME"


def test_debut_atteint(planning):
    futurs, passes = historique(1, maintenant=datetime(2099, 1, 3, 9))
    assert passes[0]["rdv_id"] == 102
    assert all(r["etat"] != "Confirmé" for r in futurs)


def test_patient_inactif_et_inconnu(planning):
    with db.connexion() as cx:
        cx.execute("UPDATE utilisateur SET actif=0 WHERE id=1")
    for identifiant in (None, 1, 3, 99):
        assert historique(identifiant) == ([], [])


def test_bouton_gerer(planning):
    app = AppTest.from_file(str(db.RACINE / "app.py"), default_timeout=10)
    app.session_state["utilisateur"] = {"id": 1, "prenom": "Alice", "role": "patient"}
    app.run().switch_page("pages/historique.py").run()
    assert not app.exception
    assert {b.key for b in app.button if b.label == "Gérer"} == {"gerer_101", "gerer_102"}
    app.button(key="gerer_102").click().run()
    assert not app.exception
    assert app.session_state["rdv_id"] == 102
