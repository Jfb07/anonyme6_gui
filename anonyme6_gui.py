#!/usr/bin/env python3

import fitz
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Zones fixes à anonymiser (coordonnées PDF)
RECTANGLES = [
    (9, 10, 516, 123),
    (22, 133, 222, 700),
    (23, 703, 577, 787)
]

def anonymize_ultra_secure(input_path):
    base, ext = os.path.splitext(input_path)
    output_path = f"{base}_anonyme{ext}"

    doc = fitz.open(input_path)

    for page in doc:
        for r in RECTANGLES:
            rect = fitz.Rect(r)
            page.add_redact_annot(rect, fill=(1, 0, 0))

        page.apply_redactions()

    # Suppression métadonnées
    try:
        doc.set_metadata({})
    except:
        pass

    # Suppression pièces jointes
    try:
        while doc.embfile_count() > 0:
            doc.embfile_del(0)
    except:
        pass

    # Sauvegarde avec nettoyage maximal
    doc.save(output_path, garbage=4, clean=True, deflate=True)
    doc.close()

    return output_path


def select_file():
    path = filedialog.askopenfilename(
        title="Sélectionner un PDF",
        filetypes=[("Fichiers PDF", "*.pdf")]
    )
    if path:
        entry_path.delete(0, tk.END)
        entry_path.insert(0, path)


def select_folder():
    path = filedialog.askdirectory(title="Sélectionner un dossier")
    if path:
        entry_path.delete(0, tk.END)
        entry_path.insert(0, path)


def process():
    path = entry_path.get()

    if not path or not os.path.exists(path):
        messagebox.showerror("Erreur", "Chemin invalide.")
        return

    try:
        if os.path.isfile(path):
            progress["value"] = 0
            root.update_idletasks()
            anonymize_ultra_secure(path)
            progress["value"] = 100
            messagebox.showinfo("Succès", "Fichier anonymisé.")
            progress["value"] = 0

        elif os.path.isdir(path):
            pdf_files = [f for f in os.listdir(path) if f.lower().endswith(".pdf")]
            total = len(pdf_files)

            if total == 0:
                messagebox.showwarning("Info", "Aucun PDF trouvé.")
                return

            for i, filename in enumerate(pdf_files):
                full_path = os.path.join(path, filename)
                anonymize_ultra_secure(full_path)
                progress["value"] = ((i + 1) / total) * 100
                root.update_idletasks()

            messagebox.showinfo("Succès", f"{total} fichiers anonymisés.")
            progress["value"] = 0

    except Exception as e:
        messagebox.showerror("Erreur", str(e))


# -------- Interface --------

root = tk.Tk()
root.title("Anonymisation PDF Ultra Sécurisée")
root.geometry("560x230")
root.resizable(False, False)

tk.Label(root, text="Fichier ou dossier :").pack(pady=(15, 5))

entry_path = tk.Entry(root, width=75)
entry_path.pack(pady=5)

frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=5)

tk.Button(frame_buttons, text="Choisir PDF", command=select_file).pack(side=tk.LEFT, padx=5)
tk.Button(frame_buttons, text="Choisir dossier", command=select_folder).pack(side=tk.LEFT, padx=5)

tk.Button(root, text="Anonymiser (sécurisé)", command=process, bg="red", fg="white").pack(pady=10)

progress = ttk.Progressbar(root, orient="horizontal", length=450, mode="determinate")
progress.pack(pady=10)

root.mainloop()