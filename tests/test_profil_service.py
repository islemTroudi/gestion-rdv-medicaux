"""US03 • Vérifications sur une base isolée."""
import pytest
from streamlit.testing.v1 import AppTest

from core import db
from services.profil_service import get_profil, modifier_profil

CONTACT = dict(nom=" Ben Ali ", prenom="Inès", telephone="22 123 456", adresse=" Sousse ")


@pytest.fixture
def comptes(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "profil.db")
    monkeypatch.delenv("RDV_DEMO", raising=False)
    db.initialiser()
    with db.connexion() as cx:
        cx.executemany("""
            INSERT INTO utilisateur VALUES (?, 'Test', ?, ?, '00000000', NULL, 'x', ?, ?)
        """, [(1, "Alice", "a@example.org", "patient", 1),
              (2, "Bilel", "b@example.org", "patient", 1),
              (3, "Sami", "s@example.org", "medecin", 1),
              (4, "Inactif", "i@example.org", "patient", 0)])


def test_modification_limitee_au_patient(comptes):
    autre = get_profil(2)
    assert get_profil(1)["adresse"] == ""
    modifier_profil(1, dict(CONTACT, id=2, role="admin", email="x", mdp_hash="y"))
    assert get_profil(1) == dict(id=1, nom="Ben Ali", prenom="Inès",
                                 telephone="22123456", adresse="Sousse")
    assert get_profil(2) == autre
    with db.connexion() as cx:
        assert tuple(cx.execute("SELECT role,email,mdp_hash FROM utilisateur WHERE id=1").fetchone()) == (
            "patient", "a@example.org", "x")


def test_adresse_facultative(comptes):
    modifier_profil(1, CONTACT)
    modifier_profil(1, dict(CONTACT, adresse=" ", telephone="+216 22 123 456"))
    assert get_profil(1)["adresse"] == ""
    assert get_profil(1)["telephone"] == "+21622123456"


@pytest.mark.parametrize("champ,valeur", [
    ("nom", " "), ("prenom", "A3"), ("telephone", "1234"), ("telephone", "abcdefgh")])
def test_refus_sans_modification(comptes, champ, valeur):
    avant = get_profil(1)
    with pytest.raises(ValueError):
        modifier_profil(1, {**CONTACT, champ: valeur})
    assert get_profil(1) == avant


@pytest.mark.parametrize("identifiant", [3, 4, 99, None])
def test_acces_refuse(comptes, identifiant):
    with pytest.raises(ValueError):
        get_profil(identifiant)
    with pytest.raises(ValueError):
        modifier_profil(identifiant, CONTACT)


def test_formulaire_et_session(comptes):
    app = AppTest.from_file(str(db.RACINE / "app.py"), default_timeout=10)
    app.session_state["utilisateur"] = {"id": 1, "prenom": "Alice", "role": "patient"}
    app.run().switch_page("pages/profil.py").run()
    assert not app.exception
    assert [t.value for t in app.text_input] == ["Test", "Alice", "00000000", ""]
    app.text_input[1].set_value("Inès")
    next(b for b in app.button if b.label.startswith("Enregistrer")).click().run()
    assert not app.exception and app.success
    assert app.session_state["utilisateur"]["prenom"] == get_profil(1)["prenom"] == "Inès"
    assert app.session_state["utilisateur"]["role"] == "patient"
