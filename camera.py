import cv2
import numpy as np
import urllib.request
import time
import os
from reconnaissance import comparer_visage
from relais import ouvrir_avec_delai

# ── Configuration ESP-CAM ──────────────────────────
ESP_CAM_IP  = "192.168.4.2"
URL_CAPTURE = f"http://{ESP_CAM_IP}/capture"
URL_STREAM  = f"http://{ESP_CAM_IP}:81/stream"

# ── Récupérer une seule image ──────────────────────
def capturer_image():
    try:
        print(f"📷 Connexion ESP-CAM : {URL_CAPTURE}")
        response = urllib.request.urlopen(URL_CAPTURE, timeout=5)
        image_array = np.array(
            bytearray(response.read()), dtype=np.uint8
        )
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
        if image is None:
            print("❌ Image invalide reçue")
            return None
        print("✅ Image capturée !")
        return image
    except Exception as e:
        print(f"❌ Erreur capture : {e}")
        return None

# ── Sauvegarder une image ─────────────────────────
def sauvegarder_image(image, chemin="photos/temp.jpg"):
    try:
        os.makedirs("photos", exist_ok=True)
        cv2.imwrite(chemin, image)
        print(f"💾 Image sauvegardée : {chemin}")
        return chemin
    except Exception as e:
        print(f"❌ Erreur sauvegarde : {e}")
        return None

# ── Afficher le flux en direct (fenêtre locale) ───
def afficher_stream():
    try:
        print(f"📺 Connexion stream : {URL_STREAM}")
        stream = urllib.request.urlopen(URL_STREAM, timeout=10)
        bytes_buffer = b""
        print("👁️ Stream ouvert — appuie sur Q pour quitter")

        while True:
            bytes_buffer += stream.read(1024)
            debut = bytes_buffer.find(b'\xff\xd8')
            fin   = bytes_buffer.find(b'\xff\xd9')

            if debut != -1 and fin != -1:
                jpg = bytes_buffer[debut:fin+2]
                bytes_buffer = bytes_buffer[fin+2:]
                image = cv2.imdecode(
                    np.frombuffer(jpg, dtype=np.uint8),
                    cv2.IMREAD_COLOR
                )
                if image is not None:
                    cv2.imshow("Surveillance ESP-CAM", image)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break

        cv2.destroyAllWindows()
    except Exception as e:
        print(f"❌ Erreur stream : {e}")

# ── Boucle de surveillance automatique ────────────
def surveillance_auto(intervalle=3):
    print("🔍 Surveillance en cours...")
    print("   Appuie sur Ctrl+C pour arrêter\n")

    while True:
        try:
            image = capturer_image()
            if image is not None:
                chemin = sauvegarder_image(image, "photos/temp.jpg")
                if chemin:
                    resultat, confiance = comparer_visage(chemin)
                    if resultat:
                        print(f"✅ Bienvenue {resultat['prenom']} "
                              f"{resultat['nom']} ! ({confiance}%)\n")
                        ouvrir_avec_delai(secondes=5)
                    else:
                        print(f"❌ Accès refusé ({confiance}%)\n")

            time.sleep(intervalle)

        except KeyboardInterrupt:
            print("\n🛑 Surveillance arrêtée.")
            break
        except Exception as e:
            print(f"⚠️ Erreur : {e}")
            time.sleep(intervalle)

# ── Lancement direct ──────────────────────────────
if __name__ == '__main__':
    surveillance_auto(intervalle=3)
