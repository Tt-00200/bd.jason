import subprocess
import tkinter as tk
from tkinter import messagebox
import os
import sys

def install_dependencies():
    """Installe les bibliothèques si elles manquent chez l'ami."""
    libs = ["flask", "flask-cors", "opencv-python", "numpy", "requests", "pyngrok"]
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + libs)
    except Exception as e:
        print(f"Erreur d'installation : {e}")

def run_all():
    # 1. Vérification des fichiers locaux
    scripts = ["serveur.py", "interface.py"]
    missing = [f for f in scripts if not os.path.exists(f)]
    
    if missing:
        messagebox.showerror("Erreur", f"Il manque ces fichiers dans le dossier : {', '.join(missing)}")
        return

    # 2. Installation automatique (au cas où)
    messagebox.showinfo("Initialisation", "Vérification des dépendances... Cela peut prendre une minute.")
    install_dependencies()

    # 3. Lancement
    try:
        subprocess.Popen([sys.executable, "serveur.py"], creationflags=subprocess.CREATE_NEW_CONSOLE)
        subprocess.Popen([sys.executable, "interface.py"], creationflags=subprocess.CREATE_NEW_CONSOLE)
        messagebox.showinfo("Succès", "Le serveur et l'interface sont lancés !")
        root.destroy()
    except Exception as e:
        messagebox.showerror("Erreur", f"Lancement impossible : {e}")

# --- Interface ---
root = tk.Tk()
root.title("Surveillance IA - Setup")
root.geometry("400x300")
root.configure(bg="#2c3e50")

tk.Label(root, text="BIENVENUE", font=("Arial", 20, "bold"), fg="white", bg="#2c3e50").pack(pady=20)
tk.Label(root, text="Système de reconnaissance faciale\net contrôle de relais.", 
         fg="#ecf0f1", bg="#2c3e50", justify="center").pack()

btn = tk.Button(root, text="INSTALLER ET LANCER", command=run_all, 
                bg="#27ae60", fg="white", font=("Arial", 12, "bold"), 
                padx=20, pady=10, cursor="hand2")
btn.pack(pady=40)

root.mainloop()