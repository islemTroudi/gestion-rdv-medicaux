import sqlite3
from datetime import date
from pathlib import Path

from services.auth_service import inscrire
from services.planning_service import planning


def base_test():
    cx = sqlite3.connect(":memory:")
    cx.executescript(Path("core/schema.sql").read_text(encoding="utf-8"))
    patient = inscrire(cx, {"nom": "Test", "prenom": "Lina",
                            "email": "lina@exemple.tn",
                            "telephone": "20000000", "mdp": "Demo1234!"})
    rdvs = [(1, "2027-01-05 10:00", "10:30", "ANNULE"),
            (2, "2027-01-05 09:00", "09:30", "CONFIRME"),
            (3, "2027-01-07 09:00", "09:30", "CONFIRME")]
    for i, debut, heure_fin, statut in rdvs:
        fin = debut[:11] + heure_fin
        cx.execute("INSERT INTO creneau (id, medecin_id, debut, fin) "
                   "VALUES (?, 10, ?, ?)", (i, debut, fin))
        cx.execute("INSERT INTO rendez_vous (patient_id, creneau_id, statut, cree_le) "
                   "VALUES (?, ?, ?, ?)", (patient, i, statut, debut))
    return cx


def test_jour_trie_avec_annule():
    rdvs = planning(base_test(), 10, date(2027, 1, 5))
    assert [r["statut"] for r in rdvs] == ["CONFIRME", "ANNULE"]


def test_semaine():
    assert len(planning(base_test(), 10, date(2027, 1, 5), "Semaine")) == 3