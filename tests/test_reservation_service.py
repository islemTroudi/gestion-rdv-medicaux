"""US10 - Tests de réservation (SCRUM-18)."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from core import db
from services.reservation_service import (
    ErreurReservation,
    recapitulatif,
    reserver
)


@pytest.fixture(autouse=True)
def base(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", tmp_path / "test.db")
    db.initialiser()

    with db.connexion() as cx:
        cx.executemany("""
            INSERT INTO utilisateur(
                id, nom, prenom, email, telephone,
                mdp_hash, role, actif
            )
            VALUES (?, 'Test', ?, ?, '00000000', 'test', ?, ?)
        """, [
            (1, "Alice", "a@example.org", "patient", 1),
            (2, "Bilel", "b@example.org", "patient", 1),
            (3, "Sami", "s@example.org", "medecin", 1),
            (4, "Inactif", "i@example.org", "patient", 0)
        ])

        cx.execute("""
            INSERT INTO specialite VALUES (1, 'Cardiologie')
        """)

        cx.execute("""
            INSERT INTO medecin VALUES (3, 1, 'Cabinet Test')
        """)

        cx.execute("""
            INSERT INTO creneau VALUES
            (10, 3, '2099-01-02 10:00', '2099-01-02 10:30'),
            (11, 3, '2000-01-02 10:00', '2000-01-02 10:30')
        """)


def en_attente():
    with db.connexion() as cx:
        return [
            tuple(r) for r in cx.execute("""
                SELECT id, patient_id, creneau_id
                FROM rendez_vous
                WHERE statut = 'EN_ATTENTE'
            """)
        ]


def test_creation_en_attente():
    details = recapitulatif(10)

    assert details["specialite"] == "Cardiologie"

    with db.connexion() as cx:
        numero = reserver(cx, 1, 10, attendu=details)

    assert en_attente() == [(numero, 1, 10)]


@pytest.mark.parametrize("patient", [None, 3, 4, 99])
def test_patient_invalide(patient):
    with pytest.raises(ErreurReservation, match="patient actif"):
        with db.connexion() as cx:
            reserver(cx, patient, 10)

    assert not en_attente()


@pytest.mark.parametrize("cid", [None, 11, 99])
def test_creneau_invalide(cid):
    with pytest.raises(ErreurReservation):
        with db.connexion() as cx:
            reserver(cx, 1, cid)

    assert not en_attente()


def test_horaire_modifie():
    details = recapitulatif(10)

    with db.connexion() as cx:
        cx.execute("""
            UPDATE creneau
            SET fin = '2099-01-02 10:45'
            WHERE id = 10
        """)

    with pytest.raises(ErreurReservation, match="changé"):
        with db.connexion() as cx:
            reserver(cx, 1, 10, attendu=details)

    assert not en_attente()


def test_annulation_libere_le_creneau():
    with db.connexion() as cx:
        premier = reserver(cx, 1, 10)

    with pytest.raises(ErreurReservation, match="déjà réservé"):
        with db.connexion() as cx:
            reserver(cx, 2, 10)

    with db.connexion() as cx:
        cx.execute("""
            UPDATE rendez_vous
            SET statut = 'ANNULE'
            WHERE id = ?
        """, (premier,))

    with db.connexion() as cx:
        second = reserver(cx, 2, 10)

    assert second != premier
    assert en_attente() == [(second, 2, 10)]


def test_deux_reservations_concurrentes():
    depart = Barrier(2, timeout=5)

    def tentative(patient):
        details = recapitulatif(10)
        depart.wait()

        try:
            with db.connexion() as cx:
                numero = reserver(
                    cx, patient, 10, attendu=details
                )
                return numero, patient, 10

        except ErreurReservation as erreur:
            assert "déjà réservé" in str(erreur)
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        resultats = list(pool.map(tentative, [1, 2]))

    assert resultats.count(None) == 1
    assert en_attente() == [
        r for r in resultats if r is not None
    ]


def test_transaction_existante():
    with db.connexion() as cx:
        cx.execute("BEGIN")
        reserver(cx, 1, 10)
        cx.rollback()

    assert not en_attente()
