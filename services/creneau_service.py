"""US09 - Créneaux libres d'un médecin (SCRUM-17)."""
import sqlite3
from datetime import datetime

# Hypothèse : debut et fin au format 'AAAA-MM-JJ HH:MM' (à confirmer avec Islem).


def creneaux_libres(conn: sqlite3.Connection, medecin_id: int,
                    maintenant: datetime | None = None) -> list[dict]:
    """Créneaux futurs sans rendez-vous confirmé, triés par date."""
    limite = (maintenant or datetime.now()).strftime("%Y-%m-%d %H:%M")
    lignes = conn.execute(
        """
        SELECT c.id, c.debut, c.fin FROM creneau c
        WHERE c.medecin_id = ? AND c.debut > ?
          AND NOT EXISTS (SELECT 1 FROM rendez_vous r
                          WHERE r.creneau_id = c.id AND r.statut = 'CONFIRME')
        ORDER BY c.debut
        """,
        (medecin_id, limite),
    ).fetchall()
    return [{"id": i, "debut": d, "fin": f} for i, d, f in lignes]