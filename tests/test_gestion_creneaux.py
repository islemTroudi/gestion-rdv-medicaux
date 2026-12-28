import sqlite3
from datetime import datetime, timedelta

import pytest

from services import creneau_service as s

D = (datetime.now() + timedelta(days=3)).replace(hour=9, minute=0,
                                                 second=0, microsecond=0)
M = timedelta(minutes=30)


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE creneau (id INTEGER PRIMARY KEY, medecin_id, debut, fin);
    CREATE TABLE rendez_vous (creneau_id, statut);
    """)
    yield c
    c.close()


def test_recurrence_modification_suppression(conn):
    s.ajouter_creneaux(conn, 1, D, D + M, semaines=3)
    ids = [x["id"] for x in s.lister_creneaux(conn, 1)]
    assert len(ids) == 3
    s.modifier_creneau(conn, 1, ids[0], D + M, D + 2 * M)
    s.supprimer_creneau(conn, 1, ids[1])
    assert len(s.lister_creneaux(conn, 1)) == 2


def test_chevauchement_annule_toute_la_serie(conn):
    s.ajouter_creneaux(conn, 1, D + timedelta(weeks=1), D + timedelta(weeks=1) + M)
    with pytest.raises(ValueError):
        s.ajouter_creneaux(conn, 1, D, D + M, semaines=2)
    assert len(s.lister_creneaux(conn, 1)) == 1


def test_refus_passe_reserve_et_autre_medecin(conn):
    with pytest.raises(ValueError):
        s.ajouter_creneaux(conn, 1, datetime(2020, 1, 1, 9), datetime(2020, 1, 1, 10))
    s.ajouter_creneaux(conn, 1, D, D + M)
    with pytest.raises(ValueError):
        s.supprimer_creneau(conn, 2, 1)
    conn.execute("INSERT INTO rendez_vous VALUES (1, 'CONFIRME')")
    with pytest.raises(ValueError):
        s.supprimer_creneau(conn, 1, 1)