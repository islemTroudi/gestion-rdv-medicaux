CREATE TABLE IF NOT EXISTS notification(
  id INTEGER PRIMARY KEY, utilisateur_id INTEGER NOT NULL REFERENCES utilisateur(id),
  message TEXT NOT NULL, cle TEXT UNIQUE, lue INTEGER NOT NULL DEFAULT 0,
  cree_le TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS preference_rappel(
  utilisateur_id INTEGER PRIMARY KEY REFERENCES utilisateur(id), actif INTEGER NOT NULL);

CREATE TRIGGER IF NOT EXISTS notif_reservation AFTER INSERT ON rendez_vous WHEN NEW.statut='CONFIRME' BEGIN
  INSERT INTO notification(utilisateur_id,message)
  SELECT NEW.patient_id,'Rendez-vous confirmé le '||strftime('%d/%m/%Y à %H:%M',debut) FROM creneau WHERE id=NEW.creneau_id;
  INSERT INTO notification(utilisateur_id,message)
  SELECT medecin_id,'Nouveau rendez-vous le '||strftime('%d/%m/%Y à %H:%M',debut) FROM creneau WHERE id=NEW.creneau_id;
END;
CREATE TRIGGER IF NOT EXISTS notif_annulation AFTER UPDATE OF statut ON rendez_vous
WHEN NEW.statut='ANNULE' AND OLD.statut<>'ANNULE' BEGIN
  INSERT INTO notification(utilisateur_id,message)
  SELECT u,'Rendez-vous du '||strftime('%d/%m/%Y à %H:%M',debut)||' annulé'
  FROM (SELECT NEW.patient_id AS u, debut FROM creneau WHERE id=NEW.creneau_id
        UNION ALL SELECT medecin_id, debut FROM creneau WHERE id=NEW.creneau_id);
END;
CREATE TRIGGER IF NOT EXISTS notif_modification AFTER UPDATE OF creneau_id ON rendez_vous
WHEN NEW.creneau_id<>OLD.creneau_id BEGIN
  INSERT INTO notification(utilisateur_id,message)
  SELECT u,'Nouvel horaire à valider le '||strftime('%d/%m/%Y à %H:%M',debut)
  FROM (SELECT NEW.patient_id AS u, debut FROM creneau WHERE id=NEW.creneau_id
        UNION ALL SELECT medecin_id, debut FROM creneau WHERE id=NEW.creneau_id);
END;

CREATE TRIGGER IF NOT EXISTS notif_demande AFTER INSERT ON rendez_vous
WHEN NEW.statut='EN_ATTENTE' BEGIN
  INSERT INTO notification(utilisateur_id,message)
  SELECT medecin_id,'Nouvelle demande pour le '||strftime('%d/%m/%Y à %H:%M',debut)
  FROM creneau WHERE id=NEW.creneau_id;
  INSERT INTO notification(utilisateur_id,message)
  SELECT NEW.patient_id,'Demande envoyée pour le '||strftime('%d/%m/%Y à %H:%M',debut)
  FROM creneau WHERE id=NEW.creneau_id;
END;

CREATE TRIGGER IF NOT EXISTS notif_decision AFTER UPDATE OF statut ON rendez_vous
WHEN OLD.statut='EN_ATTENTE' AND NEW.statut IN ('CONFIRME','REFUSE') BEGIN
  INSERT INTO notification(utilisateur_id,message)
  SELECT NEW.patient_id,
         CASE NEW.statut WHEN 'CONFIRME' THEN 'Rendez-vous confirmé pour le '
                         ELSE 'Demande refusée pour le ' END
         ||strftime('%d/%m/%Y à %H:%M',debut)
  FROM creneau WHERE id=NEW.creneau_id;
END;
