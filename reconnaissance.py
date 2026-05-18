import os
import sqlite3
from deepface import DeepFace
from logs import enregistrer_log

PHOTOS_DIR = "photos/profils/"
SEUIL_DISTANCE = 0.55  # Accepte confiance a partir de 45%

os.makedirs(PHOTOS_DIR, exist_ok=True)

def encoder_visage(profil_id, chemin_photo):
    import shutil
    ext = os.path.splitext(chemin_photo)[1].lower()
    destination = f"{PHOTOS_DIR}{profil_id}{ext}"
    shutil.copy(chemin_photo, destination)
    print(f"Visage enregistre pour profil {profil_id} !")
    return True

def comparer_visage(chemin_photo):
    try:
        meilleur_match = None
        meilleure_distance = 999
        EXTENSIONS = ('.jpg', '.jpeg', '.png')

        for fichier in os.listdir(PHOTOS_DIR):
            if not fichier.lower().endswith(EXTENSIONS):
                continue

            chemin_profil = os.path.join(PHOTOS_DIR, fichier)
            nom_sans_ext = os.path.splitext(fichier)[0]

            try:
                profil_id = int(nom_sans_ext)
            except ValueError:
                profil_id = nom_sans_ext

            try:
                resultat = DeepFace.verify(
                    img1_path=chemin_photo,
                    img2_path=chemin_profil,
                    enforce_detection=False
                )

                distance = round(resultat['distance'], 3)

                if distance < meilleure_distance:
                    meilleure_distance = distance
                    meilleur_match = profil_id

            except Exception as e:
                print(f"Erreur {fichier} : {e}")
                continue

        meilleure_confiance = round((1 - meilleure_distance) * 100, 2)

        if meilleur_match is not None and meilleure_distance < SEUIL_DISTANCE:
            conn = sqlite3.connect('surveillance.db')
            cursor = conn.cursor()
            cursor.execute('SELECT id, nom, prenom FROM profils WHERE id=?', (meilleur_match,))
            p = cursor.fetchone()
            conn.close()

            if p:
                nom_complet = f"{p[2]} {p[1]}"
                print(f"AUTORISE : {nom_complet} ({meilleure_confiance}%)")
                enregistrer_log(nom_complet, "autorise", meilleure_confiance)
                return {'id': p[0], 'nom': p[1], 'prenom': p[2]}, meilleure_confiance
            else:
                nom_fichier = os.path.splitext(
                    [f for f in os.listdir(PHOTOS_DIR)
                     if os.path.splitext(f)[0] == str(meilleur_match)][0]
                )[0].capitalize()
                print(f"AUTORISE : {nom_fichier} ({meilleure_confiance}%)")
                enregistrer_log(nom_fichier, "autorise", meilleure_confiance)
                return {'id': meilleur_match, 'nom': nom_fichier, 'prenom': ''}, meilleure_confiance

        print(f"REFUSE ({meilleure_confiance}%)")
        enregistrer_log("Inconnu", "refuse", meilleure_confiance)
        return None, meilleure_confiance

    except Exception as e:
        print(f"Erreur : {e}")
        return None, 0
