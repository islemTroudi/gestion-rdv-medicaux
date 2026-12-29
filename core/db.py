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


def initialiser():
    with connexion() as cx:
        for fichier in ("schema.sql", "notifications.sql"):
            cx.executescript((RACINE / "core" / fichier).read_text(encoding="utf-8"))
