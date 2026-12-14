-- Schéma de la base de données SQLite - SecureAccess Data

CREATE TABLE IF NOT EXISTS Utilisateurs (
    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    prenom TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Badges (
    id_badge INTEGER PRIMARY KEY AUTOINCREMENT,
    uid_rfid TEXT UNIQUE NOT NULL,
    id_utilisateur INTEGER NOT NULL,
    statut TEXT DEFAULT 'ACTIF',
    FOREIGN KEY (id_utilisateur) REFERENCES Utilisateurs(id_utilisateur)
);

CREATE TABLE IF NOT EXISTS Logs_Acces (
    id_log INTEGER PRIMARY KEY AUTOINCREMENT,
    uid_rfid TEXT NOT NULL,
    date_heure TEXT NOT NULL,
    resultat TEXT NOT NULL,
    details TEXT
);
