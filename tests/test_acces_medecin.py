"""US17 - les pages médecin sont réservées aux médecins."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from core import db

PAGES = Path(__file__).resolve().parent.parent / "pages"


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")
    db.initialiser()


def ouvrir(page, role=None):
    at = AppTest.from_file(str(PAGES / page), default_timeout=30)
    if role:
        at.session_state["utilisateur"] = {"id": 1, "prenom": "Test", "role": role}
    return at.run()


@pytest.mark.parametrize("page", ["accueil_medecin.py", "medecin_creneaux.py"])
@pytest.mark.parametrize("role", [None, "patient"])
def test_acces_refuse(page, role):
    assert [e.value for e in ouvrir(page, role).error] == ["Page réservée aux médecins."]


def test_acces_medecin():
    at = ouvrir("accueil_medecin.py", "medecin")
    assert not at.error and not at.exception
    assert any("Créneaux libres" in m.value for m in at.markdown)
