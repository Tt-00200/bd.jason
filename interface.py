import tkinter as tk
from tkinter import ttk, messagebox
from profils import ajouter_profil, get_tous_profils, supprimer_profil
from logs import enregistrer_log, get_tous_logs, vider_logs

# ── Fenêtre principale ─────────────────────────
fenetre = tk.Tk()
fenetre.title("Système de Surveillance — Gestion des Profils")
fenetre.geometry("900x650")
fenetre.configure(bg="#2e3a4e")

# ── Titre ──────────────────────────────────────
titre = tk.Label(fenetre,
    text="Gestion des Profils",
    font=("Arial", 18, "bold"),
    bg="#2e3a4e", fg="white")
titre.pack(pady=15)

# ── Formulaire d'ajout ─────────────────────────
frame_form = tk.LabelFrame(fenetre,
    text="Ajouter un profil",
    font=("Arial", 11, "bold"),
    bg="#2e3a4e", fg="white",
    padx=10, pady=10)
frame_form.pack(padx=20, pady=5, fill="x")

tk.Label(frame_form, text="Nom :",
    bg="#2e3a4e", fg="white").grid(
    row=0, column=0, sticky="w", pady=5)
entry_nom = tk.Entry(frame_form, width=20,
    font=("Arial", 11))
entry_nom.grid(row=0, column=1, padx=10, pady=5)

tk.Label(frame_form, text="Prenom :",
    bg="#2e3a4e", fg="white").grid(
    row=0, column=2, sticky="w", pady=5)
entry_prenom = tk.Entry(frame_form, width=20,
    font=("Arial", 11))
entry_prenom.grid(row=0, column=3, padx=10, pady=5)

tk.Label(frame_form, text="Role :",
    bg="#2e3a4e", fg="white").grid(
    row=1, column=0, sticky="w", pady=5)
role_var = tk.StringVar(value="Employe")
role_menu = ttk.Combobox(frame_form,
    textvariable=role_var, width=18,
    values=["Administrateur", "Employe", "Visiteur"])
role_menu.grid(row=1, column=1, padx=10, pady=5)

# ── Fonction Ajouter ───────────────────────────
def ajouter():
    nom    = entry_nom.get().strip()
    prenom = entry_prenom.get().strip()
    role   = role_var.get()

    if not nom or not prenom:
        messagebox.showwarning("Attention",
            "Veuillez remplir tous les champs !")
        return

    ajouter_profil(nom, prenom, role)
    messagebox.showinfo("Succes",
        f"Profil {prenom} {nom} ajoute !")
    entry_nom.delete(0, tk.END)
    entry_prenom.delete(0, tk.END)
    charger_profils()

tk.Button(frame_form,
    text="Ajouter",
    font=("Arial", 11, "bold"),
    bg="#1cc88a", fg="white",
    padx=15, pady=5,
    command=ajouter).grid(
    row=1, column=3, padx=10, pady=5)

# ── Tableau des profils ────────────────────────
frame_profils = tk.LabelFrame(fenetre,
    text="Liste des profils",
    font=("Arial", 11, "bold"),
    bg="#2e3a4e", fg="white",
    padx=10, pady=10)
frame_profils.pack(padx=20, pady=5,
    fill="both", expand=True)

cols_p = ("ID", "Nom", "Prenom", "Role", "Statut", "Date")
tableau_profils = ttk.Treeview(frame_profils,
    columns=cols_p, show="headings", height=8)

tableau_profils.column("ID",     width=40,  anchor="center")
tableau_profils.column("Nom",    width=120, anchor="center")
tableau_profils.column("Prenom", width=120, anchor="center")
tableau_profils.column("Role",   width=120, anchor="center")
tableau_profils.column("Statut", width=80,  anchor="center")
tableau_profils.column("Date",   width=100, anchor="center")

for col in cols_p:
    tableau_profils.heading(col, text=col)

tableau_profils.pack(fill="both", expand=True)

# ── Fonction Charger profils ───────────────────
def charger_profils():
    for row in tableau_profils.get_children():
        tableau_profils.delete(row)
    for p in get_tous_profils():
        statut = "Actif" if p[5] == 1 else "Inactif"
        tableau_profils.insert("", "end", values=(
            p[0], p[1], p[2], p[3], statut, p[6]
        ))

# ── Fonction Supprimer ─────────────────────────
def supprimer():
    selection = tableau_profils.selection()
    if not selection:
        messagebox.showwarning("Attention",
            "Selectionnez un profil !")
        return
    item = tableau_profils.item(selection[0])
    pid  = item['values'][0]
    nom  = item['values'][2]
    if messagebox.askyesno("Confirmation",
            f"Supprimer {nom} ?"):
        supprimer_profil(pid)
        charger_profils()
        messagebox.showinfo("Succes", "Profil supprime !")

# ── Tableau des logs ───────────────────────────
frame_logs = tk.LabelFrame(fenetre,
    text="Historique des tentatives d'acces",
    font=("Arial", 11, "bold"),
    bg="#2e3a4e", fg="white",
    padx=10, pady=10)
frame_logs.pack(padx=20, pady=5,
    fill="both", expand=True)

cols_l = ("ID", "Nom", "Statut", "Confiance", "Date/Heure")
tableau_logs = ttk.Treeview(frame_logs,
    columns=cols_l, show="headings", height=6)

tableau_logs.column("ID",        width=40,  anchor="center")
tableau_logs.column("Nom",       width=150, anchor="center")
tableau_logs.column("Statut",    width=100, anchor="center")
tableau_logs.column("Confiance", width=80,  anchor="center")
tableau_logs.column("Date/Heure",width=150, anchor="center")

for col in cols_l:
    tableau_logs.heading(col, text=col)

tableau_logs.pack(fill="both", expand=True)

# ── Fonction Charger logs ──────────────────────
def charger_logs():
    for row in tableau_logs.get_children():
        tableau_logs.delete(row)
    for log in get_tous_logs():
        statut = "Autorise" if log[2] == "autorise" \
                 else "Refuse"
        confiance = f"{log[3]}%" if log[3] else "N/A"
        tableau_logs.insert("", "end", values=(
            log[0], log[1], statut, confiance, log[4]
        ))

# ── Boutons ────────────────────────────────────
frame_boutons = tk.Frame(fenetre, bg="#2e3a4e")
frame_boutons.pack(pady=10)

tk.Button(frame_boutons,
    text="Rafraichir profils",
    font=("Arial", 10, "bold"),
    bg="#4e73df", fg="white",
    padx=10, pady=5,
    command=charger_profils).grid(
    row=0, column=0, padx=8)

tk.Button(frame_boutons,
    text="Supprimer profil",
    font=("Arial", 10, "bold"),
    bg="#e74a3b", fg="white",
    padx=10, pady=5,
    command=supprimer).grid(
    row=0, column=1, padx=8)

tk.Button(frame_boutons,
    text="Rafraichir logs",
    font=("Arial", 10, "bold"),
    bg="#4e73df", fg="white",
    padx=10, pady=5,
    command=charger_logs).grid(
    row=0, column=2, padx=8)

tk.Button(frame_boutons,
    text="Vider les logs",
    font=("Arial", 10, "bold"),
    bg="#e74a3b", fg="white",
    padx=10, pady=5,
    command=lambda: [vider_logs(),
                     charger_logs()]).grid(
    row=0, column=3, padx=8)

tk.Button(frame_boutons,
    text="Quitter",
    font=("Arial", 10, "bold"),
    bg="#858796", fg="white",
    padx=10, pady=5,
    command=fenetre.quit).grid(
    row=0, column=4, padx=8)

# ── Chargement initial ─────────────────────────
charger_profils()
charger_logs()

# ── Lancer ─────────────────────────────────────
fenetre.mainloop()