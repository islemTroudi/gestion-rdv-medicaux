"""US04 - Réinitialisation du mot de passe (SCRUM-12)."""
import hashlib
import secrets
import time

from core.securite import hacher

DUREE = 24 * 3600  # le lien expire après 24 heures


def _empreinte(jeton):
    return hashlib.sha256(jeton.encode()).hexdigest()


def demander(cx, email, maintenant=None):
    """Jeton à mettre dans le lien, ou None si aucun compte actif."""
    ligne = cx.execute("SELECT id FROM utilisateur WHERE email = ? AND actif = 1",
                       (email.strip().lower(),)).fetchone()
    if ligne is None:
        return None
    jeton = secrets.token_urlsafe(32)
    # Une nouvelle demande annule les liens précédents.
    cx.execute("DELETE FROM jeton_reinitialisation WHERE utilisateur_id = ?", (ligne[0],))
    cx.execute("INSERT INTO jeton_reinitialisation VALUES (?, ?, ?)",
               (_empreinte(jeton), ligne[0], (maintenant or time.time()) + DUREE))
    return jeton


def reinitialiser(cx, jeton, mdp, maintenant=None):
    """Change le mot de passe ; le lien ne sert qu'une fois."""
    ligne = cx.execute(
        "SELECT utilisateur_id FROM jeton_reinitialisation "
        "WHERE empreinte = ? AND expire_le > ?",
        (_empreinte(jeton), maintenant or time.time())).fetchone()
    if ligne is None:
        raise ValueError("Lien invalide ou expiré. Faites une nouvelle demande.")
    # Mêmes règles qu'à l'inscription.
    if len(mdp) < 8:
        raise ValueError("Le mot de passe doit contenir au moins 8 caractères.")
    if len(mdp.encode()) > 72:
        raise ValueError("Le mot de passe est trop long.")
    cx.execute("UPDATE utilisateur SET mdp_hash = ? WHERE id = ?", (hacher(mdp), ligne[0]))
    cx.execute("DELETE FROM jeton_reinitialisation WHERE utilisateur_id = ?", (ligne[0],))
def lien_valide(cx, jeton):
    return cx.execute(
        "SELECT 1 FROM jeton_reinitialisation WHERE empreinte = ? AND expire_le > ?",
        (_empreinte(jeton), time.time())).fetchone() is not None