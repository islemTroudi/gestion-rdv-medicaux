import sqlite3
from datetime import datetime

from services.creneau_service import creneaux_libres


def test_exclut_passes_reserves_et_autres_medecins():
    c = sqlite3.connect(":memory:")
    c.executescript("""
    CREATE TABLE creneau (id INTEGER PRIMARY KEY, medecin_id, debut, fin);
    CREATE TABLE rendez_vous (creneau_id, statut);
    INSERT INTO creneau VALUES
      (1,1,'2026-01-01 09:00','2026-01-01 09:30'),
      (2,1,'2027-01-05 09:00','2027-01-05 09:30'),
      (3,1,'2027-01-05 10:00','2027-01-05 10:30'),
      (4,1,'2027-01-04 09:00','2027-01-04 09:30'),
      (5,2,'2027-01-05 09:00','2027-01-05 09:30');
    INSERT INTO rendez_vous VALUES (2,'CONFIRME'), (3,'ANNULE');
    """)
    libres = creneaux_libres(c, 1, datetime(2026, 12, 27, 12, 0))
    assert [x["id"] for x in libres] == [4, 3]