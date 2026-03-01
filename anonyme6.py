#!/usr/bin/env python3

import fitz  # PyMuPDF
import os
import sys

# Zones à supprimer définitivement (coordonnées fixes)
RECTANGLES = [
    (9, 10, 516, 123),
    (22, 133, 222, 700),
    (23, 703, 577, 787)
]

def anonymize_ultra_secure(input_path):
    if not os.path.exists(input_path):
        print("Fichier introuvable.")
        sys.exit(1)

    base, ext = os.path.splitext(input_path)
    output_path = f"{base}_anonyme{ext}"

    doc = fitz.open(input_path)

    # 1️⃣ Redaction irréversible
    for page in doc:
        for r in RECTANGLES:
            rect = fitz.Rect(r)
            page.add_redact_annot(rect, fill=(1, 0, 0))

        # Compatible toutes versions
        page.apply_redactions()

    # 2️⃣ Suppression métadonnées
    try:
        doc.set_metadata({})
    except Exception:
        pass

    # 3️⃣ Suppression pièces jointes éventuelles
    try:
        while doc.embfile_count() > 0:
            doc.embfile_del(0)
    except Exception:
        pass

    # 4️⃣ Sauvegarde avec nettoyage maximal
    doc.save(
        output_path,
        garbage=4,   # nettoyage profond objets supprimés
        clean=True,  # nettoyage structure interne
        deflate=True # recompression
    )

    doc.close()

    print("PDF ultra sécurisé créé :", output_path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage : python3 anonyme_secure_compatible.py fichier.pdf")
        sys.exit(1)

    anonymize_ultra_secure(sys.argv[1])