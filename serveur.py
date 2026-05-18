from flask import Flask, jsonify, send_file, Response, request
import cv2
import numpy as np
import urllib.request
import os
from reconnaissance import comparer_visage
from logs import get_tous_logs
from profils import get_tous_profils
from relais import ouvrir_avec_delai, fermer_porte

app = Flask(__name__)

# ── Configuration ESP-CAM ──────────────────────────
ESP_CAM_IP  = "192.168.4.2"
URL_CAPTURE = f"http://{ESP_CAM_IP}/capture"
URL_STREAM  = f"http://{ESP_CAM_IP}:81/stream"
PHOTO_TEMP  = "photos/temp.jpg"

# ── Route principale ───────────────────────────────
@app.route('/')
def accueil():
    return jsonify({
        "message": "Serveur surveillance actif",
        "routes": [
            "/capturer", "/analyser", "/upload",
            "/image", "/profils", "/logs",
            "/relais/ouvrir", "/relais/fermer"
        ]
    })

# ── Recevoir photo depuis ESP-CAM (bouton physique) ─
@app.route('/upload', methods=['POST'])
def upload():
    try:
        image_data = request.data
        if not image_data:
            return jsonify({"success": False, "message": "Aucune image recue"})

        os.makedirs("photos", exist_ok=True)
        with open(PHOTO_TEMP, 'wb') as f:
            f.write(image_data)

        print(f"Photo recue depuis ESP-CAM ({len(image_data)} bytes)")

        # Analyser le visage automatiquement
        resultat, confiance = comparer_visage(PHOTO_TEMP)

        if resultat:
            ouvrir_avec_delai(secondes=5)
            nom_complet = f"{resultat['prenom']} {resultat['nom']}"
            print(f"ACCES AUTORISE : {nom_complet} ({confiance}%)")
            return jsonify({
                "success": True,
                "acces": "autorise",
                "personne": resultat,
                "confiance": confiance
            })
        else:
            print(f"ACCES REFUSE ({confiance}%)")
            return jsonify({
                "success": True,
                "acces": "refuse",
                "confiance": confiance
            })

    except Exception as e:
        print(f"Erreur upload : {e}")
        return jsonify({"success": False, "message": str(e)})

# ── Capturer image depuis ESP-CAM ──────────────────
@app.route('/capturer')
def capturer():
    try:
        response = urllib.request.urlopen(URL_CAPTURE, timeout=5)
        image_array = np.array(bytearray(response.read()), dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({"success": False, "message": "Image invalide"})

        os.makedirs("photos", exist_ok=True)
        cv2.imwrite(PHOTO_TEMP, image)
        return jsonify({"success": True, "message": "Image capturee !"})

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

# ── Analyser le visage (capturer + comparer) ───────
@app.route('/analyser')
def analyser():
    try:
        response = urllib.request.urlopen(URL_CAPTURE, timeout=5)
        image_array = np.array(bytearray(response.read()), dtype=np.uint8)
        image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({"success": False, "message": "Image invalide"})

        os.makedirs("photos", exist_ok=True)
        cv2.imwrite(PHOTO_TEMP, image)

        resultat, confiance = comparer_visage(PHOTO_TEMP)

        if resultat:
            ouvrir_avec_delai(secondes=5)
            return jsonify({
                "success": True,
                "acces": "autorise",
                "personne": resultat,
                "confiance": confiance
            })
        else:
            return jsonify({
                "success": True,
                "acces": "refuse",
                "confiance": confiance
            })

    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

# ── Voir la derniere image capturee ───────────────
@app.route('/image')
def image():
    if os.path.exists(PHOTO_TEMP):
        return send_file(PHOTO_TEMP, mimetype='image/jpeg')
    return jsonify({"success": False, "message": "Aucune image disponible"})

# ── Lister les profils ─────────────────────────────
@app.route('/profils')
def profils():
    data = get_tous_profils()
    return jsonify([{
        "id": p[0], "nom": p[1], "prenom": p[2],
        "role": p[3], "actif": p[5]
    } for p in data])

# ── Lister les logs ────────────────────────────────
@app.route('/logs')
def logs():
    data = get_tous_logs()
    return jsonify([{
        "id": l[0], "nom": l[1], "statut": l[2],
        "confiance": l[3], "date": l[4]
    } for l in data])

# ── Ouvrir la porte manuellement ───────────────────
@app.route('/relais/ouvrir')
def relais_ouvrir():
    ouvrir_avec_delai(secondes=5)
    return jsonify({"success": True, "message": "Porte ouverte 5s"})

# ── Fermer la porte manuellement ───────────────────
@app.route('/relais/fermer')
def relais_fermer():
    fermer_porte()
    return jsonify({"success": True, "message": "Porte fermee"})

# ── Lancement avec ngrok ───────────────────────────
if __name__ == '__main__':
    try:
        from pyngrok import ngrok
        # APRÈS - tunnel TCP
        url = ngrok.connect(8888, "tcp")
        print(f"Tunnel TCP : {url}")
    except:
        print("ngrok non installe — mode local uniquement")

    print("Serveur local : http://localhost:5000")
    print("En attente de connexions...")
    app.run(host='0.0.0.0', port=5000, debug=False)