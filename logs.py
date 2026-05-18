import sqlite3

DB = 'surveillance.db'

# ── Enregistrer une tentative ──────────────────────
def enregistrer_log(nom_personne, statut, confiance=None):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO logs (nom_personne, statut, confiance)
        VALUES (?, ?, ?)
    ''', (nom_personne, statut, confiance))
    conn.commit()
    conn.close()
    print(f"📝 Log enregistré : {nom_personne} → {statut}")

# ── Récupérer tous les logs ────────────────────────
def get_tous_logs():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM logs
        ORDER BY date_tentative DESC
    ''')
    logs = cursor.fetchall()
    conn.close()
    return logs

# ── Récupérer les logs d'une personne ─────────────
def get_logs_personne(nom):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM logs
        WHERE nom_personne LIKE ?
        ORDER BY date_tentative DESC
    ''', (f'%{nom}%',))
    logs = cursor.fetchall()
    conn.close()
    return logs

# ── Vider tous les logs ───────────────────────────
def vider_logs():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM logs')
    conn.commit()
    conn.close()
    print("🗑️ Logs vidés !")
