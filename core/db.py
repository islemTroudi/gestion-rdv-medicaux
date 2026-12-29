import sqlite3
from contextlib import contextmanager
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DB = RACINE / "data" / "rdv.db"


@contextmanager
def connexion():
    """with connexion() as cx: tout est validé à la fin, annulé en cas d'erreur."""
    DB.parent.mkdir(exist_ok=True)
    cx = sqlite3.connect(DB, timeout=10)
    cx.row_factory = sqlite3.Row
    cx.execute("PRAGMA foreign_keys = ON")
    try:
        with cx:
            yield cx
    finally:
        cx.close()


def _script(cx, fichier):
    # executescript validerait implicitement la migration avant sa fin.
    sql = ""
    for ligne in (RACINE / "core" / fichier).read_text(encoding="utf-8").splitlines(True):
        sql += ligne
        if sqlite3.complete_statement(sql):
            cx.execute(sql)
            sql = ""
    if sql.strip():
        raise ValueError(f"Instruction SQL incomplète dans {fichier}")


def initialiser():
    """Migration atomique de la base MediRendez 2f394fd, sans rejouer ses notifications."""
    with connexion() as cx:
        cx.execute("BEGIN IMMEDIATE")
        ancien = cx.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='rendez_vous'"
        ).fetchone()
        migrer = ancien is not None and "EN_ATTENTE" not in ancien[0]
        if migrer:
            colonnes = [r[1] for r in cx.execute("PRAGMA table_info(rendez_vous)")]
            if colonnes != ["id", "patient_id", "creneau_id", "statut", "cree_le"]:
                raise ValueError("Structure de rendez_vous inconnue. Migration interrompue.")
            cx.execute("ALTER TABLE rendez_vous RENAME TO rdv_avant_us14")
            cx.execute("DROP INDEX IF EXISTS un_rdv_actif_par_creneau")
        _script(cx, "schema.sql")
        if migrer:
            cx.execute("""INSERT INTO rendez_vous(id,patient_id,creneau_id,statut,cree_le)
                          SELECT id,patient_id,creneau_id,statut,cree_le FROM rdv_avant_us14""")
            cx.execute("DROP TABLE rdv_avant_us14")
            if cx.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Référence invalide. Migration annulée.")
        _script(cx, "notifications.sql")
