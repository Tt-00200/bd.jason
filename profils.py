import sqlite3

DB = 'surveillance.db'

# ── Ajouter un profil ──────────────────────────
def ajouter_profil(nom, prenom, role, photo=None):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO profils (nom, prenom, role, photo)
        VALUES (?, ?, ?, ?)
    ''', (nom, prenom, role, photo))

    conn.commit()
    conn.close()
    print(f"✅ Profil {prenom} {nom} ajouté !")

# ── Voir tous les profils ──────────────────────
def get_tous_profils():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM profils WHERE actif = 1')
    profils = cursor.fetchall()

    conn.close()
    return profils

# ── Rechercher un profil par nom ───────────────
def rechercher_profil(nom):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM profils
        WHERE nom LIKE ? OR prenom LIKE ?
    ''', (f'%{nom}%', f'%{nom}%'))

    resultat = cursor.fetchone()
    conn.close()
    return resultat

# ── Modifier un profil ─────────────────────────
def modifier_profil(id, nom, prenom, role):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE profils
        SET nom = ?, prenom = ?, role = ?
        WHERE id = ?
    ''', (nom, prenom, role, id))

    conn.commit()
    conn.close()
    print(f"✅ Profil {id} modifié !")

# ── Désactiver un profil ───────────────────────
def desactiver_profil(id):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE profils SET actif = 0
        WHERE id = ?
    ''', (id,))

    conn.commit()
    conn.close()
    print(f"✅ Profil {id} désactivé !")

# ── Supprimer un profil ────────────────────────
def supprimer_profil(id):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('DELETE FROM profils WHERE id = ?', (id,))

    conn.commit()
    conn.close()
    print(f"✅ Profil {id} supprimé !")