import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, jsonify
from CSGBD import CSGBD

app = Flask(__name__)
DB_PATH = "secureaccess.db"
bdd = CSGBD(DB_PATH)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SecureAccess Data - Administration</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 24px; background: #f0f2f5; color: #222; }
        .container { max-width: 1100px; margin: 0 auto; }
        header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 10px; }
        h1 { color: #1b365d; margin: 0; font-size: 26px; }
        .live-badge { background: #28a745; color: white; padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: bold; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .stat-box { background: white; padding: 16px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.08); text-align: center; }
        .stat-num { font-size: 28px; font-weight: bold; color: #1b365d; }
        .stat-label { font-size: 13px; color: #666; margin-top: 4px; }
        .card { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.08); }
        h2 { margin-top: 0; font-size: 18px; color: #1b365d; border-bottom: 2px solid #f0f2f5; padding-bottom: 8px; }
        .live-event { padding: 14px; border-radius: 6px; font-weight: bold; border-left: 6px solid #6c757d; background: #f8f9fa; margin-bottom: 15px; }
        .live-ok { background: #d4edda; color: #155724; border-left-color: #28a745; }
        .live-ko { background: #f8d7da; color: #721c24; border-left-color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14px; }
        th, td { border-bottom: 1px solid #e5e7eb; padding: 10px 8px; text-align: left; }
        th { background: #1b365d; color: white; }
        .btn { padding: 7px 12px; border: none; border-radius: 4px; cursor: pointer; color: white; text-decoration: none; font-size: 13px; display: inline-block; }
        .btn-green { background: #28a745; }
        .btn-red { background: #dc3545; }
        .btn-gray { background: #6c757d; }
        .btn-blue { background: #007bff; }
        .badge-actif { color: #28a745; font-weight: bold; }
        .badge-revoque { color: #dc3545; font-weight: bold; }
        .msg { padding: 12px; background: #d1ecf1; color: #0c5460; border-radius: 6px; margin-bottom: 15px; }
        form.inline { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
        input { padding: 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; }
        .tag-ok { background: #d4edda; color: #155724; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
        .tag-ko { background: #f8d7da; color: #721c24; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
        .tag-web { background: #cce5ff; color: #004085; padding: 3px 8px; border-radius: 4px; font-weight: bold; }
    </style>
</head>
<body>
<div class="container">
    <header>
        <h1>SecureAccess Data — Administration</h1>
        <span class="live-badge">● Supervision temps réel</span>
    </header>

    {% if message %}
        <div class="msg">{{ message }}</div>
    {% endif %}

    <div class="stats">
        <div class="stat-box"><div class="stat-num" id="stat-actifs">-</div><div class="stat-label">Badges Actifs</div></div>
        <div class="stat-box"><div class="stat-num" id="stat-total-badges">-</div><div class="stat-label">Total Badges</div></div>
        <div class="stat-box"><div class="stat-num" id="stat-total-logs">-</div><div class="stat-label">Passages Enregistrés</div></div>
        <div class="stat-box"><div class="stat-num" id="stat-refus" style="color:#dc3545;">-</div><div class="stat-label">Accès Refusés</div></div>
    </div>

    <div class="card">
        <h2>Supervision en temps réel &amp; Commande</h2>
        <div id="dernier-event" class="live-event">En attente de passage d'un badge...</div>
        <form method="POST" action="/ouvrir">
            <button type="submit" class="btn btn-blue">Ouvrir la porte à distance</button>
        </form>
    </div>

    <div class="card">
        <h2>Ajouter un badge manuellement</h2>
        <form method="POST" action="/ajouter" class="inline">
            <input type="text" name="uid" placeholder="UID du badge" required>
            <input type="text" name="nom" placeholder="Nom" required>
            <input type="text" name="prenom" placeholder="Prénom" required>
            <button type="submit" class="btn btn-green">Ajouter</button>
        </form>
    </div>

    <div class="card">
        <h2>Gestion des badges enregistrés</h2>
        <table>
            <thead><tr><th>UID</th><th>Utilisateur</th><th>Statut</th><th>Actions</th></tr></thead>
            <tbody>
                {% for uid, nom, prenom, statut in badges %}
                <tr>
                    <td><code>{{ uid }}</code></td>
                    <td>{{ prenom }} {{ nom }}</td>
                    <td class="{{ 'badge-actif' if statut == 'ACTIF' else 'badge-revoque' }}">{{ statut }}</td>
                    <td>
                        {% if statut == 'ACTIF' %}
                            <a href="/statut/{{ uid }}/REVOQUE" class="btn btn-red">Révoquer</a>
                        {% else %}
                            <a href="/statut/{{ uid }}/ACTIF" class="btn btn-green">Activer</a>
                        {% endif %}
                        <a href="/supprimer/{{ uid }}" class="btn btn-gray" onclick="return confirm('Supprimer ce badge ?');">Supprimer</a>
                    </td>
                </tr>
                {% else %}
                <tr><td colspan="4">Aucun badge enregistré pour le moment.</td></tr>
                {% endfor %}
            </tbody>
        </table>
    </div>

    <div class="card">
        <h2>Historique des accès (Logs SQL en temps réel)</h2>
        <table>
            <thead><tr><th>Date / Heure</th><th>UID</th><th>Résultat</th><th>Détails</th></tr></thead>
            <tbody id="logs-body"><tr><td colspan="4">Chargement...</td></tr></tbody>
        </table>
    </div>
</div>

<script>
    function escapeHtml(text) {
        if (!text) return "";
        return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }

    async function chargerSupervision() {
        try {
            const resp = await fetch("/api/supervision");
            const data = await resp.json();

            document.getElementById("stat-actifs").textContent = data.stats.badges_actifs;
            document.getElementById("stat-total-badges").textContent = data.stats.total_badges;
            document.getElementById("stat-total-logs").textContent = data.stats.total_logs;
            document.getElementById("stat-refus").textContent = data.stats.acces_refuses;

            const eventBox = document.getElementById("dernier-event");
            if (data.dernier_log) {
                const l = data.dernier_log;
                eventBox.textContent = `Dernier événement (${l.date_heure}) : [${l.resultat}] Badge ${l.uid_rfid} — ${l.details}`;
                eventBox.className = "live-event " + (l.resultat === "REFUSE" ? "live-ko" : "live-ok");
            }

            const tbody = document.getElementById("logs-body");
            if (data.logs.length === 0) {
                tbody.innerHTML = '<tr><td colspan="4">Aucun passage enregistré.</td></tr>';
                return;
            }
            tbody.innerHTML = data.logs.map(l => {
                let tagClass = "tag-web";
                if (l.resultat === "AUTORISE") tagClass = "tag-ok";
                else if (l.resultat === "REFUSE") tagClass = "tag-ko";
                return `<tr>
                    <td>${escapeHtml(l.date_heure)}</td>
                    <td><code>${escapeHtml(l.uid_rfid)}</code></td>
                    <td><span class="${tagClass}">${escapeHtml(l.resultat)}</span></td>
                    <td>${escapeHtml(l.details)}</td>
                </tr>`;
            }).join("");
        } catch (e) {
            console.error("Erreur supervision:", e);
        }
    }

    chargerSupervision();
    setInterval(chargerSupervision, 2000);
</script>
</body>
</html>
"""

def get_conn():
    return sqlite3.connect(DB_PATH, timeout=10.0)

@app.route("/")
def index():
    msg = request.args.get("msg", "")
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT b.uid_rfid, u.nom, u.prenom, b.statut
            FROM Badges b
            JOIN Utilisateurs u ON b.id_utilisateur = u.id_utilisateur
            ORDER BY b.id_badge DESC
        """)
        badges = cursor.fetchall()
    return render_template_string(HTML_PAGE, badges=badges, message=msg)

@app.route("/api/supervision")
def api_supervision():
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Badges")
        total_badges = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Badges WHERE statut = 'ACTIF'")
        badges_actifs = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Logs_Acces")
        total_logs = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM Logs_Acces WHERE resultat = 'REFUSE'")
        acces_refuses = cursor.fetchone()[0]
        cursor.execute("""
            SELECT date_heure, uid_rfid, resultat, details
            FROM Logs_Acces
            ORDER BY id_log DESC
            LIMIT 25
        """)
        rows = cursor.fetchall()
    logs = [{"date_heure": r[0], "uid_rfid": r[1], "resultat": r[2], "details": r[3] or ""} for r in rows]
    return jsonify({
        "stats": {
            "total_badges": total_badges,
            "badges_actifs": badges_actifs,
            "total_logs": total_logs,
            "acces_refuses": acces_refuses
        },
        "dernier_log": logs[0] if logs else None,
        "logs": logs
    })

@app.route("/ajouter", methods=["POST"])
def ajouter():
    uid = request.form["uid"].strip()
    nom = request.form["nom"].strip()
    prenom = request.form["prenom"].strip()
    bdd.ajouter_badge(uid, nom, prenom)
    return redirect(url_for("index", msg=f"Badge {uid} ajouté pour {prenom} {nom}."))

@app.route("/statut/<uid>/<nouveau_statut>")
def changer_statut(uid, nouveau_statut):
    if nouveau_statut in ("ACTIF", "REVOQUE"):
        with get_conn() as conn:
            conn.execute("UPDATE Badges SET statut = ? WHERE uid_rfid = ?", (nouveau_statut, uid))
            conn.commit()
    return redirect(url_for("index", msg=f"Statut du badge {uid} mis à jour : {nouveau_statut}."))

@app.route("/supprimer/<uid>")
def supprimer(uid):
    with get_conn() as conn:
        conn.execute("DELETE FROM Badges WHERE uid_rfid = ?", (uid,))
        conn.commit()
    return redirect(url_for("index", msg=f"Badge {uid} supprimé."))

@app.route("/ouvrir", methods=["POST"])
def ouvrir_distance():
    bdd.enregistrer_log("ADMIN_WEB", "OUVERTURE_WEB", "Ouverture à distance depuis l'IHM Web")
    return redirect(url_for("index", msg="Commande d'ouverture à distance enregistrée !"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
