# -*- coding: utf-8 -*-
"""Ajoute les signets (table des matières PDF) et les métadonnées au guide."""

import os
from pathlib import Path

import pymupdf

PDF = Path(r"F:\GEOMATIQUE\PROJETDJAnGO\docs\Guide_Django_SIG_Sante_Thies.pdf")

CHAPTERS = [
    ("01", "Le projet en un coup d'œil"),
    ("02", "manage.py : le point d'entrée"),
    ("03", "settings.py : la configuration"),
    ("04", "Les URLs : router les requêtes"),
    ("05", "Les modèles et l'ORM"),
    ("06", "Les migrations"),
    ("07", "L'interface d'administration"),
    ("08", "Les formulaires"),
    ("09", "Les vues"),
    ("10", "Les templates"),
    ("11", "Les fichiers statiques"),
    ("12", "WSGI, ASGI et mise en production"),
    ("13", "Parcours complet d'une requête"),
    ("14", "La base de données du projet"),
    ("15", "Commandes Django du quotidien"),
    ("16", "Erreurs et points à corriger"),
    ("17", "Exercices pour progresser"),
    ("A", "Annexe : code source complet"),
]

doc = pymupdf.open(PDF)
texts = [p.get_text() for p in doc]

toc = []
missing = []
for num, title in CHAPTERS:
    pages = [i + 1 for i, txt in enumerate(texts) if title in txt and i > 1]
    if not pages:
        missing.append(title)
        continue
    toc.append([1, f"{num} · {title}", pages[0]])

if missing:
    raise SystemExit(f"Titres introuvables : {missing}")

doc.set_toc(toc)
doc.set_metadata(
    {
        "title": "Comprendre Django — Lecture commentée du projet SIG Santé Thiès",
        "author": "Guide pédagogique",
        "subject": "Django 5.2, MVT, ORM, vues, templates, formulaires, migrations",
        "keywords": "Django, Python, MVT, ORM, migrations, templates, SIG, santé, Thiès",
        "creator": "Django 5.2.19 · Python 3.11",
    }
)

tmp = PDF.with_suffix(".tmp.pdf")
doc.save(tmp, garbage=3, deflate=True)
doc.close()
os.replace(tmp, PDF)

check = pymupdf.open(PDF)
print(f"pages : {check.page_count}")
print(f"signets : {len(check.get_toc())}")
print(f"taille : {PDF.stat().st_size / 1024 / 1024:.2f} Mo")
for entry in check.get_toc()[:5]:
    print("  ", entry)
