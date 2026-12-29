CREATE TABLE IF NOT EXISTS utilisateur(
  id INTEGER PRIMARY KEY, nom TEXT NOT NULL, prenom TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE COLLATE NOCASE, telephone TEXT NOT NULL, adresse TEXT,
  mdp_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('patient','medecin','admin')),
  actif INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS specialite(id INTEGER PRIMARY KEY, nom TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS medecin(
  utilisateur_id INTEGER PRIMARY KEY REFERENCES utilisateur(id),
  specialite_id INTEGER NOT NULL REFERENCES specialite(id), cabinet TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS creneau(
  id INTEGER PRIMARY KEY, medecin_id INTEGER NOT NULL REFERENCES medecin(utilisateur_id),
  debut TEXT NOT NULL, fin TEXT NOT NULL, UNIQUE(medecin_id, debut), CHECK(fin > debut));
CREATE TABLE IF NOT EXISTS rendez_vous(
  id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES utilisateur(id),
  creneau_id INTEGER NOT NULL REFERENCES creneau(id),
  statut TEXT NOT NULL DEFAULT 'EN_ATTENTE' CHECK(statut IN ('EN_ATTENTE','CONFIRME','REFUSE','ANNULE')),
  cree_le TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS jeton_reinitialisation(
  empreinte TEXT PRIMARY KEY,
  utilisateur_id INTEGER NOT NULL REFERENCES utilisateur(id),
  expire_le REAL NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS un_rdv_actif_par_creneau
  ON rendez_vous(creneau_id) WHERE statut IN ('EN_ATTENTE','CONFIRME');
