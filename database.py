import sqlite3

def creer_base():
    conn = sqlite3.connect('surveillance.db')
    cursor = conn.cursor()

    # Table profils
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profils (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nom         TEXT NOT NULL,
            prenom      TEXT NOT NULL,
            role        TEXT NOT NULL,
            photo       TEXT,
            actif       INTEGER DEFAULT 1,
            date_ajout  TEXT DEFAULT CURRENT_DATE
        )
    ''')

    # Table logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nom_personne    TEXT NOT NULL,
            statut          TEXT NOT NULL,
            confiance       REAL,
            date_tentative  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Base de données créée !")

creer_base()