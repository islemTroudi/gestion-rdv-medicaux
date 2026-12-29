"""US09 - Créneaux libres d'un médecin (SCRUM-17)."""
import sqlite3
from datetime import datetime, timedelta

# Hypothèse : debut et fin au format 'AAAA-MM-JJ HH:MM' (à confirmer avec Islem).


def creneaux_libres(conn: sqlite3.Connection, medecin_id: int,
                    maintenant: datetime | None = None) -> list[dict]:
    """Créneaux futurs sans demande en attente ni rendez-vous confirmé, triés par date."""
    limite = (maintenant or datetime.now()).strftime("%Y-%m-%d %H:%M")
    lignes = conn.execute(
        """
        SELECT c.id, c.debut, c.fin FROM creneau c
        WHERE c.medecin_id = ? AND c.debut > ?
          AND NOT EXISTS (SELECT 1 FROM rendez_vous r
                          WHERE r.creneau_id = c.id AND r.statut IN ('EN_ATTENTE','CONFIRME'))
        ORDER BY c.debut
        """,
        (medecin_id, limite),
    ).fetchall()
    return [{"id": i, "debut": d, "fin": f} for i, d, f in lignes]


# --- US07 : gestion des créneaux par le médecin (SCRUM-15) ---
FORMAT = "%Y-%m-%d %H:%M"


def lister_creneaux(conn: sqlite3.Connection, medecin_id: int) -> list[dict]:
    """Créneaux futurs du médecin, avec l'indication 'reserve'."""
    lignes = conn.execute(
        """
        SELECT c.id, c.debut, c.fin,
               EXISTS (SELECT 1 FROM rendez_vous r
                       WHERE r.creneau_id = c.id AND r.statut IN ('EN_ATTENTE','CONFIRME'))
        FROM creneau c WHERE c.medecin_id = ? AND c.debut > ?
        ORDER BY c.debut
        """,
        (medecin_id, datetime.now().strftime(FORMAT)),
    ).fetchall()
    return [{"id": i, "debut": d, "fin": f, "reserve": bool(r)}
            for i, d, f, r in lignes]


def _verifier(conn, medecin_id, debut, fin, ignorer=None):
    if debut <= datetime.now():
        raise ValueError("Le créneau doit être dans le futur.")
    if fin <= debut:
        raise ValueError("La fin doit être après le début.")
    conflit = conn.execute(
        "SELECT 1 FROM creneau WHERE medecin_id = ? AND id IS NOT ? "
        "AND debut < ? AND fin > ?",
        (medecin_id, ignorer, fin.strftime(FORMAT), debut.strftime(FORMAT)),
    ).fetchone()
    if conflit:
        raise ValueError(f"Chevauchement le {debut:%d/%m/%Y à %H:%M}.")


def _verifier_modifiable(conn, medecin_id, creneau_id):
    if not conn.execute("SELECT 1 FROM creneau WHERE id = ? AND medecin_id = ?",
                        (creneau_id, medecin_id)).fetchone():
        raise ValueError("Créneau introuvable.")
    # Un rendez-vous, même annulé, fait partie de l'historique.
    if conn.execute("SELECT 1 FROM rendez_vous WHERE creneau_id = ?",
                    (creneau_id,)).fetchone():
        raise ValueError("Ce créneau est lié à un rendez-vous.")


def ajouter_creneaux(conn, medecin_id, debut, fin, semaines: int = 1) -> int:
    """Ajoute un créneau, répété chaque semaine. Tout ou rien."""
    if semaines < 1:
        raise ValueError("Il faut au moins une semaine.")
    with conn:
        for n in range(semaines):
            d, f = debut + timedelta(weeks=n), fin + timedelta(weeks=n)
            _verifier(conn, medecin_id, d, f)
            conn.execute(
                "INSERT INTO creneau (medecin_id, debut, fin) VALUES (?, ?, ?)",
                (medecin_id, d.strftime(FORMAT), f.strftime(FORMAT)))
    return semaines


def modifier_creneau(conn, medecin_id, creneau_id, debut, fin) -> None:
    with conn:
        _verifier_modifiable(conn, medecin_id, creneau_id)
        _verifier(conn, medecin_id, debut, fin, ignorer=creneau_id)
        conn.execute("UPDATE creneau SET debut = ?, fin = ? WHERE id = ?",
                     (debut.strftime(FORMAT), fin.strftime(FORMAT), creneau_id))


def supprimer_creneau(conn, medecin_id, creneau_id) -> None:
    with conn:
        _verifier_modifiable(conn, medecin_id, creneau_id)
        conn.execute("DELETE FROM creneau WHERE id = ?", (creneau_id,))
