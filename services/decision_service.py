"""US14 • Seul le médecin du créneau peut répondre à la demande affichée."""
from datetime import datetime


def demandes(cx, medecin_id):
    lignes = cx.execute("""
        SELECT r.id, r.creneau_id, c.debut, c.fin, p.nom, p.prenom
        FROM rendez_vous r JOIN creneau c ON c.id=r.creneau_id
        JOIN utilisateur p ON p.id=r.patient_id
        JOIN utilisateur m ON m.id=c.medecin_id
        WHERE c.medecin_id=? AND m.role='medecin' AND m.actif=1
          AND r.statut='EN_ATTENTE' AND c.debut>?
        ORDER BY c.debut, r.id
    """, (medecin_id, datetime.now().isoformat(" ", "minutes")))
    return [dict(ligne) for ligne in lignes]


def decider(cx, medecin_id, rdv_id, creneau_id, decision):
    if decision not in ("CONFIRME", "REFUSE"):
        raise ValueError("Décision invalide.")
    if not cx.in_transaction:
        cx.execute("BEGIN IMMEDIATE")
    resultat = cx.execute("""
        UPDATE rendez_vous SET statut=?
        WHERE id=? AND creneau_id=? AND statut='EN_ATTENTE'
          AND EXISTS (
            SELECT 1 FROM creneau c JOIN utilisateur m ON m.id=c.medecin_id
            WHERE c.id=rendez_vous.creneau_id AND c.medecin_id=?
              AND m.role='medecin' AND m.actif=1 AND c.debut>?
          )
    """, (decision, rdv_id, creneau_id, medecin_id, datetime.now().isoformat(" ", "minutes")))
    if resultat.rowcount != 1:
        raise ValueError("Cette demande a changé ou n’est plus disponible. Actualisez la liste.")
