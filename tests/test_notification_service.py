"""US15 - notifications et rappels."""
from datetime import datetime, timedelta

import pytest

from core import db, seed
from services import notification_service as ns


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")
    seed.remplir()


def reserver(cx):
    c = cx.execute("SELECT id, medecin_id, debut FROM creneau ORDER BY debut, id LIMIT 1").fetchone()
    cx.execute("INSERT INTO rendez_vous(patient_id,creneau_id,statut) VALUES(1,?,'CONFIRME')", (c["id"],))
    return c


def test_confirmation_modification_annulation():
    with db.connexion() as cx:
        c = reserver(cx)
        cx.execute("UPDATE rendez_vous SET creneau_id=?", (c["id"] + 1,))
        cx.execute("UPDATE rendez_vous SET statut='ANNULE'")
        for uid in (1, c["medecin_id"]):
            assert ns.nombre_non_lues(cx, uid) == 3
        ns.tout_marquer_lu(cx, 1)
        assert ns.nombre_non_lues(cx, 1) == 0


@pytest.mark.parametrize("actif,attendu", [(True, 1), (False, 0)])
def test_rappel_unique_et_desactivable(actif, attendu):
    with db.connexion() as cx:
        c = reserver(cx)
        ns.regler_rappels(cx, 1, actif)
        veille = datetime.fromisoformat(c["debut"]) - timedelta(hours=2)
        ns.creer_rappels(cx, 1, veille)
        ns.creer_rappels(cx, 1, veille)
        assert sum(n["message"].startswith("Rappel") for n in ns.lister(cx, 1)) == attendu
