import tkinter as tk
from tkinter import messagebox

def dire_hello():
    messagebox.showinfo("Message", "Hello World ! Ça marche !")


root = tk.Tk()
root.title("Mon Projet")
root.geometry("300x200")


label = tk.Label(root, text="Bienvenue dans mon app", pady=20)
label.pack()


btn = tk.Button(root, text="Connexion", command=dire_hello, bg="blue", fg="white")
btn.pack(pady=10)

root.mainloop()