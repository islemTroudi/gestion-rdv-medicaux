"""US15 - notifications et rappels (l'e-mail est simulé)."""
from datetime import datetime, timedelta


def rappels_actifs(cx, uid):
    ligne = cx.execute("SELECT actif FROM preference_rappel WHERE utilisateur_id=?", (uid,)).fetchone()
    return ligne is None or bool(ligne["actif"])


def regler_rappels(cx, uid, actif):
    cx.execute("INSERT OR REPLACE INTO preference_rappel VALUES(?,?)", (uid, int(actif)))


def creer_rappels(cx, uid, maintenant=None):
    """Un rappel par rendez-vous confirmé dans les 24 h, créé une seule fois."""
    if not rappels_actifs(cx, uid):
        return
    debut = maintenant or datetime.now()
    cx.execute("""INSERT OR IGNORE INTO notification(utilisateur_id,message,cle)
        SELECT r.patient_id, 'Rappel : rendez-vous le '||strftime('%d/%m/%Y à %H:%M',c.debut),
               'rappel-'||r.id||'-'||c.id
        FROM rendez_vous r JOIN creneau c ON c.id=r.creneau_id
        WHERE r.patient_id=? AND r.statut='CONFIRME' AND c.debut>? AND c.debut<=?""",
               (uid, debut.isoformat(" ", "minutes"),
                (debut + timedelta(hours=24)).isoformat(" ", "minutes")))


def lister(cx, uid):
    return [dict(n) for n in cx.execute(
        "SELECT * FROM notification WHERE utilisateur_id=? ORDER BY id DESC", (uid,))]


def nombre_non_lues(cx, uid):
    return cx.execute("SELECT COUNT(*) FROM notification WHERE utilisateur_id=? AND lue=0", (uid,)).fetchone()[0]


def tout_marquer_lu(cx, uid):
    cx.execute("UPDATE notification SET lue=1 WHERE utilisateur_id=?", (uid,))
