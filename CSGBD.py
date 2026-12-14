import sqlite3
from datetime import datetime


class CSGBD:
    def __init__(self, db_path="secureaccess.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        """Ouvre une connexion à la base de données SQLite."""
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Crée les tables nécessaires si la base de données n'existe pas encore."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Utilisateurs (
                    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT NOT NULL,
                    prenom TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Badges (
                    id_badge INTEGER PRIMARY KEY AUTOINCREMENT,
                    uid_rfid TEXT UNIQUE NOT NULL,
                    id_utilisateur INTEGER NOT NULL,
                    statut TEXT DEFAULT 'ACTIF',
                    FOREIGN KEY (id_utilisateur) REFERENCES Utilisateurs(id_utilisateur)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Logs_Acces (
                    id_log INTEGER PRIMARY KEY AUTOINCREMENT,
                    uid_rfid TEXT NOT NULL,
                    date_heure TEXT NOT NULL,
                    resultat TEXT NOT NULL,
                    details TEXT
                )
            """)
            conn.commit()

    def verifier_droits(self, uid):
        """
        Vérifie si l'UID est enregistré et actif dans la base de données.
        Retourne un tuple : (autorise: bool, nom_complet: str ou None, statut: str).
        """
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT u.nom, u.prenom, b.statut
                FROM Badges b
                JOIN Utilisateurs u ON b.id_utilisateur = u.id_utilisateur
                WHERE b.uid_rfid = ?
            """, (uid,))
            row = cursor.fetchone()
            if not row:
                return False, None, "INCONNU"
            nom, prenom, statut = row
            if statut == "ACTIF":
                return True, f"{prenom} {nom}", statut
            return False, f"{prenom} {nom}", statut

    def enregistrer_log(self, uid, resultat, details=""):
        """Enregistre une tentative d'accès horodatée dans l'historique."""
        date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Logs_Acces (uid_rfid, date_heure, resultat, details)
                VALUES (?, ?, ?, ?)
            """, (uid, date_heure, resultat, details))
            conn.commit()

    def ajouter_badge(self, uid, nom, prenom):
        """Ajoute un utilisateur et associe son badge RFID avec le statut ACTIF."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Utilisateurs (nom, prenom) VALUES (?, ?)", (nom, prenom))
            id_user = cursor.lastrowid
            cursor.execute("""
                INSERT OR REPLACE INTO Badges (uid_rfid, id_utilisateur, statut)
                VALUES (?, ?, 'ACTIF')
            """, (uid, id_user))
            conn.commit()

    def revoquer_badge(self, uid):
        """Passe le statut d'un badge à REVOQUE."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE Badges SET statut = 'REVOQUE' WHERE uid_rfid = ?", (uid,))
            conn.commit()
            return cursor.rowcount > 0

    def consulter_logs(self, limite=15):
        """Récupère les derniers événements enregistrés dans la table Logs_Acces."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT date_heure, uid_rfid, resultat, details
                FROM Logs_Acces
                ORDER BY id_log DESC
                LIMIT ?
            """, (limite,))
            return cursor.fetchall()
