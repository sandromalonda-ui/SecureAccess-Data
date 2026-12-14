# SecureAccess Data

Système de contrôle d'accès sécurisé par badge RFID 125 kHz sur Raspberry Pi avec base de données SQLite, interface en ligne de commande et tableau de bord web Flask en temps réel.

## Architecture des fichiers
- `CRFID.py` : Driver de lecture RFID 125 kHz en liaison série UART (`/dev/serial0`, 9600 bauds, trames STX/ETX et anti-rebond).
- `CSGBD.py` : Gestionnaire de la base de données SQLite (`secureaccess.db`) pour la vérification des droits et la journalisation.
- `main.py` : Programme principal (`Csystem`) avec menu d'administration en terminal.
- `web.py` : Serveur web Flask (`CIHM_Web`) pour la supervision en temps réel, la gestion des badges et l'ouverture à distance simulée.
- `CRLY88.py` : Structure prévue pour l'intégration matérielle de la carte relais RLY88 (simulée dans le prototype).
- `schema.sql` : Script SQL de création des tables (`Utilisateurs`, `Badges`, `Logs_Acces`).

## Prérequis matériels et configuration Raspberry Pi
Activer l'interface série matérielle et désactiver la console série avec `sudo raspi-config` (Interface Options -> Serial Port -> Login shell: No / Serial hardware: Yes).

## Installation

    git clone <URL_DU_DEPOT>
    cd SecureAccess-Data
    python3 -m venv venv --system-site-packages
    source venv/bin/activate
    pip install -r requirements.txt

## Utilisation
Lancer les deux programmes dans deux terminaux séparés :

1. Contrôle d'accès et administration terminal :

    source venv/bin/activate
    python3 main.py

2. Interface web de supervision :

    source venv/bin/activate
    python3 web.py

Ouvrir ensuite dans un navigateur : `http://<IP_RASPBERRY>:5000` (ou `http://Serrure.local:5000`).
