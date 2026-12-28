"""US01 et US02 - inscription, connexion, session."""
import time

import pytest

from core import db
from services.auth_service import connecter, inscrire, session_expiree

DONNEES = {"nom": "Test", "prenom": "Nadia", "email": "Nadia@exemple.tn",
           "telephone": "22000000", "mdp": "Secret123"}


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")
    db.initialiser()


def test_inscription_puis_connexion():
    with db.connexion() as cx:
        inscrire(cx, DONNEES)
        assert connecter(cx, "nadia@exemple.tn", "Secret123")["role"] == "patient"
        assert connecter(cx, "nadia@exemple.tn", "mauvais123") is None


@pytest.mark.parametrize("champ,valeur", [("nom", ""), ("email", "faux"), ("mdp", "court")])
def test_inscription_refusee(champ, valeur):
    with db.connexion() as cx, pytest.raises(ValueError):
        inscrire(cx, {**DONNEES, champ: valeur})


def test_email_unique():
    with db.connexion() as cx:
        inscrire(cx, DONNEES)
        with pytest.raises(ValueError):
            inscrire(cx, DONNEES)


def test_expiration():
    assert not session_expiree({})
    assert session_expiree({"derniere_activite": time.time() - 16 * 60})
