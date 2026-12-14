import time
import serial


class CRFID:
    def __init__(self, port="/dev/serial0", baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.tag_id = ""
        self.dernier_uid = None
        self.dernier_temps = 0

        try:
            # Ouverture de la liaison UART (9600 bauds, 8N1) comme dans le code du professeur
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=0.05
            )
            self.ser.reset_input_buffer()
        except serial.SerialException as e:
            raise RuntimeError(
                f"Erreur : Impossible d'ouvrir {self.port}. "
                f"Vérifiez raspi-config ou les permissions ({e})."
            )

    def demande_UID(self, delai_anti_rebond=2.0):
        """
        Lit l'UID du badge RFID 125 kHz via le port série UART sans bloquer le programme.
        Retourne l'UID sous forme de chaîne de caractères, ou None si aucune nouvelle lecture.
        """
        while self.ser.in_waiting > 0:
            donnee = self.ser.read(1)
            if not donnee:
                break

            octet = donnee[0]

            # Ignore le caractère de début STX (0x02) et les retours à la ligne (\r, \n)
            if octet in (0x02, 0x0D, 0x0A):
                continue

            # Fin de trame ETX (0x03)
            if octet == 0x03:
                if self.tag_id:
                    uid = self.tag_id
                    self.tag_id = ""
                    self.ser.reset_input_buffer()
                    return self._valider_anti_rebond(uid, delai_anti_rebond)
                continue

            # Ajoute uniquement les caractères ASCII lisibles
            if 32 <= octet <= 126:
                self.tag_id += chr(octet)

            # Sécurité si le lecteur envoie directement 12 caractères sans ETX (0x03)
            if len(self.tag_id) == 12:
                uid = self.tag_id
                self.tag_id = ""
                time.sleep(0.3)
                self.ser.reset_input_buffer()
                return self._valider_anti_rebond(uid, delai_anti_rebond)

        return None

    def _valider_anti_rebond(self, uid, delai_anti_rebond):
        """Évite les lectures multiples immédiates si le badge reste devant le lecteur."""
        maintenant = time.time()
        if uid == self.dernier_uid and (maintenant - self.dernier_temps) < delai_anti_rebond:
            return None
        self.dernier_uid = uid
        self.dernier_temps = maintenant
        return uid

    def nettoyer(self):
        """Ferme proprement le port série à la sortie du programme."""
        if hasattr(self, "ser") and self.ser.is_open:
            self.ser.close()
