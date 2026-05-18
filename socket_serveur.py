import socket
import os
import threading
from reconnaissance import comparer_visage
from relais import ouvrir_avec_delai

HOST = '0.0.0.0'
PORT = 8888

os.makedirs("photos", exist_ok=True)

def traiter_client(conn, addr):
    print(f"Connexion de {addr}")
    try:
        conn.settimeout(10)
        data = b""
        while True:
            try:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
            except:
                break

        if data:
            with open("photos/temp.jpg", "wb") as f:
                f.write(data)
            print(f"Photo recue : {len(data)} bytes")

            resultat, confiance = comparer_visage("photos/temp.jpg")

            if resultat:
                print(f"AUTORISE : {resultat['prenom']} {resultat['nom']} ({confiance}%)")
                ouvrir_avec_delai(secondes=5)
                conn.send(b"AUTORISE")
            else:
                print(f"REFUSE ({confiance}%)")
                conn.send(b"REFUSE")

    except Exception as e:
        print(f"Erreur : {e}")
    finally:
        conn.close()

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        mon_ip = s.getsockname()[0]
    except:
        mon_ip = "127.0.0.1"
    finally:
        s.close()

    print("")
    print("==============================")
    print("CAM_SURVEILLANCE")
    print(f"  HOST : {mon_ip}")
    print(f"  PORT : {PORT}")
    print("==============================")
    print("")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"En attente de photos sur port {PORT}...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=traiter_client, args=(conn, addr))
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    main()