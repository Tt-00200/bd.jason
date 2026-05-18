import cv2
import os
import sqlite3
from database import creer_base
from profils import ajouter_profil, get_tous_profils
from reconnaissance import encoder_visage, comparer_visage

os.makedirs("photos", exist_ok=True)

def prendre_photo_webcam(chemin_sauvegarde):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Webcam introuvable !")
        return False
    print("Webcam ouverte ! ESPACE = photo | Q = quitter")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.putText(frame, "ESPACE = photo  |  Q = quitter",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Webcam", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            cv2.imwrite(chemin_sauvegarde, frame)
            print(f"Photo sauvegardee : {chemin_sauvegarde}")
            cap.release()
            cv2.destroyAllWindows()
            return True
        elif key == ord('q'):
            cap.release()
            cv2.destroyAllWindows()
            return False
    cap.release()
    cv2.destroyAllWindows()
    return False

def menu():
    print("\n" + "="*50)
    print("  SURVEILLANCE — TEST WEBCAM")
    print("="*50)
    print("1. Enregistrer mon visage")
    print("2. Tester la reconnaissance")
    print("3. Voir les profils")
    print("4. Quitter")
    print("="*50)
    return input("Choix : ").strip()

def main():
    creer_base()
    while True:
        choix = menu()
        if choix == "1":
            nom    = input("Nom    : ").strip()
            prenom = input("Prenom : ").strip()
            role   = input("Role   : ").strip() or "Visiteur"
            chemin_photo = f"photos/{prenom.lower()}_{nom.lower()}.jpg"
            if prendre_photo_webcam(chemin_photo):
                ajouter_profil(nom, prenom, role, chemin_photo)
                conn = sqlite3.connect('surveillance.db')
                cursor = conn.cursor()
                cursor.execute('SELECT id FROM profils ORDER BY id DESC LIMIT 1')
                profil_id = cursor.fetchone()[0]
                conn.close()
                if encoder_visage(profil_id, chemin_photo):
                    print(f"OK ! {prenom} {nom} enregistre !")
                else:
                    print("Erreur encodage — visage pas visible ?")
        elif choix == "2":
            chemin_test = "photos/test_reconnaissance.jpg"
            if prendre_photo_webcam(chemin_test):
                resultat, confiance = comparer_visage(chemin_test)
                if resultat:
                    print(f"ACCES AUTORISE ! {resultat['prenom']} {resultat['nom']} ({confiance}%)")
                else:
                    print(f"ACCES REFUSE ({confiance}%)")
        elif choix == "3":
            profils = get_tous_profils()
            for p in profils:
                encodage = "visage OK" if p[4] else "pas de visage"
                print(f"  [{p[0]}] {p[2]} {p[1]} — {p[3]} — {encodage}")
        elif choix == "4":
            break

if __name__ == '__main__':
    main()