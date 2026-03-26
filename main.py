from profils import (
    ajouter_profil,
    get_tous_profils,
    rechercher_profil,
    modifier_profil,
    desactiver_profil
)

# ── Ajouter des profils ────────────────────────
ajouter_profil("Faye", "Abdou", "Administrateur", "photos/abdou.jpg")
ajouter_profil("Diop", "Fatou", "Employé", "photos/fatou.jpg")
ajouter_profil("Fall", "Moussa", "Visiteur")

# ── Afficher tous les profils ──────────────────
print("\n📋 Liste des profils :")
for p in get_tous_profils():
    print(p)

# ── Rechercher ─────────────────────────────────
print("\n🔍 Recherche 'Abdou' :")
print(rechercher_profil("Abdou"))

# ── Modifier ───────────────────────────────────
modifier_profil(1, "Faye", "Abdou", "Super Admin")

# ── Désactiver ─────────────────────────────────
desactiver_profil(3)

# ── Afficher après modifications ───────────────
print("\n📋 Liste après modifications :")
for p in get_tous_profils():
    print(p)