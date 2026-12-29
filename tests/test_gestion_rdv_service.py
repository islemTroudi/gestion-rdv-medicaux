import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from services.gestion_rdv_service import FORMAT, annuler, modifier


def base_test(heures=72):
    cx = sqlite3.connect(":memory:")  # base temporaire
    cx.executescript(Path("core/schema.sql").read_text(encoding="utf-8"))
    for id_, dans in ((1, heures), (2, 96)):
        debut = datetime.now() + timedelta(hours=dans)
        cx.execute(
            "INSERT INTO creneau (id, medecin_id, debut, fin) VALUES (?, 10, ?, ?)",
            (id_, debut.strftime(FORMAT),
             (debut + timedelta(minutes=30)).strftime(FORMAT)))
    cx.execute(
        "INSERT INTO rendez_vous (id, patient_id, creneau_id, statut, cree_le) "
        "VALUES (1, 1, 1, 'CONFIRME', ?)", (datetime.now().strftime(FORMAT),))
    return cx


def etat(cx):
    return cx.execute(
        "SELECT creneau_id, statut FROM rendez_vous WHERE id = 1").fetchone()


def test_modifier():
    cx = base_test()
    modifier(cx, 1, 2, 1)
    assert etat(cx) == (2, "EN_ATTENTE")


def test_modification_refusee_a_moins_de_24h():
    with pytest.raises(ValueError):
        modifier(base_test(heures=5), 1, 2, 1)


def test_annulation_sans_delai():
    cx = base_test(heures=5)
    annuler(cx, 1, 1)
    assert etat(cx) == (1, "ANNULE")


def test_annuler_le_rdv_d_un_autre():
    with pytest.raises(ValueError):
        annuler(base_test(), 1, 999)
