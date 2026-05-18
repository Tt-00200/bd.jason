import socket
import os
import threading
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from datetime import datetime
import urllib.request
from reconnaissance import comparer_visage
from relais import ouvrir_avec_delai

HOST       = '0.0.0.0'
PORT       = 8888
ESP8266_IP = "192.168.4.2"

os.makedirs("photos", exist_ok=True)
os.makedirs("photos/profils", exist_ok=True)

def allumer_led():
    try:
        url = f"http://{ESP8266_IP}/led?state=on"
        urllib.request.urlopen(url, timeout=3)
        print("LED jaune allumee !")
    except Exception as e:
        print(f"Erreur LED ON : {e}")

def eteindre_led():
    try:
        url = f"http://{ESP8266_IP}/led?state=off"
        urllib.request.urlopen(url, timeout=3)
        print("LED jaune eteinte !")
    except Exception as e:
        print(f"Erreur LED OFF : {e}")

class SurveillanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Systeme de Surveillance")
        self.root.geometry("950x680")
        self.root.configure(bg="#0d1117")
        self.root.resizable(False, False)
        self.nb_acces = 0
        self.build_ui()
        self.demarrer_serveur()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#161b22", height=65)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="SYSTEME DE SURVEILLANCE",
            font=("Courier", 15, "bold"),
            bg="#161b22", fg="#58a6ff").pack(side="left", padx=20, pady=16)
        self.statut_label = tk.Label(header,
            text="EN ATTENTE",
            font=("Courier", 11, "bold"),
            bg="#161b22", fg="#3fb950")
        self.statut_label.pack(side="right", padx=20)

        corps = tk.Frame(self.root, bg="#0d1117")
        corps.pack(fill="both", expand=True, padx=15, pady=10)

        col_gauche = tk.Frame(corps, bg="#0d1117")
        col_gauche.pack(side="left", fill="y", padx=(0, 12))

        tk.Label(col_gauche, text="DERNIERE CAPTURE",
            font=("Courier", 8), bg="#0d1117", fg="#8b949e").pack(anchor="w", pady=(0, 4))

        self.frame_photo = tk.Frame(col_gauche,
            bg="#161b22", width=330, height=290,
            highlightbackground="#30363d", highlightthickness=1)
        self.frame_photo.pack()
        self.frame_photo.pack_propagate(False)
        self.photo_label = tk.Label(self.frame_photo,
            text="En attente d'une photo...",
            font=("Courier", 11), bg="#161b22", fg="#484f58", justify="center")
        self.photo_label.pack(expand=True)

        self.result_frame = tk.Frame(col_gauche,
            bg="#161b22", width=330, height=120,
            highlightbackground="#30363d", highlightthickness=1)
        self.result_frame.pack(fill="x", pady=(8, 0))
        self.result_frame.pack_propagate(False)
        self.result_icon = tk.Label(self.result_frame,
            text="-", font=("Courier", 26, "bold"), bg="#161b22", fg="#484f58")
        self.result_icon.pack(pady=(10, 0))
        self.result_nom = tk.Label(self.result_frame,
            text="En attente...", font=("Courier", 13, "bold"), bg="#161b22", fg="#8b949e")
        self.result_nom.pack()
        self.result_confiance = tk.Label(self.result_frame,
            text="", font=("Courier", 10), bg="#161b22", fg="#8b949e")
        self.result_confiance.pack()

        self.led_frame = tk.Frame(col_gauche,
            bg="#161b22", width=330, height=40,
            highlightbackground="#30363d", highlightthickness=1)
        self.led_frame.pack(fill="x", pady=(6, 0))
        self.led_frame.pack_propagate(False)
        self.led_label = tk.Label(self.led_frame,
            text="LED : ETEINTE", font=("Courier", 10), bg="#161b22", fg="#484f58")
        self.led_label.pack(expand=True)

        col_droite = tk.Frame(corps, bg="#0d1117")
        col_droite.pack(side="left", fill="both", expand=True)
        tk.Label(col_droite, text="HISTORIQUE DES ACCES",
            font=("Courier", 8), bg="#0d1117", fg="#8b949e").pack(anchor="w", pady=(0, 4))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview",
            background="#161b22", foreground="#c9d1d9",
            fieldbackground="#161b22", rowheight=30, font=("Courier", 9))
        style.configure("Dark.Treeview.Heading",
            background="#21262d", foreground="#8b949e",
            font=("Courier", 9, "bold"), relief="flat")
        style.map("Dark.Treeview", background=[("selected", "#1f6feb")])

        cols = ("heure", "nom", "statut", "confiance")
        self.tableau = ttk.Treeview(col_droite,
            columns=cols, show="headings", style="Dark.Treeview", height=17)
        self.tableau.heading("heure",     text="HEURE")
        self.tableau.heading("nom",       text="PERSONNE")
        self.tableau.heading("statut",    text="STATUT")
        self.tableau.heading("confiance", text="CONF.")
        self.tableau.column("heure",     width=80,  anchor="center")
        self.tableau.column("nom",       width=170, anchor="w")
        self.tableau.column("statut",    width=110, anchor="center")
        self.tableau.column("confiance", width=70,  anchor="center")

        scrollbar = ttk.Scrollbar(col_droite, orient="vertical", command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=scrollbar.set)
        self.tableau.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(self.root, bg="#161b22", height=35)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        self.ip_label = tk.Label(footer,
            text="Demarrage serveur...", font=("Courier", 9), bg="#161b22", fg="#484f58")
        self.ip_label.pack(side="left", padx=15, pady=8)
        self.nb_label = tk.Label(footer,
            text="0 tentative(s)", font=("Courier", 9), bg="#161b22", fg="#484f58")
        self.nb_label.pack(side="right", padx=15, pady=8)

    def afficher_photo(self, chemin):
        try:
            img = Image.open(chemin)
            img = img.resize((328, 288), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.photo_label.configure(image=photo, text="")
            self.photo_label.image = photo
        except Exception as e:
            print(f"Erreur photo : {e}")

    def afficher_resultat(self, resultat, confiance):
        self.root.after(0, lambda: self._update_ui(resultat, confiance))

    def _update_ui(self, resultat, confiance):
        heure = datetime.now().strftime("%H:%M:%S")
        self.nb_acces += 1
        self.nb_label.configure(text=f"{self.nb_acces} tentative(s)")

        if resultat:
            nom_complet = f"{resultat['prenom']} {resultat['nom']}"
            self.result_frame.configure(highlightbackground="#3fb950")
            self.result_icon.configure(text="OK", fg="#3fb950")
            self.result_nom.configure(text=nom_complet, fg="#3fb950")
            self.result_confiance.configure(text=f"Confiance : {confiance}%", fg="#3fb950")
            self.statut_label.configure(text="AUTORISE", fg="#3fb950")
            self.led_label.configure(text="LED JAUNE : ALLUMEE", fg="#f0e68c")
            self.tableau.insert("", 0, values=(heure, nom_complet, "AUTORISE", f"{confiance}%"))
            self.root.after(5000, self._eteindre_led_ui)
        else:
            self.result_frame.configure(highlightbackground="#f85149")
            self.result_icon.configure(text="X", fg="#f85149")
            self.result_nom.configure(text="INCONNU", fg="#f85149")
            self.result_confiance.configure(text=f"Confiance : {confiance}%", fg="#f85149")
            self.statut_label.configure(text="REFUSE", fg="#f85149")
            self.led_label.configure(text="LED : ETEINTE", fg="#484f58")
            self.tableau.insert("", 0, values=(heure, "INCONNU", "REFUSE", f"{confiance}%"))

        self.afficher_photo("photos/temp.jpg")
        self.root.after(6000, self._reset_statut)

    def _eteindre_led_ui(self):
        self.led_label.configure(text="LED : ETEINTE", fg="#484f58")
        threading.Thread(target=eteindre_led, daemon=True).start()

    def _reset_statut(self):
        self.statut_label.configure(text="EN ATTENTE", fg="#3fb950")

    def traiter_client(self, conn, addr):
        print(f"Connexion de {addr}")
        try:
            data = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk

            if data:
                with open("photos/temp.jpg", "wb") as f:
                    f.write(data)
                print(f"Photo recue : {len(data)} bytes")

                resultat, confiance = comparer_visage("photos/temp.jpg")

                if resultat:
                    nom = f"{resultat['prenom']} {resultat['nom']}"
                    print(f"AUTORISE : {nom} ({confiance}%)")
                    threading.Thread(target=ouvrir_avec_delai,
                        kwargs={"secondes": 5}, daemon=True).start()
                    threading.Thread(target=allumer_led, daemon=True).start()
                    conn.send(b"AUTORISE")
                else:
                    print(f"REFUSE ({confiance}%)")
                    conn.send(b"REFUSE")

                self.afficher_resultat(resultat, confiance)

        except Exception as e:
            print(f"Erreur client : {e}")
        finally:
            conn.close()

    def demarrer_serveur(self):
        def run_server():
            import socket as s
            sock = s.socket(s.AF_INET, s.SOCK_DGRAM)
            try:
                sock.connect(("8.8.8.8", 80))
                mon_ip = sock.getsockname()[0]
            except:
                mon_ip = "127.0.0.1"
            finally:
                sock.close()

            self.root.after(0, lambda: self.ip_label.configure(
                text=f"Serveur : {mon_ip}:{PORT}  |  Donnez cette IP a P2"))

            print(f"\n==============================")
            print(f"Donnez a P2 :")
            print(f"  HOST : {mon_ip}")
            print(f"  PORT : {PORT}")
            print(f"==============================\n")

            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((HOST, PORT))
            server.listen(5)
            print(f"En attente de photos sur port {PORT}...")

            while True:
                try:
                    conn, addr = server.accept()
                    t = threading.Thread(target=self.traiter_client, args=(conn, addr))
                    t.daemon = True
                    t.start()
                except Exception as e:
                    print(f"Erreur serveur : {e}")

        thread = threading.Thread(target=run_server)
        thread.daemon = True
        thread.start()

if __name__ == '__main__':
    root = tk.Tk()
    app = SurveillanceApp(root)
    root.mainloop()
