"""US06 - filtrer les médecins par spécialité."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from core import db, seed

PAGE = Path(__file__).resolve().parent.parent / "pages" / "medecins.py"


def test_filtre(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")
    seed.remplir()
    at = AppTest.from_file(str(PAGE), default_timeout=30).run()
    assert len(at.button) == 4
    at.selectbox[0].select("Cardiologie").run()
    assert len(at.button) == 1 and not at.exception
