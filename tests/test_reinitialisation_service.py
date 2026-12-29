import sqlite3
from pathlib import Path

import pytest

from core.securite import hacher, verifier
from services.reinitialisation_service import DUREE, demander, reinitialiser

SCHEMA = Path(__file__).resolve().parent.parent / "core" / "schema.sql"


@pytest.fixture
def cx():
    c = sqlite3.connect(":memory:")
    c.executescript(SCHEMA.read_text(encoding="utf-8"))
    c.execute("INSERT INTO utilisateur (nom, prenom, email, telephone, mdp_hash, role) "
              "VALUES ('T', 'A', 'a@test.tn', '00', ?, 'patient')", (hacher("Ancien123!"),))
    yield c
    c.close()


def mot_de_passe(cx):
    return cx.execute("SELECT mdp_hash FROM utilisateur").fetchone()[0]


def test_change_le_mot_de_passe_une_seule_fois(cx):
    jeton = demander(cx, "A@test.tn")
    reinitialiser(cx, jeton, "Nouveau123!")
    assert verifier("Nouveau123!", mot_de_passe(cx))
    assert not verifier("Ancien123!", mot_de_passe(cx))
    with pytest.raises(ValueError):
        reinitialiser(cx, jeton, "Encore123!")


def test_lien_expire_apres_24_heures(cx):
    jeton = demander(cx, "a@test.tn", maintenant=1000)
    with pytest.raises(ValueError):
        reinitialiser(cx, jeton, "Nouveau123!", maintenant=1000 + DUREE)


def test_refus_mot_de_passe_court_et_email_inconnu(cx):
    with pytest.raises(ValueError):
        reinitialiser(cx, demander(cx, "a@test.tn"), "court")
    assert demander(cx, "inconnu@test.tn") is None