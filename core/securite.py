import bcrypt


def hacher(mdp: str) -> str:
    return bcrypt.hashpw(mdp.encode(), bcrypt.gensalt()).decode()


def verifier(mdp: str, empreinte: str) -> bool:
    return bcrypt.checkpw(mdp.encode(), empreinte.encode())
