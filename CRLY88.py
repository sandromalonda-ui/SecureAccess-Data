class CRLY88:
    """
    Classe prévue pour le pilotage matériel de la carte relais RLY88 (liaison RS485).
    Dans le prototype actuel, les actions sont simulées logiciellement dans main.py et web.py.
    """

    def __init__(self, port="/dev/ttyUSB0"):
        self.port = port

    def alimenter_gache(self, duree=3):
        """Simule l'ouverture de la gâche électrique 12V."""
        print(f"[SIMULATION RLY88] Gâche électrique alimentée pendant {duree}s.")

    def allumer_voyant(self, etat="VERT"):
        """Simule l'activation du voyant d'état et du buzzer."""
        print(f"[SIMULATION RLY88] Voyant activé : {etat}.")
