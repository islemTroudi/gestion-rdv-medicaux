"""US05 - Liste et fiche des médecins (SCRUM-13)."""
import sqlite3

# Hypothèse : role = 'medecin' pour les médecins (à confirmer avec Islem).
_REQUETE = """
SELECT u.id, u.nom, u.prenom, u.email, u.telephone,
       s.nom AS specialite, m.cabinet
FROM medecin m
JOIN utilisateur u ON u.id = m.utilisateur_id
JOIN specialite s ON s.id = m.specialite_id
WHERE u.actif = 1 AND u.role = 'medecin'
"""


def _lignes(conn: sqlite3.Connection, sql: str, params=()) -> list[dict]:
    curseur = conn.execute(sql, params)
    colonnes = [c[0] for c in curseur.description]
    return [dict(zip(colonnes, ligne)) for ligne in curseur.fetchall()]


def lister_medecins(conn: sqlite3.Connection) -> list[dict]:
    """Médecins actifs, triés par nom puis prénom."""
    return _lignes(conn, _REQUETE + " ORDER BY u.nom, u.prenom")


def get_medecin(conn: sqlite3.Connection, medecin_id: int) -> dict | None:
    """Fiche d'un médecin actif, ou None s'il est introuvable."""
    resultat = _lignes(conn, _REQUETE + " AND u.id = ?", (medecin_id,))
    return resultat[0] if resultat else None