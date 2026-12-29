import sqlite3
from pathlib import Path

from services.admin_service import changer_etat, creer_compte, journaliser
from services.auth_service import connecter

DONNEES = {"nom": "Test", "prenom": "Lina", "email": "lina@exemple.tn",
           "telephone": "20000000", "mdp": "Demo1234!"}


def base_test():
    cx = sqlite3.connect(":memory:")
    cx.executescript(Path("core/schema.sql").read_text(encoding="utf-8"))
    return cx


def test_desactiver_puis_reactiver():
    cx = base_test()
    id_ = creer_compte(cx, DONNEES)
    changer_etat(cx, id_, False)
    assert connecter(cx, DONNEES["email"], DONNEES["mdp"]) is None
    changer_etat(cx, id_, True)
    assert connecter(cx, DONNEES["email"], DONNEES["mdp"]) is not None


def test_creer_medecin():
    cx = base_test()
    cx.execute("INSERT INTO specialite (id, nom) VALUES (99, 'Test')")
    creer_compte(cx, DONNEES, "medecin", 99, "Cabinet A")
    assert connecter(cx, DONNEES["email"], DONNEES["mdp"])["role"] == "medecin"


def test_journal(tmp_path):
    fichier = tmp_path / "journal.log"
    journaliser(1, "Désactiver", 2, fichier)
    assert "Désactiver compte=2" in fichier.read_text(encoding="utf-8")