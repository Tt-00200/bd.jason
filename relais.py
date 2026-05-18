import urllib.request
import urllib.error
import time

# ── Configuration ESP8266 ──────────────────────────
ESP8266_IP  = "192.168.4.1"  # 👈 IP à confirmer avec P1
URL_OUVRIR  = f"http://{ESP8266_IP}/access?granted=true"
URL_FERMER  = f"http://{ESP8266_IP}/access?granted=false"
URL_STATUT  = f"http://{ESP8266_IP}/status"

# ── Ouvrir la porte ────────────────────────────────
def ouvrir_porte():
    try:
        print("🔓 Envoi signal ouverture...")
        response = urllib.request.urlopen(URL_OUVRIR, timeout=5)
        data = response.read().decode('utf-8')
        print(f"✅ Porte ouverte ! Réponse : {data}")
        return True
    except urllib.error.URLError as e:
        print(f"❌ Erreur ouverture porte : {e}")
        return False

# ── Fermer la porte ────────────────────────────────
def fermer_porte():
    try:
        print("🔒 Envoi signal fermeture...")
        response = urllib.request.urlopen(URL_FERMER, timeout=5)
        data = response.read().decode('utf-8')
        print(f"✅ Porte fermée ! Réponse : {data}")
        return True
    except urllib.error.URLError as e:
        print(f"❌ Erreur fermeture porte : {e}")
        return False

# ── Ouvrir pendant X secondes puis refermer ────────
def ouvrir_avec_delai(secondes=5):
    if ouvrir_porte():
        print(f"⏱️ Porte ouverte pendant {secondes}s...")
        time.sleep(secondes)
        fermer_porte()
        print("🔒 Porte refermée automatiquement !")

# ── Vérifier le statut du relais ──────────────────
def get_statut_relais():
    try:
        response = urllib.request.urlopen(URL_STATUT, timeout=5)
        data = response.read().decode('utf-8')
        print(f"📡 Statut relais : {data}")
        return data
    except urllib.error.URLError as e:
        print(f"❌ ESP8266 injoignable : {e}")
        return None
