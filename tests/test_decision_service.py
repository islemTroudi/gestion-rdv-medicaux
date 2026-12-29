"""US14 • Base isolée, transactions, autorisations, historique et notifications."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import sqlite3
from threading import Barrier

import pytest
from streamlit.testing.v1 import AppTest

from core import db
from services.creneau_service import creneaux_libres, lister_creneaux
from services.decision_service import decider, demandes
from services.gestion_rdv_service import annuler, modifier, creneaux_proposes
from services.historique_service import historique
from services.notification_service import creer_rappels, lister
from services.reservation_service import reserver


def donnees(cx):
    cx.executemany("""INSERT INTO utilisateur VALUES (?, 'Test', ?, ?, '00000000',
                     NULL, 'x', ?, 1)""",
                   [(1,'Alice','a@test.fr','patient'), (2,'Ben','b@test.fr','patient'),
                    (3,'Sam','s@test.fr','medecin'), (4,'Eva','e@test.fr','medecin')])
    cx.execute("INSERT INTO specialite VALUES (1,'Cardiologie')")
    cx.execute("INSERT INTO medecin VALUES (3,1,'A'), (4,1,'B')")
    for i in (1, 2, 3):
        debut = datetime.now() + timedelta(days=i+2)
        cx.execute("INSERT INTO creneau VALUES (?,3,?,?)",
                   (i, debut.isoformat(" ", "minutes"),
                    (debut+timedelta(minutes=30)).isoformat(" ", "minutes")))


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "rdv.db")
    monkeypatch.delenv("RDV_DEMO", raising=False)
    db.initialiser()
    with db.connexion() as cx:
        donnees(cx)


def test_bloquer_et_confirmer():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        assert demandes(cx, 3)[0]["id"] == numero
        assert not demandes(cx, 4)
        assert 1 not in creneaux_proposes(cx, 3)
        assert lister_creneaux(cx, 3)[0]["reserve"]
        assert [c["id"] for c in creneaux_libres(cx, 3)] == [2, 3]
        assert "Nouvelle demande" in lister(cx, 3)[0]["message"]
        with pytest.raises(sqlite3.IntegrityError):
            cx.execute("INSERT INTO rendez_vous(patient_id,creneau_id,statut) VALUES(2,1,'CONFIRME')")
    assert historique(1)[0][0]["etat"] == "En attente"
    with db.connexion() as cx:
        decider(cx, 3, numero, 1, "CONFIRME")
        assert not demandes(cx, 3)
        assert 1 not in creneaux_proposes(cx, 3)
        assert "confirmé" in lister(cx, 1)[0]["message"]
    assert historique(1)[0][0]["etat"] == "Confirmé"


def test_refus_et_nouvelle_demande():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        decider(cx, 3, numero, 1, "REFUSE")
        assert "refusée" in lister(cx, 1)[0]["message"]
        assert 1 in creneaux_proposes(cx, 3)
        assert reserver(cx, 2, 1) != numero
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "CONFIRME")
    assert historique(1)[0][0]["etat"] == "Refusé"


@pytest.mark.parametrize("uid", [1, 4, 99, None])
def test_medecin_non_autorise(uid):
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        with pytest.raises(ValueError):
            decider(cx, uid, numero, 1, "CONFIRME")
        assert len(demandes(cx, 3)) == 1


def test_medecin_desactive():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        cx.execute("UPDATE utilisateur SET actif=0 WHERE id=3")
        assert not demandes(cx, 3)
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "REFUSE")


def test_annulation_en_attente():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        annuler(cx, numero, 1)
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "CONFIRME")
        assert 1 in creneaux_proposes(cx, 3)


@pytest.mark.parametrize("confirme", [True, False])
def test_changement_horaire(confirme):
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        if confirme:
            decider(cx, 3, numero, 1, "CONFIRME")
        modifier(cx, numero, 2, 1)
        assert demandes(cx, 3)[0]["creneau_id"] == 2
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "CONFIRME")
        assert 1 in creneaux_proposes(cx, 3)
        decider(cx, 3, numero, 2, "CONFIRME")


def test_expiration_et_decision_invalide():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "ANNULE")
        cx.execute("UPDATE creneau SET debut='2000-01-01 10:00' WHERE id=1")
        assert not demandes(cx, 3)
        with pytest.raises(ValueError):
            decider(cx, 3, numero, 1, "CONFIRME")
    assert historique(1)[1][0]["etat"] == "Sans réponse"


def test_rappels_apres_acceptation():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
        date = datetime.fromisoformat(demandes(cx, 3)[0]["debut"]) - timedelta(hours=1)
        creer_rappels(cx, 1, date)
        assert len(lister(cx, 1)) == 1
        decider(cx, 3, numero, 1, "CONFIRME")
        creer_rappels(cx, 1, date)
        assert lister(cx, 1)[0]["message"].startswith("Rappel")


def test_decisions_concurrentes():
    with db.connexion() as cx:
        numero = reserver(cx, 1, 1)
    barriere = Barrier(2, timeout=5)

    def essayer(statut):
        with db.connexion() as cx:
            barriere.wait()
            try:
                decider(cx, 3, numero, 1, statut)
                return statut
            except ValueError:
                return None

    with ThreadPoolExecutor(2) as pool:
        resultats = list(pool.map(essayer, ["CONFIRME", "REFUSE"]))
    assert resultats.count(None) == 1
    with db.connexion() as cx:
        assert cx.execute("SELECT statut FROM rendez_vous").fetchone()[0] in resultats
        assert len(lister(cx, 1)) == 2


def test_migration_et_reouverture():
    with db.connexion() as cx:
        cx.executescript("""
            DROP TABLE rendez_vous;
            CREATE TABLE rendez_vous(id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL
              REFERENCES utilisateur(id), creneau_id INTEGER NOT NULL REFERENCES creneau(id),
              statut TEXT DEFAULT 'CONFIRME' CHECK(statut IN ('CONFIRME','ANNULE')),
              cree_le TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
            CREATE UNIQUE INDEX un_rdv_actif_par_creneau ON rendez_vous(creneau_id)
              WHERE statut='CONFIRME';
            INSERT INTO rendez_vous VALUES(8,1,1,'ANNULE','2026-01-01'),(9,2,1,'CONFIRME','2026-01-02');
            INSERT INTO notification(utilisateur_id,message) VALUES(1,'Ancien message');
        """)
    db.initialiser()
    db.initialiser()
    with db.connexion() as cx:
        assert [tuple(r) for r in cx.execute("SELECT * FROM rendez_vous ORDER BY id")] == [
            (8,1,1,'ANNULE','2026-01-01'), (9,2,1,'CONFIRME','2026-01-02')]
        assert len(lister(cx, 1)) == 1 and not lister(cx, 2)
        numero = reserver(cx, 1, 2)
        decider(cx, 3, numero, 2, "REFUSE")
        assert len(lister(cx, 1)) == 3
        assert not cx.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.parametrize("role", [None, "patient"])
def test_page_interdite(role):
    app = AppTest.from_file(str(db.RACINE / "pages/demandes.py"))
    if role:
        app.session_state["utilisateur"] = {"id": 1, "role": role}
    app.run()
    assert app.error and not app.button and not app.exception


@pytest.mark.parametrize("bouton,etat", [("Accepter","Confirmé"), ("Refuser","Refusé")])
def test_page_medecin(bouton, etat):
    with db.connexion() as cx:
        reserver(cx, 1, 1)
    app = AppTest.from_file(str(db.RACINE / "app.py"), default_timeout=15)
    app.session_state["utilisateur"] = {"id": 3, "role": "medecin", "prenom": "Sam"}
    app.run().switch_page("pages/demandes.py").run()
    next(b for b in app.button if b.label == bouton).click().run()
    assert not app.exception and app.success
    assert historique(1)[0][0]["etat"] == etat


def test_compteur_patient():
    with db.connexion() as cx:
        decider(cx, 3, reserver(cx, 1, 1), 1, "REFUSE")
        annuler(cx, reserver(cx, 1, 2), 1)
        reserver(cx, 1, 3)
    app = AppTest.from_file(str(db.RACINE / "app.py"), default_timeout=15)
    app.session_state["utilisateur"] = {"id": 1, "role": "patient", "prenom": "Alice"}
    app.run().switch_page("pages/historique.py").run()
    assert not app.exception
    assert app.tabs[0].label == "À venir (1)"
    assert app.tabs[2].label.endswith("(2)")
