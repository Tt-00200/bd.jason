import sqlite3

def creer_base():
    conn = sqlite3.connect('surveillance.db')
    cursor = conn.cursor()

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

    conn.commit()
    conn.close()
    print("✅ Base de données créée !")

creer_base()