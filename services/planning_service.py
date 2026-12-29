from datetime import timedelta


def periode(jour, vue):
    if vue == "Semaine":
        debut = jour - timedelta(days=jour.weekday())  # lundi
        return debut, debut + timedelta(days=7)
    return jour, jour + timedelta(days=1)


def planning(cx, medecin_id, jour, vue="Jour"):
    debut, fin = periode(jour, vue)
    lignes = cx.execute(
        "SELECT c.debut, u.prenom, u.nom, r.statut FROM rendez_vous r "
        "JOIN creneau c ON c.id = r.creneau_id "
        "JOIN utilisateur u ON u.id = r.patient_id "
        "WHERE c.medecin_id = ? AND c.debut >= ? AND c.debut < ? "
        "ORDER BY c.debut",
        (medecin_id, debut.isoformat(), fin.isoformat()),
    ).fetchall()
    return [{"debut": l[0], "patient": f"{l[1]} {l[2]}", "statut": l[3]}
            for l in lignes]