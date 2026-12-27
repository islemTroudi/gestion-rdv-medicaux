import sqlite3

import pytest

from services.medecin_service import get_medecin, lister_medecins


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE utilisateur (id INTEGER PRIMARY KEY, nom, prenom, email,
                              telephone, role, actif);
    CREATE TABLE specialite (id INTEGER PRIMARY KEY, nom);
    CREATE TABLE medecin (utilisateur_id, specialite_id, cabinet);
    INSERT INTO utilisateur VALUES
      (1,'Zed','Ali','a@test.tn','00','medecin',1),
      (2,'Ben','Sara','s@test.tn','00','medecin',1),
      (3,'Old','Nour','n@test.tn','00','medecin',0);
    INSERT INTO specialite VALUES (1,'Cardiologie');
    INSERT INTO medecin VALUES (1,1,'A'), (2,1,'B'), (3,1,'C');
    """)
    yield c
    c.close()


def test_liste_actifs_tries(conn):
    assert [m["nom"] for m in lister_medecins(conn)] == ["Ben", "Zed"]


def test_fiche(conn):
    assert get_medecin(conn, 1)["specialite"] == "Cardiologie"


def test_inactif_ou_inconnu(conn):
    assert get_medecin(conn, 3) is None
    assert get_medecin(conn, 99) is None