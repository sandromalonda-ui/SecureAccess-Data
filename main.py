import time
from CRFID import CRFID
from CSGBD import CSGBD


class Csystem:
    def __init__(self):
        self.rfid = CRFID()
        self.bdd = CSGBD()

    def mode_controle_acces(self):
        """Boucle principale de contrôle d'accès par badge RFID."""
        print("\n=== MODE CONTRÔLE D'ACCÈS ACTIF (Ctrl+C pour revenir au menu) ===")
        print("Présentez un badge sur le lecteur RFID...")
        try:
            while True:
                uid = self.rfid.demande_UID()
                if uid:
                    autorise, utilisateur, statut = self.bdd.verifier_droits(uid)
                    if autorise:
                        print(f"[AUTORISÉ] Badge: {uid} | Utilisateur: {utilisateur} -> Gâche simulée OUVERTE (3s)")
                        self.bdd.enregistrer_log(uid, "AUTORISE", f"Accès accordé à {utilisateur}")
                    else:
                        raison = "Badge inconnu" if statut == "INCONNU" else f"Badge {statut} ({utilisateur})"
                        print(f"[REFUSÉ]   Badge: {uid} | Raison: {raison} -> Alerte sonore/visuelle")
                        self.bdd.enregistrer_log(uid, "REFUSE", raison)
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nRetour au menu principal.")

    def mode_ajout_badge(self):
        """Permet d'enregistrer un nouvel utilisateur et d'associer son badge via le lecteur."""
        print("\n=== ENREGISTRER UN NOUVEAU BADGE ===")
        nom = input("Nom de l'utilisateur : ").strip()
        prenom = input("Prénom de l'utilisateur : ").strip()
        print("Passez le badge sur le lecteur RFID maintenant...")
        while True:
            uid = self.rfid.demande_UID(delai_anti_rebond=0.5)
            if uid:
                self.bdd.ajouter_badge(uid, nom, prenom)
                print(f"Succès ! Badge {uid} associé à {prenom} {nom} (ACTIF).")
                break
            time.sleep(0.1)

    def mode_revoquer_badge(self):
        """Permet de révoquer un badge existant en le présentant au lecteur."""
        print("\n=== RÉVOQUER UN BADGE ===")
        print("Passez le badge à révoquer sur le lecteur...")
        while True:
            uid = self.rfid.demande_UID(delai_anti_rebond=0.5)
            if uid:
                ok = self.bdd.revoquer_badge(uid)
                if ok:
                    print(f"Badge {uid} révoqué avec succès.")
                else:
                    print(f"Badge {uid} introuvable dans la base.")
                break
            time.sleep(0.1)

    def afficher_logs(self):
        """Affiche les derniers passages enregistrés en base de données."""
        print("\n=== DERNIERS LOGS D'ACCÈS ===")
        logs = self.bdd.consulter_logs()
        if not logs:
            print("Aucun passage enregistré.")
        for date_h, uid, res, det in logs:
            print(f"{date_h} | UID: {uid:<15} | {res:<8} | {det}")

    def menu(self):
        """Affiche le menu interactif en ligne de commande."""
        try:
            while True:
                print("\n--- SecureAccess Data (Prototype Lecteur RFID) ---")
                print("1. Lancer le contrôle d'accès (Lecture RFID + BDD)")
                print("2. Ajouter un utilisateur / badge (via lecteur)")
                print("3. Révoquer un badge (via lecteur)")
                print("4. Consulter les logs (Historique SQL)")
                print("0. Quitter")
                choix = input("Votre choix : ").strip()

                if choix == "1":
                    self.mode_controle_acces()
                elif choix == "2":
                    self.mode_ajout_badge()
                elif choix == "3":
                    self.mode_revoquer_badge()
                elif choix == "4":
                    self.afficher_logs()
                elif choix == "0":
                    break
                else:
                    print("Choix invalide, veuillez réessayer.")
        finally:
            self.rfid.nettoyer()


if __name__ == "__main__":
    app = Csystem()
    app.menu()
