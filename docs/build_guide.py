#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Génère le guide pédagogique Django au format HTML (puis PDF via Edge)."""

import textwrap
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import (
    BashLexer,
    CssLexer,
    DjangoLexer,
    HtmlLexer,
    PythonLexer,
    TextLexer,
)

ROOT = Path(r"F:\GEOMATIQUE\PROJETDJAnGO")
HERE = Path(__file__).resolve().parent

LEXERS = {
    "python": PythonLexer,
    "django": DjangoLexer,
    "html": HtmlLexer,
    "css": CssLexer,
    "bash": BashLexer,
    "text": TextLexer,
}

FORMATTER = HtmlFormatter(nowrap=True, style="friendly")
PARTS = []


def code(src, lang="python", title=None):
    """Bloc de code coloré, sans numérotation de lignes."""
    src = textwrap.dedent(src).strip("\n")
    body = highlight(src, LEXERS[lang](), FORMATTER)
    head = f'<div class="code-title">{title}</div>' if title else ""
    return f'<div class="code">{head}<pre>{body}</pre></div>'


def src(rel, lang="python", title=None):
    """Inclut le contenu réel d'un fichier du projet."""
    path = ROOT / rel
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    return code(text, lang, title or rel.replace("\\", "/"))


def sec(num, title, body, cls=""):
    PARTS.append(
        f'<section class="chap {cls}"><h1><span class="num">{num}</span>{title}</h1>{body}</section>'
    )


def note(body, kind="note"):
    icons = {"note": "i", "warn": "!", "tip": "OK"}
    return f'<div class="callout {kind}"><span class="ic">{icons[kind]}</span><div>{body}</div></div>'


def table(headers, rows, widths=None):
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows
    )
    return f'<table>{cols}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
PYGMENTS_CSS = FORMATTER.get_style_defs(".code pre").replace("\n", "\n")

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  font-family: "Segoe UI", Calibri, Arial, sans-serif;
  font-size: 10.2pt; line-height: 1.55; color: #1f2a33; margin: 0;
}
p { margin: 0 0 8px; text-align: justify; }
strong { color: #0b3d49; }
a { color: #087f8c; text-decoration: none; }
ul, ol { margin: 4px 0 10px; padding-left: 20px; }
li { margin-bottom: 3px; }
h1 {
  font-size: 20pt; color: #0b4f5c; margin: 0 0 6px;
  padding: 0 0 8px; border-bottom: 3px solid #087f8c;
  page-break-before: always; page-break-after: avoid;
}
h1 .num {
  display: inline-block; background: #087f8c; color: #fff;
  font-size: 12pt; padding: 3px 9px; border-radius: 5px;
  margin-right: 12px; vertical-align: 3px; font-weight: 600;
}
h2 {
  font-size: 13pt; color: #087f8c; margin: 18px 0 6px;
  page-break-after: avoid;
}
h3 { font-size: 11pt; color: #123b52; margin: 13px 0 4px; page-break-after: avoid; }
.lead { font-size: 11pt; color: #44586a; margin-bottom: 12px; }

/* ---- Couverture ---- */
.cover {
  height: 250mm; page-break-after: always; display: flex; flex-direction: column;
  justify-content: center; padding-left: 6mm;
}
.cover .band { width: 34mm; height: 5px; background: #087f8c; margin-bottom: 22px; }
.cover .tag {
  font-size: 9.5pt; letter-spacing: 3px; color: #087f8c; font-weight: 700;
  text-transform: uppercase; margin-bottom: 16px;
}
.cover-title { font-size: 42pt; line-height: 1.05; color: #0b3d49; margin: 0 0 12px; font-weight: 700; }
.cover-sub { font-size: 14pt; color: #3c586b; margin: 0 0 26px; line-height: 1.4; }
.cover-line { width: 100%; height: 1px; background: #d5e3e7; margin: 10px 0 22px; }
.cover-list { list-style: none; padding: 0; margin: 0 0 34px; }
.cover-list li {
  font-size: 11pt; color: #2b4657; padding: 6px 0 6px 22px; position: relative;
}
.cover-list li:before {
  content: ""; position: absolute; left: 0; top: 15px;
  width: 7px; height: 7px; background: #087f8c; border-radius: 50%;
}
.cover-meta { font-size: 9.5pt; color: #67808f; line-height: 1.9; border-top: 1px solid #d5e3e7; padding-top: 14px; }
.cover-meta b { color: #0b4f5c; }

/* ---- Sommaire ---- */
.toc-wrap { page-break-after: always; }
.toc-wrap h2 { margin-top: 0; }
ol.toc { list-style: none; padding: 0; margin: 8px 0 0; counter-reset: t; }
ol.toc li {
  counter-increment: t; display: flex; gap: 12px; align-items: baseline;
  padding: 7px 2px; border-bottom: 1px dotted #cfdde3; font-size: 10.4pt;
}
ol.toc li .n {
  color: #087f8c; font-weight: 700; font-family: Consolas, monospace;
  min-width: 22px; font-size: 9.5pt;
}
ol.toc li .t { color: #1f2a33; }
ol.toc li .p { color: #8aa1ae; font-size: 10pt; margin-left: auto; }

/* ---- Blocs de code ---- */
.code { margin: 9px 0 13px; page-break-inside: avoid; }
.code-title {
  background: #e8f2f3; border: 1px solid #cfe2e5; border-bottom: none;
  padding: 4px 10px; font-family: Consolas, "Cascadia Mono", monospace;
  font-size: 8.3pt; color: #0b4f5c; border-radius: 6px 6px 0 0; font-weight: 600;
}
.code pre {
  font-family: Consolas, "Cascadia Mono", "Courier New", monospace;
  font-size: 8.5pt; line-height: 1.45; margin: 0; padding: 9px 11px;
  white-space: pre-wrap; word-break: break-word;
  background: #f8fafb; border: 1px solid #dbe6ea; border-radius: 6px;
  color: #1f2a33;
}
.code-title + pre { border-radius: 0 0 6px 6px; }

/* ---- Encadrés ---- */
.callout {
  display: flex; gap: 10px; align-items: flex-start;
  padding: 9px 12px; margin: 10px 0; border-radius: 0 6px 6px 0;
  font-size: 9.6pt; page-break-inside: avoid;
}
.callout .ic {
  flex: 0 0 auto; width: 18px; height: 18px; border-radius: 50%;
  color: #fff; font-weight: 700; font-size: 9pt; text-align: center;
  line-height: 18px; margin-top: 1px;
}
.callout p:last-child { margin-bottom: 0; }
.callout.note { background: #eef6fb; border-left: 4px solid #2b7bb9; }
.callout.note .ic { background: #2b7bb9; font-style: italic; font-family: Georgia, serif; }
.callout.warn { background: #fdf2ec; border-left: 4px solid #c05621; }
.callout.warn .ic { background: #c05621; }
.callout.tip { background: #eef7ef; border-left: 4px solid #2f855a; }
.callout.tip .ic { background: #2f855a; font-size: 7pt; }

/* ---- Tableaux ---- */
table {
  width: 100%; border-collapse: collapse; margin: 8px 0 13px;
  font-size: 9.1pt; page-break-inside: avoid;
}
th {
  background: #0b4f5c; color: #fff; text-align: left;
  padding: 6px 8px; font-weight: 600; font-size: 8.9pt;
}
td { padding: 5px 8px; border-bottom: 1px solid #dde7eb; vertical-align: top; }
tbody tr:nth-child(even) { background: #f6fafb; }
td code, p code, li code {
  font-family: Consolas, monospace; font-size: 8.8pt;
  background: #eef3f5; padding: 1px 4px; border-radius: 3px; color: #0b4f5c;
}

/* ---- Schémas ---- */
.flow {
  display: flex; gap: 6px; align-items: stretch; margin: 12px 0;
  page-break-inside: avoid; flex-wrap: wrap;
}
.flow .box {
  flex: 1 1 0; min-width: 80px; background: #f2f8f9; border: 1px solid #cfe2e5;
  border-radius: 6px; padding: 8px 6px; text-align: center; font-size: 8.4pt;
  color: #123b52;
}
.flow .box b { display: block; color: #0b4f5c; font-size: 9pt; }
.flow .ar { display: flex; align-items: center; color: #087f8c; font-weight: 700; font-size: 12pt; }

pre.tree {
  font-family: Consolas, monospace; font-size: 8.8pt; line-height: 1.5;
  background: #f8fafb; border: 1px solid #dbe6ea; border-left: 4px solid #087f8c;
  border-radius: 6px; padding: 12px 14px; margin: 10px 0;
  page-break-inside: avoid; white-space: pre;
}
.split { display: flex; gap: 14px; }
.split > div { flex: 1; }
.kicker { font-size: 8.5pt; text-transform: uppercase; letter-spacing: 1.5px; color: #7c95a3; margin: 0 0 2px; }
.small { font-size: 9pt; color: #5c7484; }
.center { text-align: center; }
hr.soft { border: none; border-top: 1px solid #dde7eb; margin: 16px 0; }
.pagebreak { page-break-after: always; }
"""


def latex_escape(text):
    return text


# ===========================================================================
# COUVERTURE
# ===========================================================================
PARTS.append(
    """
<div class="cover">
  <div class="band"></div>
  <div class="tag">Guide pédagogique · Django 5.2</div>
  <div class="cover-title">Comprendre<br>Django</div>
  <div class="cover-sub">Lecture commentée du projet <strong>SIG Santé Thiès</strong><br>
  du code source au cycle complet d'une requête</div>
  <div class="cover-line"></div>
  <ul class="cover-list">
    <li>Architecture MVT et rôle de chaque fichier</li>
    <li>Modèles, ORM et migrations expliqués ligne par ligne</li>
    <li>URLs, vues, formulaires, templates et fichiers statiques</li>
    <li>Parcours complet d'une requête HTTP, de la saisie à l'affichage</li>
    <li>Erreurs à corriger et exercices progressifs</li>
  </ul>
  <div class="cover-meta">
    <b>Projet</b> &nbsp;mon_projet &nbsp;·&nbsp; mon_application<br>
    <b>Technologies</b> &nbsp;Django 5.2.19 &nbsp;·&nbsp; Python 3.11 &nbsp;·&nbsp; SQLite &nbsp;·&nbsp; Bootstrap 5<br>
    <b>Document</b> &nbsp;généré le 13 novembre 2026
  </div>
</div>
"""
)

# ===========================================================================
# SOMMAIRE
# ===========================================================================
TOC = [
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
PAGES = {
    "01": 3, "02": 4, "03": 5, "04": 7, "05": 9, "06": 11,
    "07": 13, "08": 14, "09": 16, "10": 19, "11": 24, "12": 26,
    "13": 28, "14": 29, "15": 31, "16": 32, "17": 34, "A": 37,
}
toc_rows = "".join(
    f'<li><span class="n">{n}</span><span class="t">{t}</span>'
    f'<span class="p">{PAGES[n]}</span></li>'
    for n, t in TOC
)
PARTS.append(
    f"""
<div class="toc-wrap">
  <h1 style="page-break-before:auto"><span class="num">0</span>Sommaire</h1>
  <p class="lead">Chaque chapitre analyse un fichier du projet, explique les notions Django
  qu'il met en jeu, puis propose une version améliorée lorsque c'est utile.
  La colonne de droite indique la page correspondante.</p>
  <ol class="toc">{toc_rows}</ol>
  <div class="callout note" style="margin-top:26px">
    <span class="ic">i</span>
    <div><b>Comment lire ce guide ?</b> Les chapitres 1 à 4 donnent les fondations.
    Les chapitres 5 à 12 suivent l'ordre naturel d'une requête Django.
    Les chapitres 13 à 17 consolident les acquis avec des exercices.
    L'annexe reproduit l'intégralité du code du projet.</div>
  </div>
</div>
"""
)

# ===========================================================================
# 1. VUE D'ENSEMBLE
# ===========================================================================
sec(
    "01",
    "Le projet en un coup d'œil",
    """
<p class="lead">Un projet Django se compose toujours de deux niveaux : un <b>projet</b>
(la configuration globale) et une ou plusieurs <b>applications</b> (les fonctionnalités métier).
Ici, <code>mon_projet</code> contient la configuration et <code>mon_application</code> contient le code
métier : catégories d'établissements de santé et établissements eux-mêmes.</p>

<h2>1.1 Arborescence commentée</h2>
<pre class="tree">PROJETDJAnGO/
├── manage.py                  <span style="color:#8aa1ae"># lance les commandes Django</span>
├── db.sqlite3                 <span style="color:#8aa1ae"># base de données SQLite (données réelles)</span>
├── mon_projet/                <span style="color:#8aa1ae"># LE PROJET : configuration</span>
│   ├── settings.py            <span style="color:#8aa1ae"># réglages globaux</span>
│   ├── urls.py                <span style="color:#8aa1ae"># table de routage racine</span>
│   ├── wsgi.py                <span style="color:#8aa1ae"># point d'entrée serveur synchrone</span>
│   └── asgi.py                <span style="color:#8aa1ae"># point d'entrée serveur asynchrone</span>
└── mon_application/           <span style="color:#8aa1ae"># L'APPLICATION : le métier</span>
    ├── models.py              <span style="color:#8aa1ae"># tables de la base (Categorie, Etablissement)</span>
    ├── views.py               <span style="color:#8aa1ae"># logique des pages</span>
    ├── forms.py               <span style="color:#8aa1ae"># formulaire de création</span>
    ├── urls.py                <span style="color:#8aa1ae"># routes propres à l'application</span>
    ├── admin.py               <span style="color:#8aa1ae"># modèles exposés dans /admin/</span>
    ├── apps.py                <span style="color:#8aa1ae"># configuration de l'application</span>
    ├── tests.py               <span style="color:#8aa1ae"># tests automatisés</span>
    ├── migrations/            <span style="color:#8aa1ae"># historique des modifications de la base</span>
    ├── templates/             <span style="color:#8aa1ae"># pages HTML</span>
    └── static/                <span style="color:#8aa1ae"># CSS et images</span></pre>

<h2>1.2 Le pattern MVT</h2>
<p>Django reprend le principe <b>MVC</b> (Modèle–Vue–Contrôleur) sous le nom <b>MVT</b>.
La différence principale : Django gère lui-même la partie « contrôleur » grâce à son
<i>URL dispatcher</i> ; ce que l'on appelle « vue » est la fonction qui prépare la réponse.</p>
""" + table(
        ["Couche MVT", "Fichier du projet", "Rôle", "Équivalent MVC"],
        [
            ["<b>Model</b>", "<code>models.py</code>", "Décrit les tables et les relations ; l'ORM traduit le Python en SQL.", "Modèle"],
            ["<b>View</b>", "<code>views.py</code>", "Reçoit la requête, interroge les modèles, choisit le template et construit la réponse.", "Contrôleur"],
            ["<b>Template</b>", "<code>templates/*.html</code>", "Présente les données en HTML avec le langage de gabarit Django.", "Vue"],
            ["<i>(dispatcher)</i>", "<code>urls.py</code>", "Associe une URL à une vue.", "Routeur"],
        ],
        ["13%", "25%", "42%", "20%"],
    ) + """
<div class="flow">
  <div class="box"><b>Navigateur</b>requête HTTP</div><div class="ar">→</div>
  <div class="box"><b>urls.py</b>choisit la vue</div><div class="ar">→</div>
  <div class="box"><b>views.py</b>logique</div><div class="ar">→</div>
  <div class="box"><b>models.py</b>ORM ↔ SQLite</div><div class="ar">→</div>
  <div class="box"><b>template</b>HTML + contexte</div><div class="ar">→</div>
  <div class="box"><b>Réponse</b>HTML au navigateur</div>
</div>

<h2>1.3 Les deux commandes à connaître</h2>
""" + code(
        """
# démarrer le serveur de développement (http://127.0.0.1:8000/)
python manage.py runserver

# créer les tables / appliquer les migrations
python manage.py migrate
""",
        "bash",
        "terminal",
    ) + note(
        "Le serveur <code>runserver</code> recharge automatiquement le code à chaque sauvegarde. "
        "Il ne doit <b>jamais</b> être utilisé en production : il n'est ni sécurisé ni performant.",
        "warn",
    ),
)

# ===========================================================================
# 2. MANAGE.PY
# ===========================================================================
sec(
    "02",
    "manage.py : le point d'entrée",
    src("manage.py", "python", "manage.py") + """
<p><code>manage.py</code> est un simple script : il déclare quel fichier de réglages utiliser,
puis délègue tout le travail à Django. Vous n'avez presque jamais besoin de le modifier.</p>
""" + table(
        ["Ligne", "Ce qu'elle fait"],
        [
            ["<code>os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mon_projet.settings')</code>",
             "Indique à Django où trouver la configuration. C'est le lien entre le script et <code>mon_projet/settings.py</code>."],
            ["<code>from django.core.management import execute_from_command_line</code>",
             "Importe le moteur de commandes (<code>runserver</code>, <code>migrate</code>, <code>shell</code>…). L'import est placé dans un <code>try</code> pour afficher un message clair si Django n'est pas installé."],
            ["<code>execute_from_command_line(sys.argv)</code>",
             "Transmet les arguments tapés dans le terminal (<code>sys.argv</code>) au moteur Django."],
            ["<code>if __name__ == '__main__':</code>",
             "Garantit que <code>main()</code> ne s'exécute que si le fichier est lancé directement."],
        ],
        ["42%", "58%"],
    ) + note(
        "Le nom <code>mon_projet.settings</code> doit correspondre exactement au dossier et au fichier. "
        "Si vous renommez le dossier du projet, pensez à mettre à jour cette ligne, "
        "<code>ROOT_URLCONF</code>, <code>WSGI_APPLICATION</code> et <code>ASGI_APPLICATION</code>.",
        "tip",
    ),
)

# ===========================================================================
# 3. SETTINGS
# ===========================================================================
sec(
    "03",
    "settings.py : la configuration",
    """
<p class="lead">Tout le comportement du site est piloté depuis ce fichier : applications installées,
base de données, langues, sécurité, templates. On ne le lit pas de haut en bas comme un script :
c'est un ensemble de <b>constantes</b> que Django consulte au démarrage.</p>

<h2>3.1 Les réglages de sécurité</h2>
""" + code(
        """
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-t&om2rzdbyd+uiig2=-uc!e3^5)ds$3*8rek$%a17uvt!9e_45'
DEBUG = True
ALLOWED_HOSTS = []
""",
        "python",
        "mon_projet/settings.py (extrait)",
    ) + table(
        ["Réglage", "Rôle", "Ici"],
        [
            ["<code>BASE_DIR</code>", "Chemin absolu de la racine du projet. Sert à construire des chemins fiables (<code>BASE_DIR / 'db.sqlite3'</code>).", "calculé automatiquement"],
            ["<code>SECRET_KEY</code>", "Clé secrète utilisée pour signer les cookies, sessions et jetons CSRF.", "clé de développement, à régénérer en production"],
            ["<code>DEBUG</code>", "Affiche les pages d'erreur détaillées et sert les fichiers statiques en développement.", "<code>True</code> : jamais en production"],
            ["<code>ALLOWED_HOSTS</code>", "Liste des noms de domaine autorisés à servir le site.", "vide : accepté uniquement en local avec DEBUG"],
        ],
        ["20%", "55%", "25%"],
    ) + note(
        "Si vous publiez ce projet, remplacez <code>SECRET_KEY</code> par une valeur générée aléatoirement, "
        "passez <code>DEBUG = False</code> et renseignez <code>ALLOWED_HOSTS = ['mon-domaine.sn']</code>. "
        "Laisser <code>DEBUG = True</code> expose le code source et les réglages en cas d'erreur.",
        "warn",
    ) + """
<h2>3.2 Applications installées</h2>
""" + code(
        """
INSTALLED_APPS = [
    'django.contrib.admin',          # interface /admin/
    'django.contrib.auth',           # utilisateurs, groupes, permissions
    'django.contrib.contenttypes',   # socle commun à auth et admin
    'django.contrib.sessions',       # sessions (panier, connexion…)
    'django.contrib.messages',       # messages flash ("Créé avec succès")
    'django.contrib.staticfiles',    # gestion des fichiers statiques
    'mon_application',               # ← notre application métier
    'django_bootstrap5',             # balises {% bootstrap_css %} etc.
]
""",
        "python",
        "mon_projet/settings.py (extrait)",
    ) + """
<p>Chaque application ajoutée ici peut fournir des modèles, des migrations, des templates,
des fichiers statiques et des commandes. C'est ce qui rend <code>django_bootstrap5</code> utilisable
dans les templates : sans cette ligne, <code>{% load django_bootstrap5 %}</code> échouerait.</p>

<h2>3.3 Middleware : la chaîne de traitement</h2>
<p>Les <i>middlewares</i> sont des couches traversées par chaque requête (dans l'ordre de la liste)
puis par chaque réponse (dans l'ordre inverse).</p>
""" + table(
        ["Middleware", "Ce qu'il apporte au projet"],
        [
            ["<code>SecurityMiddleware</code>", "En-têtes de sécurité (HTTPS, HSTS, nosniff…)."],
            ["<code>SessionMiddleware</code>", "Active <code>request.session</code>."],
            ["<code>CommonMiddleware</code>", "Ajoute un slash final si nécessaire (<code>APPEND_SLASH</code>)."],
            ["<code>CsrfViewMiddleware</code>", "Vérifie le jeton <code>{% csrf_token %}</code> sur les formulaires POST."],
            ["<code>AuthenticationMiddleware</code>", "Rend <code>request.user</code> disponible dans les vues et templates."],
            ["<code>MessageMiddleware</code>", "Active le système de messages flash."],
            ["<code>XFrameOptionsMiddleware</code>", "Protège contre le <i>clickjacking</i>."],
        ],
        ["33%", "67%"],
    ) + """
<h2>3.4 Templates</h2>
""" + code(
        """
TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [],            # dossiers de templates globaux (vide ici)
    'APP_DIRS': True,      # cherche dans <app>/templates/
    'OPTIONS': {
        'context_processors': [
            'django.template.context_processors.request',
            'django.contrib.auth.context_processors.auth',
            'django.contrib.messages.context_processors.messages',
        ],
    },
}]
""",
        "python",
        "mon_projet/settings.py (extrait)",
    ) + note(
        "<code>APP_DIRS: True</code> est ce qui permet à Django de trouver "
        "<code>mon_application/templates/Home.html</code>. Le processeur <code>request</code> injecte la variable "
        "<code>request</code> dans chaque template ; <code>auth</code> ajoute <code>user</code> et <code>perms</code> ; "
        "<code>messages</code> ajoute <code>messages</code>.",
        "tip",
    ) + """
<h2>3.5 Base de données, langues et fichiers statiques</h2>
""" + code(
        """
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',   # SQLite : un simple fichier
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

LANGUAGE_CODE = 'en-us'    # à passer à 'fr-fr'
TIME_ZONE = 'UTC'          # à passer à 'Africa/Dakar'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
""",
        "python",
        "mon_projet/settings.py (extrait)",
    ) + """
<p>Pour un site sénégalais, ces deux lignes méritent d'être adaptées :</p>
""" + code(
        """
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Dakar'
""",
        "python",
        "réglages recommandés",
    ) + note(
        "<code>DEFAULT_AUTO_FIELD = 'BigAutoField'</code> signifie que chaque modèle reçoit automatiquement "
        "une clé primaire <code>id</code> de type entier 64 bits. C'est la valeur par défaut depuis Django 3.2.",
        "note",
    ),
)

# ===========================================================================
# 4. URLS
# ===========================================================================
sec(
    "04",
    "Les URLs : router les requêtes",
    """
<p class="lead">Le fichier <code>urls.py</code> est la table de routage du site. Pour chaque URL,
Django cherche la première règle qui correspond, puis appelle la vue associée.</p>

<h2>4.1 Le routage racine</h2>
""" + src("mon_projet/urls.py", "python", "mon_projet/urls.py") + """
<p>Deux routes seulement au niveau racine :</p>
""" + table(
        ["URL demandée", "Traitement"],
        [
            ["<code>/admin/</code>", "Interface d'administration fournie par Django."],
            ["<code>/mon_application/…</code>", "<code>include()</code> délègue au fichier <code>mon_application/urls.py</code> : le préfixe est retiré avant la suite du routage."],
        ],
        ["35%", "65%"],
    ) + note(
        "<code>include()</code> permet de découper le routage par application. C'est fortement recommandé : "
        "chaque application reste autonome et réutilisable dans un autre projet.",
        "tip",
    ) + """
<h2>4.2 Les routes de l'application</h2>
""" + src("mon_application/urls.py", "python", "mon_application/urls.py") + """
<p>La fonction <code>path()</code> accepte quatre informations : le motif d'URL, la vue, un nom,
et éventuellement des arguments supplémentaires. Le tableau ci-dessous montre la traduction concrète
des quatre routes, préfixe <code>/mon_application/</code> inclus.</p>
""" + table(
        ["Motif", "URL complète", "Vue appelée", "Nom (pour <code>{% url %}</code>)"],
        [
            ["<code>''</code>", "<code>/mon_application/</code>", "<code>views.Home</code>", "<code>Home</code>"],
            ["<code>'etablissements/'</code>", "<code>/mon_application/etablissements/</code>", "<code>views.etablissement_list</code>", "<code>etablissement_list</code>"],
            ["<code>'detail_etablissement/&lt;int:id&gt;/'</code>", "<code>/mon_application/detail_etablissement/3/</code>", "<code>views.detail_etablissement</code>", "<code>detail_etablissement</code>"],
            ["<code>'creer_etablissement/'</code>", "<code>/mon_application/creer_etablissement/</code>", "<code>views.creer_etablissement</code>", "<code>creer_etablissement</code>"],
        ],
        ["37%", "33%", "18%", "12%"],
    ) + """
<h2>4.3 Les convertisseurs de chemin</h2>
""" + table(
        ["Convertisseur", "Accepte", "Exemple"],
        [
            ["<code>&lt;int:id&gt;</code>", "un ou plusieurs chiffres (0 inclus)", "<code>/detail/42/</code>"],
            ["<code>&lt;str:nom&gt;</code>", "tout texte sans <code>/</code> (défaut)", "<code>/categorie/hopital/</code>"],
            ["<code>&lt;slug:slug&gt;</code>", "lettres, chiffres, tirets et underscores", "<code>/hopital-regional/</code>"],
            ["<code>&lt;uuid:cle&gt;</code>", "un UUID", "<code>/objet/550e8400-…/</code>"],
            ["<code>&lt;path:chemin&gt;</code>", "texte pouvant contenir des <code>/</code>", "<code>/fichiers/a/b.pdf</code>"],
        ],
        ["26%", "44%", "30%"],
    ) + code(
        """
# La conversion est automatique : id arrive en int dans la vue,
# donc aucune conversion manuelle avec int() n'est nécessaire.
def detail_etablissement(request, id):
    ...
""",
        "python",
        "conséquence dans views.py",
    ) + """
<h2>4.4 Nommer les routes : l'envers du décor</h2>
<p>Le troisième argument <code>name=</code> ne sert pas au navigateur mais au code : il permet de
construire une URL à partir de son nom. Ainsi, si demain l'URL change, tous les liens continuent de fonctionner.</p>
""" + code(
        """
{# dans un template : Django appelle reverse('detail_etablissement', args=[3]) #}
<a href="{% url 'detail_etablissement' etablissement.id %}">Voir</a>

# dans une vue Python
from django.urls import reverse
url = reverse('etablissement_list')          # '/mon_application/etablissements/'
""",
        "django",
        "deux façons de construire une URL",
    ) + note(
        "Le nom <code>Home</code> (avec une majuscule) fonctionne, mais la convention Django est d'utiliser "
        "des noms en minuscules et en <i>snake_case</i> : <code>home</code>, <code>etablissement_list</code>. "
        "De même, une vue s'écrit traditionnellement <code>home</code> et non <code>Home</code>.",
        "warn",
    ) + """
<h2>4.5 Le slash final</h2>
<p>Toutes les routes se terminent par <code>/</code>. <code>CommonMiddleware</code> redirige automatiquement
<code>/mon_application/etablissements</code> vers <code>/mon_application/etablissements/</code> (redirection 301).
Sans ce slash dans le motif, l'URL inverse ne correspondrait pas.</p>
""",
)

# ===========================================================================
# 5. MODELES / ORM
# ===========================================================================
sec(
    "05",
    "Les modèles et l'ORM",
    """
<p class="lead">Un modèle est une <b>classe Python qui décrit une table SQL</b>. Django crée la table,
les colonnes et les contraintes à partir de cette classe : c'est l'<b>ORM</b>
(<i>Object-Relational Mapping</i>). On manipule des objets Python, jamais du SQL à la main.</p>

<h2>5.1 Le fichier models.py</h2>
""" + src("mon_application/models.py", "python", "mon_application/models.py") + """
<h2>5.2 Lecture ligne par ligne</h2>
""" + table(
        ["Élément", "Signification"],
        [
            ["<code>class Categorie(models.Model)</code>",
             "Hériter de <code>models.Model</code> transforme la classe en modèle Django. La table créée s'appellera <code>mon_application_categorie</code> (application + nom du modèle en minuscules)."],
            ["<code>nom = models.CharField(max_length=100, unique=True)</code>",
             "Colonne texte de 100 caractères maximum, avec contrainte d'unicité : impossible d'avoir deux catégories du même nom."],
            ["<code>class Meta: ordering = ['nom']</code>",
             "Options du modèle. Ici, tout <code>Categorie.objects.all()</code> sera trié par nom croissant (équivalent d'un <code>ORDER BY nom</code>)."],
            ["<code>def __str__(self)</code>",
             "Représentation lisible de l'objet : utilisée dans l'admin, les listes déroulantes et le shell. Sans elle, Django affiche <code>Categorie object (1)</code>."],
            ["<code>class Etablissement(models.Model)</code>",
             "Seconde table, <code>mon_application_etablissement</code>, avec une clé primaire <code>id</code> implicite."],
            ["<code>nom = models.CharField(max_length=180)</code>",
             "Nom de l'établissement (180 caractères, pas d'unicité : deux établissements peuvent porter le même nom)."],
            ["<code>categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)</code>",
             "Relation <b>plusieurs-à-un</b> : plusieurs établissements peuvent appartenir à une même catégorie. Django crée une colonne <code>categorie_id</code> qui pointe vers la clé primaire de <code>Categorie</code>."],
            ["<code>f'{self.nom} - {self.categorie}'</code>",
             "Affiche « Nom - Catégorie » ; <code>self.categorie</code> appelle automatiquement le <code>__str__</code> de la catégorie."],
        ],
        ["47%", "53%"],
    ) + note(
        "Une clé étrangère n'est pas un simple entier : c'est un <b>objet</b>. "
        "<code>etablissement.categorie</code> renvoie l'instance <code>Categorie</code> complète, "
        "et non son identifiant. L'identifiant brut est accessible via <code>etablissement.categorie_id</code>.",
        "tip",
    ) + """
<h2>5.3 Les types de champs les plus courants</h2>
""" + table(
        ["Champ", "Stocke", "Exemple"],
        [
            ["<code>CharField(max_length=n)</code>", "Texte court avec longueur maximale obligatoire.", "<code>nom</code>, <code>adresse</code>"],
            ["<code>TextField()</code>", "Texte long sans limite raisonnable.", "description, commentaire"],
            ["<code>IntegerField()</code> / <code>PositiveIntegerField()</code>", "Entier (positif ou non).", "nombre de lits"],
            ["<code>DecimalField(max_digits, decimal_places)</code>", "Nombre décimal exact (prix, coordonnées).", "<code>latitude</code>, <code>longitude</code>"],
            ["<code>BooleanField()</code>", "Vrai / faux.", "est_ouvert"],
            ["<code>DateField()</code> / <code>DateTimeField()</code>", "Date et/ou date-heure.", "date_creation"],
            ["<code>EmailField()</code>", "Chaîne validée comme adresse e-mail.", "contact"],
            ["<code>ForeignKey(AutreModele, on_delete=…)</code>", "Relation plusieurs-à-un.", "<code>categorie</code>"],
            ["<code>ManyToManyField(AutreModele)</code>", "Relation plusieurs-à-plusieurs (table intermédiaire).", "services d'un établissement"],
        ],
        ["38%", "40%", "22%"],
    ) + """
<h2>5.4 Le paramètre on_delete</h2>
<p>Il est <b>obligatoire</b> sur toute clé étrangère : il définit ce qui arrive aux établissements
lorsqu'on supprime leur catégorie.</p>
""" + table(
        ["Valeur", "Comportement"],
        [
            ["<code>PROTECT</code> <span class='small'>(choisi ici)</span>", "Interdit la suppression : une <code>ProtectedError</code> est levée tant qu'un établissement utilise la catégorie. C'est le choix le plus sûr."],
            ["<code>CASCADE</code>", "Supprime aussi tous les établissements liés. Dangereux sur des données métier."],
            ["<code>SET_NULL</code>", "Met la clé étrangère à <code>NULL</code> (nécessite <code>null=True</code>)."],
            ["<code>SET_DEFAULT</code>", "Remplace par la valeur par défaut définie sur le champ."],
            ["<code>RESTRICT</code>", "Comme <code>PROTECT</code>, mais autorise la suppression si la relation est supprimée dans la même opération."],
        ],
        ["30%", "70%"],
    ) + note(
        "<code>PROTECT</code> est adapté ici : on ne veut pas effacer des établissements par accident "
        "en supprimant une catégorie depuis l'admin.",
        "tip",
    ) + """
<h2>5.5 Interroger la base avec l'ORM</h2>
""" + code(
        """
# --- Côté Categorie ---
Categorie.objects.all()                       # toutes les catégories, triées par nom
Categorie.objects.count()                     # nombre de catégories
Categorie.objects.create(nom='Clinique')      # INSERT puis retourne l'objet
Categorie.objects.get(nom='Hopital')          # un seul objet ; erreur s'il en existe 0 ou 2
Categorie.objects.filter(nom__icontains='hop')# LIKE '%hop%', insensible à la casse

# --- Côté Etablissement ---
Etablissement.objects.all()
Etablissement.objects.filter(categorie__nom='Hopital')   # double underscore = traversée de relation
Etablissement.objects.exclude(nom__startswith='Pharmacie')
Etablissement.objects.order_by('-nom')[:5]               # 5 derniers par nom décroissant

# --- Relations ---
etab = Etablissement.objects.get(id=1)
etab.categorie                # objet Categorie lié (requête SQL automatique)
etab.categorie.nom            # 'Hopital'
cat = Categorie.objects.get(nom='Hopital')
cat.etablissement_set.all()   # tous les établissements de cette catégorie
""",
        "python",
        "exemples dans python manage.py shell",
    ) + note(
        "<code>filter()</code> renvoie toujours un <i>QuerySet</i> (0, 1 ou plusieurs objets) tandis que "
        "<code>get()</code> exige <b>exactement un</b> résultat. Utilisez <code>get()</code> quand vous cherchez "
        "par clé primaire, <code>filter()</code> pour les listes et les recherches.",
        "warn",
    ) + """
<h2>5.6 Le QuerySet est paresseux</h2>
<p>Un QuerySet n'exécute pas de requête SQL tant qu'on ne l'itère pas. Dans
<code>etablissement_list</code>, la requête est réellement envoyée au moment où le template fait
<code>{% for etablissement in etablissements %}</code>. Cette paresse permet de chaîner les filtres sans coût inutile.</p>
""",
)

# ===========================================================================
# 6. MIGRATIONS
# ===========================================================================
sec(
    "06",
    "Les migrations",
    """
<p class="lead">Les migrations sont l'<b>historique versionné du schéma</b> de la base. Chaque modification
de <code>models.py</code> doit être traduite en fichier de migration, puis appliquée à la base.</p>

<h2>6.1 Le principe</h2>
<div class="flow">
  <div class="box"><b>1. models.py</b>vous modifiez une classe</div><div class="ar">→</div>
  <div class="box"><b>2. makemigrations</b>génère un fichier Python</div><div class="ar">→</div>
  <div class="box"><b>3. migrate</b>exécute le SQL</div><div class="ar">→</div>
  <div class="box"><b>4. base</b>tables à jour</div>
</div>
<p>Le fichier de migration n'est jamais écrit à la main : il est généré par Django, puis versionné
avec le reste du code. Il permet de reconstruire la base à l'identique sur n'importe quelle machine.</p>

<h2>6.2 La migration initiale du projet</h2>
""" + src("mon_application/migrations/0001_initial.py", "python", "mon_application/migrations/0001_initial.py") + """
""" + table(
        ["Élément", "Rôle"],
        [
            ["<code>initial = True</code>", "Marque la première migration de l'application."],
            ["<code>dependencies = []</code>", "Aucune migration ne doit être appliquée avant celle-ci."],
            ["<code>migrations.CreateModel(...)</code>", "Opération qui crée la table et ses colonnes."],
            ["<code>models.BigAutoField(primary_key=True)</code>", "Clé primaire <code>id</code> automatique (voir <code>DEFAULT_AUTO_FIELD</code>)."],
            ["<code>models.ForeignKey(..., to='mon_application.categorie')</code>", "Contrainte de clé étrangère vers la table des catégories."],
            ["<code>django.db.models.deletion.PROTECT</code>", "Reproduit le comportement <code>on_delete</code> du modèle."],
        ],
        ["47%", "53%"],
    ) + """
<h2>6.3 Les commandes</h2>
""" + table(
        ["Commande", "Effet"],
        [
            ["<code>python manage.py makemigrations</code>", "Compare les modèles au dernier état des migrations et génère les fichiers nécessaires dans <code>migrations/</code>."],
            ["<code>python manage.py migrate</code>", "Applique les migrations non encore exécutées et met à jour la table <code>django_migrations</code>."],
            ["<code>python manage.py showmigrations</code>", "Liste les migrations et indique celles qui sont appliquées (croix) ou non."],
            ["<code>python manage.py sqlmigrate mon_application 0001</code>", "Affiche le SQL exact que produira la migration, sans l'exécuter."],
            ["<code>python manage.py makemigrations --empty mon_application</code>", "Crée une migration vide, utile pour une migration de données."],
        ],
        ["49%", "51%"],
    ) + note(
        "<b>Incohérence détectée dans ce projet.</b> Le modèle déclare le champ <code>categorie</code> "
        "(minuscule), mais la migration et la base utilisent <code>Categorie</code> (majuscule). "
        "SQLite étant insensible à la casse des noms de colonnes, le site fonctionne aujourd'hui. "
        "Sur PostgreSQL ou MySQL, les requêtes échoueraient avec « column categorie_id does not exist ». "
        "Correction : lancez <code>python manage.py makemigrations</code>, acceptez le renommage proposé "
        "(<i>Did you rename etablissement.Categorie to etablissement.categorie?</i>), puis <code>migrate</code>.",
        "warn",
    ) + """
<h2>6.4 À retenir</h2>
<ul>
  <li>On ne modifie <b>jamais</b> une migration déjà appliquée en production : on en crée une nouvelle.</li>
  <li>Le dossier <code>migrations/</code> se versionne avec le code, la base <code>db.sqlite3</code> non.</li>
  <li>Après un <code>git pull</code> qui contient de nouvelles migrations : <code>python manage.py migrate</code>.</li>
  <li><code>migrate</code> ne touche pas aux données existantes, sauf si la migration le demande explicitement.</li>
</ul>
""",
)

# ===========================================================================
# 7. ADMIN
# ===========================================================================
sec(
    "07",
    "L'interface d'administration",
    """
<p class="lead">Django fournit gratuitement une interface complète de gestion des données.
Il suffit d'enregistrer un modèle pour pouvoir le consulter, l'ajouter, le modifier et le supprimer
sans écrire une seule ligne de HTML.</p>

<h2>7.1 Le fichier admin.py</h2>
""" + src("mon_application/admin.py", "python", "mon_application/admin.py") + """
<p><code>admin.site.register()</code> expose le modèle dans l'administration. Les deux lignes suffisent
pour obtenir deux entrées de menu, des formulaires de création/modification automatiques et un contrôle
des contraintes (unicité du nom de catégorie, protection des clés étrangères).</p>

<h2>7.2 Créer un compte administrateur</h2>
""" + code(
        """
python manage.py createsuperuser
# username, email (facultatif), password

python manage.py runserver
# puis http://127.0.0.1:8000/admin/
""",
        "bash",
        "terminal",
    ) + """
<h2>7.3 Améliorer l'affichage de l'admin</h2>
<p>Par défaut, l'admin affiche seulement le <code>__str__</code> de chaque objet. On peut ajouter
des colonnes, une recherche et des filtres en quelques lignes :</p>
""" + code(
        """
from django.contrib import admin
from .models import Categorie, Etablissement


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    search_fields = ('nom',)


@admin.register(Etablissement)
class EtablissementAdmin(admin.ModelAdmin):
    list_display = ('nom', 'categorie')
    list_filter = ('categorie',)
    search_fields = ('nom', 'categorie__nom')
    ordering = ('nom',)
""",
        "python",
        "admin.py — version améliorée",
    ) + note(
        "Le décorateur <code>@admin.register</code> remplace <code>admin.site.register</code>. "
        "Les deux formes fonctionnent ; n'utilisez pas les deux en même temps pour le même modèle.",
        "tip",
    ) + """
<p class="small">Les données visibles dans <code>db.sqlite3</code> (catégories « Hopital », « Pharmacie »,
« centre de sante »… et les établissements liés) ont probablement été saisies via cette interface.
C'est le moyen le plus rapide de vérifier que les modèles fonctionnent avant d'écrire des vues.</p>
""",
)

# ===========================================================================
# 8. FORMULAIRES
# ===========================================================================
sec(
    "08",
    "Les formulaires",
    """
<p class="lead">Un formulaire Django a deux responsabilités : <b>générer les champs HTML</b> et
<b>valider les données reçues</b>. C'est la frontière de sécurité entre l'utilisateur et la base.</p>

<h2>8.1 Le fichier forms.py</h2>
""" + src("mon_application/forms.py", "python", "mon_application/forms.py") + """
<h2>8.2 Lecture détaillée</h2>
""" + table(
        ["Élément", "Signification"],
        [
            ["<code>class EtablissementForm(forms.Form)</code>", "Formulaire « classique », indépendant d'un modèle. Les champs sont déclarés un par un."],
            ["<code>nom = forms.CharField(max_length=100, …)</code>", "Champ texte obligatoire, limité à 100 caractères, avec un libellé personnalisé."],
            ["<code>label=…</code>", "Texte affiché devant le champ. Sans <code>label</code>, Django déduirait « Nom » à partir du nom de variable."],
            ["<code>widget=forms.TextInput(attrs={'class': 'form-control'})</code>", "Personnalise le HTML produit : ici, ajout de la classe Bootstrap <code>form-control</code>."],
            ["<code>categorie = forms.ModelChoiceField(queryset=Categorie.objects.all())</code>", "Liste déroulante alimentée par la base : chaque valeur envoyée est un <code>id</code> de catégorie, validé côté serveur."],
            ["<code>forms.Select(...)</code>", "Widget liste déroulante, avec la classe Bootstrap appliquée."],
        ],
        ["46%", "54%"],
    ) + """
<h2>8.3 Formulaire lié ou non lié</h2>
<p>Un formulaire est <b>non lié</b> (<i>unbound</i>) quand il est créé sans données :
il ne fait qu'afficher des champs vides. Il devient <b>lié</b> (<i>bound</i>) quand on lui passe
<code>request.POST</code> : il peut alors se valider.</p>
""" + code(
        """
form = EtablissementForm()                 # non lié  → affichage
form = EtablissementForm(request.POST)     # lié      → validation possible

form.is_valid()      # True / False : déclenche la validation de tous les champs
form.cleaned_data    # dictionnaire des valeurs nettoyées et converties
form.errors          # dictionnaire des messages d'erreur, par champ
form.save()          # uniquement pour un ModelForm
""",
        "python",
        "cycle de vie d'un formulaire",
    ) + note(
        "<b>Ne jamais</b> faire confiance aux données du navigateur. Même si le champ est marqué "
        "<code>required</code> en HTML, l'utilisateur peut contourner le navigateur : seule la validation "
        "Django dans la vue (<code>is_valid()</code>) compte.",
        "warn",
    ) + """
<h2>8.4 Le problème du code actuel</h2>
<p>Avec <code>forms.Form</code>, la vue doit recopier chaque champ dans le modèle à la main :</p>
""" + code(
        """
if form.is_valid():
    nom = form.cleaned_data['nom']
    categorie = form.cleaned_data['categorie']
    etablissement = Etablissement(nom=nom, categorie=categorie)
    etablissement.save()
""",
        "python",
        "views.py — recopie manuelle",
    ) + """
<p>À chaque nouveau champ du modèle, il faudra modifier la vue, le formulaire et le template.
Un <b>ModelForm</b> supprime cette duplication : il lit les champs directement dans le modèle.</p>

<h2>8.5 Version recommandée : ModelForm</h2>
""" + code(
        """
from django import forms
from .models import Etablissement


class EtablissementForm(forms.ModelForm):
    class Meta:
        model = Etablissement
        fields = ('nom', 'categorie')
        labels = {
            'nom': "Nom de l'établissement",
            'categorie': 'Catégorie',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'categorie': forms.Select(attrs={'class': 'form-control'}),
        }
""",
        "python",
        "forms.py — version ModelForm",
    ) + """
<p>La vue se réduit alors à un simple <code>form.save()</code>, qui crée ou met à jour l'objet :</p>
""" + code(
        """
if form.is_valid():
    form.save()
    return redirect('etablissement_list')
""",
        "python",
        "views.py — avec ModelForm",
    ) + """
<h2>8.6 Afficher un formulaire avec Bootstrap</h2>
<p>La classe <code>form-control</code> n'a d'effet que si les styles sont chargés — ce qui est le cas
via <code>django_bootstrap5</code>. Pour un rendu homogène avec les messages d'erreur :</p>
""" + code(
        """
{% load django_bootstrap5 %}
<form method="post">
  {% csrf_token %}
  {% bootstrap_form form %}
  <button type="submit" class="btn btn-primary">Créer</button>
</form>
""",
        "django",
        "creer_etablissement.html — rendu Bootstrap",
    ) + note(
        "<code>{{ form.as_p }}</code> fonctionne sans bibliothèque externe : chaque champ est entouré "
        "d'un paragraphe. Avec <code>django-bootstrap5</code>, <code>{% bootstrap_form form %}</code> "
        "ajoute automatiquement les classes, les libellés et les erreurs.",
        "tip",
    ) + """
<h2>8.7 forms.Form ou ModelForm ?</h2>
""" + table(
        ["", "<code>forms.Form</code>", "<code>ModelForm</code>"],
        [
            ["Champs", "déclarés à la main", "déduits du modèle"],
            ["Enregistrement", "à écrire dans la vue", "<code>form.save()</code>"],
            ["Validation", "types + règles déclarées", "types, longueurs, unicité, clés étrangères"],
            ["Usage typique", "formulaire de contact, recherche, connexion", "création/modification d'un objet en base"],
        ],
        ["22%", "38%", "40%"],
    ) + """
<p>Pour ce projet, <code>ModelForm</code> est le bon choix : le formulaire correspond exactement
au modèle <code>Etablissement</code>.</p>
""",
)

# ===========================================================================
# 9. VUES
# ===========================================================================
sec(
    "09",
    "Les vues",
    """
<p class="lead">Une vue est une fonction (ou une classe) qui reçoit un objet <code>HttpRequest</code>
et renvoie un objet <code>HttpResponse</code>. C'est le cœur de la logique : lire les paramètres,
interroger les modèles, valider, rediriger, choisir un template.</p>

<h2>9.1 Le fichier views.py</h2>
""" + src("mon_application/views.py", "python", "mon_application/views.py") + """
<h2>9.2 Analyse des quatre vues</h2>
""" + table(
        ["Vue", "Ce qu'elle fait", "À retenir"],
        [
            ["<code>etablissement_list</code>", "Récupère tous les établissements et les passe au template sous le nom <code>etablissements</code>.", "<code>objects.all()</code> renvoie un QuerySet évalué dans la boucle du template."],
            ["<code>detail_etablissement(request, id)</code>", "Récupère un établissement par son identifiant et l'affiche.", "L'argument <code>id</code> vient du convertisseur <code>&lt;int:id&gt;</code> : il est déjà un entier."],
            ["<code>Home</code>", "Affiche la page d'accueil, sans données.", "Une vue peut ne transmettre aucun contexte."],
            ["<code>creer_etablissement</code>", "Traite le formulaire en POST, sinon affiche un formulaire vide.", "Le schéma « GET = afficher / POST = traiter » est le standard Django."],
        ],
        ["27%", "43%", "30%"],
    ) + """
<h2>9.3 request et response</h2>
""" + table(
        ["Objet", "Attributs utiles", "Signification"],
        [
            ["<code>request</code>", "<code>method</code>", "<code>'GET'</code> ou <code>'POST'</code>."],
            ["", "<code>GET</code>", "Paramètres d'URL : <code>?q=hopital</code> → <code>request.GET['q']</code>."],
            ["", "<code>POST</code>", "Données du formulaire : <code>request.POST['nom']</code>."],
            ["", "<code>user</code>", "Utilisateur connecté (grâce à <code>AuthenticationMiddleware</code>)."],
            ["", "<code>session</code>", "Données persistantes par visiteur."],
            ["<code>HttpResponse</code>", "<code>content</code>, <code>status_code</code>", "Réponse HTML, JSON, fichier…"],
        ],
        ["16%", "35%", "49%"],
    ) + """
<h2>9.4 render() et redirect()</h2>
""" + code(
        """
from django.shortcuts import render, redirect

# render : combine un template + un contexte → HttpResponse (status 200)
return render(request, 'etablissement_list.html', {'etablissements': etablissements})
# équivalent manuel :
# t = loader.get_template('etablissement_list.html')
# return HttpResponse(t.render({'etablissements': etablissements}, request))

# redirect : renvoie une HttpResponseRedirect (status 302)
return redirect('etablissement_list')
# équivalent : return redirect('/mon_application/etablissements/')
""",
        "python",
        "les deux retours les plus fréquents",
    ) + note(
        "Après un POST réussi, on redirige <b>toujours</b> (motif <i>POST/Redirect/GET</i>) : "
        "cela évite qu'un rafraîchissement du navigateur recrée l'établissement une seconde fois.",
        "tip",
    ) + """
<h2>9.5 Le problème de get() et la solution</h2>
<p><code>Etablissement.objects.get(id=id)</code> lève <code>DoesNotExist</code> si l'objet n'existe pas.
Django affiche alors une erreur 500. Le comportement attendu pour une URL inexistante est une <b>404</b>.</p>
""" + code(
        """
from django.shortcuts import get_object_or_404

def detail_etablissement(request, id):
    etablissement = get_object_or_404(Etablissement, id=id)
    return render(request, 'detail_etablissement.html', {'etablissement': etablissement})
""",
        "python",
        "version corrigée",
    ) + """
<h2>9.6 Version consolidée de creer_etablissement</h2>
""" + code(
        """
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .forms import EtablissementForm
from .models import Etablissement


def creer_etablissement(request):
    if request.method == 'POST':
        form = EtablissementForm(request.POST)
        if form.is_valid():
            etablissement = form.save()
            messages.success(request, f"« {etablissement.nom} » a été créé.")
            return redirect('etablissement_list')
        # si le formulaire est invalide, on continue : le formulaire lié
        # sera réaffiché avec ses erreurs
    else:
        form = EtablissementForm()

    return render(request, 'creer_etablissement.html', {'form': form})
""",
        "python",
        "vues.py — version recommandée",
    ) + """
<h2>9.7 Vues par fonctions ou par classes ?</h2>
<p>Les vues par fonctions (FBV) sont explicites et parfaites pour comprendre. Django propose aussi des
vues génériques (CBV) qui encapsulent les cas standards :</p>
""" + table(
        ["Vue actuelle", "Équivalent générique", "Ce qui disparaît"],
        [
            ["<code>etablissement_list</code>", "<code>ListView</code>", "<code>objects.all()</code> et le nom de contexte."],
            ["<code>detail_etablissement</code>", "<code>DetailView</code>", "le <code>get_object_or_404</code> et le contexte."],
            ["<code>creer_etablissement</code>", "<code>CreateView</code>", "le test GET/POST, la validation et la redirection."],
        ],
        ["32%", "30%", "38%"],
    ) + code(
        """
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView
from .models import Etablissement
from .forms import EtablissementForm


class EtablissementListView(ListView):
    model = Etablissement
    template_name = 'etablissement_list.html'
    context_object_name = 'etablissements'


class EtablissementDetailView(DetailView):
    model = Etablissement
    template_name = 'detail_etablissement.html'
    context_object_name = 'etablissement'
    pk_url_kwarg = 'id'          # car l'URL utilise <int:id>


class EtablissementCreateView(CreateView):
    model = Etablissement
    form_class = EtablissementForm
    template_name = 'creer_etablissement.html'
    success_url = reverse_lazy('etablissement_list')
""",
        "python",
        "views.py — équivalent en vues génériques",
    ) + code(
        """
# urls.py correspondant :
path('etablissements/', EtablissementListView.as_view(), name='etablissement_list'),
path('detail_etablissement/<int:id>/', EtablissementDetailView.as_view(), name='detail_etablissement'),
path('creer_etablissement/', EtablissementCreateView.as_view(), name='creer_etablissement'),
""",
        "python",
        "urls.py — appel d'une vue de classe",
    ) + note(
        "Une vue de classe s'appelle toujours avec <code>.as_view()</code> dans <code>urls.py</code>. "
        "Pour ce projet, les vues par fonctions restent très lisibles ; adoptez les CBV quand le nombre "
        "de CRUD augmente.",
        "note",
    ),
)

# ===========================================================================
# 10. TEMPLATES
# ===========================================================================
sec(
    "10",
    "Les templates",
    """
<p class="lead">Le template est la couche de présentation : du HTML enrichi de balises Django.
Il ne contient pas de logique métier, seulement l'affichage des données préparées par la vue.</p>

<h2>10.1 L'héritage de templates</h2>
<div class="flow">
  <div class="box"><b>basse.html</b>squelette commun</div><div class="ar">→</div>
  <div class="box"><b>Home.html</b>extends + content</div>
  <div class="box"><b>etablissement_list.html</b>extends + content</div>
  <div class="box"><b>detail_etablissement.html</b>extends + content</div>
  <div class="box"><b>creer_etablissement.html</b>extends + content</div>
</div>
<p>Un seul fichier définit le <code>&lt;head&gt;</code>, le CSS et la structure générale.
Les pages enfants ne fournissent que le contenu des blocs. C'est le principe
<b>DRY</b> (<i>Don't Repeat Yourself</i>) appliqué au HTML.</p>

<h2>10.2 Le template de base</h2>
""" + src("mon_application/templates/basse.html", "django", "mon_application/templates/basse.html") + """
""" + table(
        ["Balise", "Rôle"],
        [
            ["<code>{% load django_bootstrap5 %}</code>", "Charge la bibliothèque de balises Bootstrap pour <b>ce template uniquement</b>."],
            ["<code>{% load static %}</code>", "Charge la balise <code>{% static %}</code> pour ce template."],
            ["<code>{% block title %}</code>", "Zone que les enfants peuvent remplacer. Ici, le titre de l'onglet."],
            ["<code>{% block content %}</code>", "Zone principale où chaque page injecte son HTML."],
            ["<code>{% bootstrap_css %}</code> / <code>{% bootstrap_javascript %}</code>", "Insèrent les balises CSS et JS de Bootstrap 5."],
            ["<code>{% static 'css/style.css' %}</code>", "Construit l'URL du fichier statique : <code>/static/css/style.css</code>."],
        ],
        ["40%", "60%"],
    ) + note(
        "Les bibliothèques de balises ne sont <b>pas héritées</b> : un template enfant qui utilise "
        "<code>{% static %}</code> ou <code>{% bootstrap_form %}</code> doit refaire son propre "
        "<code>{% load %}</code>. C'est pour cela que <code>Home.html</code> répète <code>{% load static %}</code>.",
        "warn",
    ) + """
<h2>10.3 La page d'accueil</h2>
""" + src("mon_application/templates/Home.html", "django", "mon_application/templates/Home.html") + """
<p>La première ligne <code>{% extends 'basse.html' %}</code> doit être la <b>première balise</b> du fichier
(seuls des commentaires peuvent la précéder). Elle indique que ce template remplit les blocs de
<code>basse.html</code>. Le nom du fichier est sensible à la casse : <code>Home.html</code> avec un H majuscule.</p>
""" + table(
        ["Élément", "Signification"],
        [
            ["<code>{% extends 'basse.html' %}</code>", "Hérite du squelette commun."],
            ["<code>{% block title %} … {% endblock %}</code>", "Remplace le contenu du bloc <code>title</code>."],
            ["<code>{% url 'etablissement_list' %}</code>", "Construit l'URL à partir du nom de route, sans la coder en dur."],
            ["<code>{{ … }}</code>", "Affiche une variable échappée automatiquement (protection XSS)."],
            ["<code>{% static 'image/images1.png' %}</code>", "URL de l'image dans <code>static/</code>."],
            ["<code>{% block content %} … {% endblock %}</code>", "Contenu injecté dans le body."],
        ],
        ["47%", "53%"],
    ) + """
<h2>10.4 La liste des établissements</h2>
""" + src("mon_application/templates/etablissement_list.html", "django", "mon_application/templates/etablissement_list.html") + """
<p>La boucle <code>{% for %}</code> parcourt le QuerySet transmis par la vue sous le nom
<code>etablissements</code>. Pour chaque élément, <code>{{ etablissement.nom }}</code> affiche le nom et
<code>{% url 'detail_etablissement' etablissement.id %}</code> construit le lien vers la fiche.</p>
""" + note(
        "<b>HTML invalide :</b> un <code>&lt;a&gt;</code> ne peut pas être un enfant direct de "
        "<code>&lt;ul&gt;</code> (seuls des <code>&lt;li&gt;</code> le peuvent). Il faut inverser : "
        "<code>&lt;li&gt;&lt;a href=…&gt;…&lt;/a&gt;&lt;/li&gt;</code>.",
        "warn",
    ) + """
<h2>10.5 La fiche détaillée</h2>
""" + src("mon_application/templates/detail_etablissement.html", "django", "mon_application/templates/detail_etablissement.html") + """
<p><code>{{ etablissement.categorie.nom }}</code> traverse la relation : Django récupère d'abord la
catégorie liée, puis son attribut <code>nom</code>. Aucun code Python n'est nécessaire.</p>
""" + note(
        "<b>Structure HTML incorrecte :</b> le <code>&lt;/div&gt;</code> et les balises "
        "<code>&lt;/body&gt;&lt;/html&gt;</code> sont placés <i>après</i> <code>{% endblock %}</code>, "
        "donc en dehors des blocs. Comme <code>basse.html</code> ferme déjà le body et le html, "
        "le document produit contient des balises en double. Il faut fermer le <code>&lt;div&gt;</code> "
        "<b>avant</b> <code>{% endblock %}</code> et supprimer les balises de fin.",
        "warn",
    ) + """
<h2>10.6 Le formulaire de création</h2>
""" + src("mon_application/templates/creer_etablissement.html", "django", "mon_application/templates/creer_etablissement.html") + """
""" + table(
        ["Élément", "Rôle"],
        [
            ["<code>method=\"post\"</code>", "Les données partent dans le corps de la requête, pas dans l'URL."],
            ["<code>{% csrf_token %}</code>", "Jeton anti-CSRF <b>obligatoire</b> : sans lui, Django renvoie une erreur 403."],
            ["<code>{{ form.as_p }}</code>", "Affiche tous les champs du formulaire, chacun dans un <code>&lt;p&gt;</code>."],
            ["<code>action</code> absente", "Le formulaire se renvoie vers la même URL, ce qui est le comportement voulu."],
        ],
        ["35%", "65%"],
    ) + """
<h2>10.7 Le langage des templates</h2>
""" + table(
        ["Syntaxe", "Fonction"],
        [
            ["<code>{{ variable }}</code>", "Affiche une valeur (échappement HTML automatique)."],
            ["<code>{{ variable|filter }}</code>", "Applique un filtre : <code>|length</code>, <code>|upper</code>, <code>|date:\"d/m/Y\"</code>, <code>|default:\"-\"</code>."],
            ["<code>{% tag %}</code>", "Balise de logique : <code>for</code>, <code>if</code>, <code>url</code>, <code>static</code>, <code>block</code>, <code>csrf_token</code>."],
            ["<code>{% comment %} … {% endcomment %}</code>", "Commentaire (non rendu)."],
            ["<code>{# … #}</code>", "Commentaire sur une seule ligne."],
            ["<code>{% if … %} … {% elif … %} {% else %} … {% endif %}</code>", "Condition ; les parenthèses ne sont pas autorisées, on combine avec <code>and</code>/<code>or</code>."],
            ["<code>{% empty %}</code>", "Dans une boucle <code>for</code>, bloc affiché si la liste est vide."],
        ],
        ["42%", "58%"],
    ) + """
<h2>10.8 Résolution des variables</h2>
<p>Quand le template rencontre <code>{{ etablissement.categorie.nom }}</code>, Django essaie dans l'ordre :</p>
<ol>
  <li><code>etablissement['categorie']</code> (accès dictionnaire) ;</li>
  <li><code>etablissement.categorie</code> (attribut ou propriété) ;</li>
  <li><code>etablissement.categorie()</code> (méthode sans argument) ;</li>
  <li><code>etablissement[<i>index</i>]</code> (accès par indice), puis échec silencieux.</li>
</ol>
<p>Une variable inexistante n'échoue pas : elle affiche une chaîne vide. Pour détecter une faute de frappe,
utilisez <code>{{ variable|default_if_none:"?" }}</code> ou les outils de débogage.</p>

<h2>10.9 Corrections recommandées</h2>
<h3>a. La feuille de style est chargée deux fois</h3>
""" + code(
        """
<!-- basse.html : la même ligne est présente deux fois -->
<link rel="stylesheet" href="{% static 'css/style.css' %}">
<link rel="stylesheet" href="{% static 'css/style.css' %}">   <!-- à supprimer -->
""",
        "html",
        "avant",
    ) + """
<h3>b. Un bloc title plus conventionnel</h3>
""" + code(
        """
<!-- basse.html -->
<title>{% block title %}SIG Santé Thiès{% endblock %}</title>

<!-- Home.html : on ne remplace que le texte, pas la balise <title> -->
{% block title %}SIG Santé Thiès — Accueil{% endblock %}
""",
        "django",
        "après",
    ) + """
<h3>c. La liste : lien à l'intérieur du li</h3>
""" + code(
        """
<ul>
  {% for etablissement in etablissements %}
    <li>
      <a href="{% url 'detail_etablissement' etablissement.id %}">
        {{ etablissement.nom }}
      </a>
    </li>
  {% empty %}
    <li>Aucun établissement enregistré.</li>
  {% endfor %}
</ul>
""",
        "django",
        "après",
    ) + """
<h3>d. La fiche : balises correctement fermées</h3>
""" + code(
        """
{% extends 'basse.html' %}
{% block title %}Détail de l'établissement{% endblock %}

{% block content %}
  <div class="container">
    <h1>{{ etablissement.nom }}</h1>
    <p>Catégorie : {{ etablissement.categorie.nom }}</p>
    <p><a href="{% url 'etablissement_list' %}">← Retour à la liste</a></p>
  </div>
{% endblock %}
""",
        "django",
        "après",
    ) + note(
        "Renommer <code>basse.html</code> en <code>base.html</code> serait plus lisible, mais il faudrait "
        "alors modifier les quatre <code>{% extends %}</code>. Les noms de templates sont sensibles à la casse "
        "et, avec <code>APP_DIRS=True</code>, doivent être uniques entre applications : la convention est "
        "<code>templates/mon_application/base.html</code>.",
        "tip",
    ),
)

# ===========================================================================
# 11. FICHIERS STATIQUES
# ===========================================================================
sec(
    "11",
    "Les fichiers statiques",
    """
<p class="lead">CSS, JavaScript, images et polices ne sont pas générés par Django : ce sont des
<b>fichiers statiques</b>. Django se charge de construire leurs URLs et, en production, de les collecter
au même endroit.</p>

<h2>11.1 Organisation dans ce projet</h2>
<pre class="tree">mon_application/
├── static/
│   ├── css/
│   │   └── style.css          <span style="color:#8aa1ae"># styles du site</span>
│   └── image/
│       ├── images1.png        <span style="color:#8aa1ae"># logo affiché sur l'accueil</span>
│       └── etablissement.png  <span style="color:#8aa1ae"># image non utilisée actuellement</span></pre>

<h2>11.2 Le mécanisme</h2>
""" + code(
        """
# settings.py
STATIC_URL = 'static/'

# template
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
<img src="{% static 'image/images1.png' %}" alt="Logo">

# HTML produit en développement
<link rel="stylesheet" href="/static/css/style.css">
<img src="/static/image/images1.png" alt="Logo">
""",
        "django",
        "du tag Django à l'URL finale",
    ) + """
<p>La balise <code>{% static %}</code> ne cherche pas le fichier sur le disque : elle assemble
<code>STATIC_URL</code> et le chemin fourni. C'est pourquoi changer <code>STATIC_URL</code> suffit à
modifier toutes les URLs.</p>

<h2>11.3 Pourquoi cela fonctionne sans configuration supplémentaire</h2>
<p>Avec <code>DEBUG = True</code>, l'application <code>django.contrib.staticfiles</code> sert automatiquement
les fichiers trouvés dans <code>&lt;app&gt;/static/</code>. En production (<code>DEBUG = False</code>),
Django ne les sert plus : un serveur web (Nginx, Apache) ou WhiteNoise doit s'en charger.</p>
""" + table(
        ["Contexte", "Qui sert les fichiers ?", "Commande nécessaire"],
        [
            ["Développement (<code>runserver</code>)", "<code>django.contrib.staticfiles</code>", "aucune"],
            ["Production sans serveur web", "WhiteNoise", "<code>collectstatic</code> + middleware"],
            ["Production avec Nginx/Apache", "le serveur web", "<code>collectstatic</code> puis configuration"],
        ],
        ["33%", "37%", "30%"],
    ) + code(
        """
# rassemble tous les fichiers statiques dans STATIC_ROOT
python manage.py collectstatic

# settings.py : dossier de destination
STATIC_ROOT = BASE_DIR / 'staticfiles'
""",
        "bash",
        "préparation de la production",
    ) + note(
        "Dans <code>Home.html</code>, l'attribut contient des espaces : "
        "<code>src=\" {% static 'image/images1.png' %} \"</code>. Les navigateurs tolèrent ces espaces, "
        "mais il vaut mieux écrire <code>src=\"{% static 'image/images1.png' %}\"</code>.",
        "warn",
    ) + """
<h2>11.4 Le CSS du projet</h2>
<p>La feuille <code>style.css</code> définit l'identité visuelle : fond clair <code>#F4F7FA</code>,
cartouches blancs arrondis, titres en <code>#123B52</code>, accents turquoise <code>#087F8C</code>,
liste sans puces avec bordure gauche, effet de survol et adaptation mobile via
<code>@media (max-width: 600px)</code>.</p>
""" + code(
        """
body { font-family: "Segoe UI", Arial, sans-serif; background: #F4F7FA; color: #263746; }
.container { max-width: 850px; margin: 0 auto; background: #fff; padding: 35px; border-radius: 14px; }
h1 { color: #123B52; border-bottom: 3px solid #087F8C; }
li { border-left: 4px solid #087F8C; border-radius: 7px; transition: all .25s ease; }
li:hover { transform: translateX(5px); }
""",
        "css",
        "style.css — extrait commenté",
    ) + """
<p class="small">Le sélecteur <code>li</code> s'applique à toutes les listes, y compris celles de la
navigation : c'est pour cela que <code>.navbar li</code> redéfinit ensuite ses propres styles.
Une classe dédiée serait plus prévisible.</p>
""",
)

# ===========================================================================
# 12. WSGI / ASGI
# ===========================================================================
sec(
    "12",
    "WSGI, ASGI et mise en production",
    """
<p class="lead">Les fichiers <code>wsgi.py</code> et <code>asgi.py</code> sont les portes d'entrée du
projet pour un serveur web. <code>runserver</code> les utilise déjà : vous n'avez rien à y modifier.</p>

<h2>12.1 wsgi.py</h2>
""" + src("mon_projet/wsgi.py", "python", "mon_projet/wsgi.py") + """
""" + table(
        ["Ligne", "Rôle"],
        [
            ["<code>DJANGO_SETTINGS_MODULE</code>", "Indique le fichier de configuration à charger."],
            ["<code>get_wsgi_application()</code>", "Construit l'objet <code>application</code>, un <i>callable</i> que le serveur appelle pour chaque requête."],
            ["<code>application</code>", "Variable attendue par Gunicorn, uWSGI ou mod_wsgi."],
        ],
        ["38%", "62%"],
    ) + """
<h2>12.2 asgi.py</h2>
""" + src("mon_projet/asgi.py", "python", "mon_projet/asgi.py") + """
<p><b>WSGI</b> est le standard historique, synchrone : une requête est traitée par un processus/thread
jusqu'à la réponse. <b>ASGI</b> est le standard asynchrone, indispensable pour les WebSockets, les
notifications en temps réel et les longs traitements concurrents (avec Daphne ou Uvicorn).</p>
""" + table(
        ["", "WSGI", "ASGI"],
        [
            ["Modèle", "synchrone", "asynchrone"],
            ["Serveurs", "Gunicorn, uWSGI", "Uvicorn, Daphne"],
            ["Temps réel (WebSocket)", "non", "oui"],
            ["Adapté à ce projet", "oui, largement suffisant", "utile si on ajoute du temps réel"],
        ],
        ["28%", "36%", "36%"],
    ) + """
<h2>12.3 Checklist avant de publier</h2>
""" + table(
        ["Réglage", "Développement", "Production"],
        [
            ["<code>DEBUG</code>", "<code>True</code>", "<code>False</code>"],
            ["<code>SECRET_KEY</code>", "valeur générée", "variable d'environnement secrète"],
            ["<code>ALLOWED_HOSTS</code>", "<code>[]</code>", "<code>['mon-domaine.sn']</code>"],
            ["Base de données", "SQLite", "PostgreSQL recommandé"],
            ["Fichiers statiques", "servis par Django", "<code>collectstatic</code> + Nginx/WhiteNoise"],
            ["HTTPS", "non", "obligatoire (<code>SECURE_SSL_REDIRECT = True</code>)"],
            ["Sauvegardes", "aucune", "automatiques et testées"],
        ],
        ["22%", "39%", "39%"],
    ) + note(
        "Ne versionnez jamais <code>db.sqlite3</code> ni un fichier contenant la clé secrète. "
        "Pour la production, la configuration doit venir de variables d'environnement, pas du code.",
        "warn",
    ),
)

# ===========================================================================
# 13. PARCOURS COMPLET
# ===========================================================================
sec(
    "13",
    "Parcours complet d'une requête",
    """
<p class="lead">Voici ce qui se passe réellement quand un visiteur clique sur « Liste des Etablissements »,
puis crée un établissement. Suivre ce fil est le meilleur moyen de comprendre Django.</p>

<h2>13.1 Requête GET : afficher la liste</h2>
<p>Le navigateur demande <code>http://127.0.0.1:8000/mon_application/etablissements/</code>.</p>
<ol>
  <li><b>Le serveur</b> transmet la requête à l'application WSGI, qui la convertit en <code>HttpRequest</code>.</li>
  <li><b>Les middlewares</b> s'exécutent dans l'ordre : sécurité, sessions, langue, CSRF, authentification, messages.</li>
  <li><b><code>mon_projet/urls.py</code></b> compare l'URL. Le préfixe <code>mon_application/</code> correspond :
      Django appelle <code>include('mon_application.urls')</code> avec le reste, <code>etablissements/</code>.</li>
  <li><b><code>mon_application/urls.py</code></b> trouve le motif <code>etablissements/</code> et appelle
      <code>views.etablissement_list(request)</code>.</li>
  <li><b>La vue</b> exécute <code>Etablissement.objects.all()</code>. L'ORM prépare la requête
      <code>SELECT … FROM mon_application_etablissement</code>.</li>
  <li><b>La base SQLite</b> renvoie les lignes ; Django les transforme en instances <code>Etablissement</code>
      (un QuerySet paresseux, évalué à l'itération).</li>
  <li><b><code>render()</code></b> charge <code>etablissement_list.html</code>, qui commence par
      <code>{% extends 'basse.html' %}</code> : Django rend d'abord le squelette, puis injecte les blocs.</li>
  <li><b>Le template</b> parcourt le contexte avec <code>{% for %}</code> et construit un <code>&lt;li&gt;</code>
      par établissement, avec un lien <code>{% url 'detail_etablissement' … %}</code>.</li>
  <li><b>Django</b> renvoie une <code>HttpResponse</code> 200 contenant le HTML final.</li>
  <li><b>Le navigateur</b> analyse le HTML et demande séparément <code>/static/css/style.css</code>
      et les images : ce sont des requêtes supplémentaires, servies par <code>staticfiles</code>.</li>
</ol>
<div class="flow">
  <div class="box"><b>Navigateur</b>GET /etablissements/</div><div class="ar">→</div>
  <div class="box"><b>Middleware</b>CSRF, session…</div><div class="ar">→</div>
  <div class="box"><b>URLs</b>vue trouvée</div><div class="ar">→</div>
  <div class="box"><b>Vue + ORM</b>SELECT</div><div class="ar">→</div>
  <div class="box"><b>Template</b>HTML</div><div class="ar">→</div>
  <div class="box"><b>200 OK</b>page affichée</div>
</div>

<h2>13.2 Requête POST : créer un établissement</h2>
<ol>
  <li><b>GET</b> sur <code>/mon_application/creer_etablissement/</code> : la vue crée un formulaire non lié
      et renvoie la page avec les champs vides.</li>
  <li><b>Soumission</b> : le navigateur envoie un POST vers la même URL, avec les champs
      <code>nom</code>, <code>categorie</code> et le jeton <code>csrfmiddlewaretoken</code>.</li>
  <li><b>CsrfViewMiddleware</b> compare le jeton du formulaire à celui du cookie. En cas d'absence ou
      d'incohérence : erreur 403, la vue n'est même pas appelée.</li>
  <li><b>La vue</b> constate <code>request.method == 'POST'</code> et construit
      <code>EtablissementForm(request.POST)</code> : le formulaire devient lié.</li>
  <li><b><code>is_valid()</code></b> valide chaque champ : le nom est-il présent et sa longueur respectée,
      la catégorie correspond-elle à un identifiant existant ?</li>
  <li><b>Si invalide</b> : la vue refait un <code>render()</code> (status 200) avec le formulaire lié ;
      <code>{{ form.as_p }}</code> affiche les erreurs sous les champs. Aucune donnée n'est enregistrée.</li>
  <li><b>Si valide</b> : <code>Etablissement(...)</code> puis <code>save()</code> déclenchent un
      <code>INSERT INTO mon_application_etablissement</code>. La clé primaire est attribuée automatiquement.</li>
  <li><b><code>redirect('etablissement_list')</code></b> renvoie un 302 vers la liste : le navigateur
      refait un GET. Un rafraîchissement ne recréera donc pas d'objet (motif POST/Redirect/GET).</li>
</ol>
""" + code(
        """
def creer_etablissement(request):
    if request.method == 'POST':
        form = EtablissementForm(request.POST)   # formulaire lié
        if form.is_valid():                      # validation serveur
            etablissement = form.save()          # INSERT
            return redirect('etablissement_list')# 302
        # invalide → on tombe sur le render ci-dessous, avec les erreurs
    else:
        form = EtablissementForm()               # formulaire vide (GET)

    return render(request, 'creer_etablissement.html', {'form': form})
""",
        "python",
        "le schéma GET / POST en une vue",
    ) + note(
        "Un formulaire invalide ne « recharge » pas la page par une redirection : il est rendu à nouveau "
        "avec les données saisies et les messages d'erreur, pour que l'utilisateur puisse corriger.",
        "tip",
    ),
)

# ===========================================================================
# 14. BASE DE DONNEES
# ===========================================================================
sec(
    "14",
    "La base de données du projet",
    """
<p class="lead">Le fichier <code>db.sqlite3</code> contient toutes les tables : celles de Django
(utilisateurs, sessions, admin) et celles de l'application.</p>

<h2>14.1 Le schéma</h2>
""" + table(
        ["Table", "Colonnes", "Rôle"],
        [
            ["<code>mon_application_categorie</code>", "<code>id</code>, <code>nom</code> (unique)", "Catégories : Hopital, Pharmacie, Clinique…"],
            ["<code>mon_application_etablissement</code>", "<code>id</code>, <code>nom</code>, <code>Categorie_id</code>", "Établissements, liés à une catégorie."],
            ["<code>auth_user</code>", "<code>id</code>, <code>username</code>, <code>password</code>, <code>is_superuser</code>…", "Comptes, dont le superutilisateur de l'admin."],
            ["<code>django_session</code>", "<code>session_key</code>, <code>session_data</code>…", "Sessions des visiteurs."],
            ["<code>django_migrations</code>", "<code>app</code>, <code>name</code>, <code>applied</code>", "Historique des migrations appliquées."],
        ],
        ["35%", "40%", "25%"],
    ) + """
<h2>14.2 La relation en pratique</h2>
<pre class="tree">mon_application_categorie
┌────┬────────────────────┐
│ id │ nom                │
├────┼────────────────────┤
│  7 │ Hopital            │◄──────────┐
│  8 │ Pharmacie          │           │
│  9 │ centre de sante    │           │
│ 12 │ Clinique           │           │
└────┴────────────────────┘           │
                                      │ Categorie_id (FK, PROTECT)
mon_application_etablissement         │
┌────┬─────────────────────────┬───────┴─┐
│ id │ nom                     │ Categorie_id │
├────┼─────────────────────────┼──────────────┤
│  1 │ Hopital_Regional        │ 7            │
│  2 │ Pharmacie_Dabakh        │ 8            │
│  3 │ centre de sante diop    │ 9            │
└────┴─────────────────────────┴──────────────┘</pre>
<p>Une catégorie peut avoir plusieurs établissements ; un établissement appartient à une seule catégorie.
C'est la définition d'une relation <b>plusieurs-à-un</b>.</p>

<h2>14.3 Ce que PROTECT implique concrètement</h2>
""" + code(
        """
cat = Categorie.objects.get(nom='Hopital')
cat.delete()
# → ProtectedError : impossible, des établissements référencent cette catégorie

# Il faut d'abord supprimer ou reclasser les établissements liés.
""",
        "python",
        "python manage.py shell",
    ) + note(
        "La base est un simple fichier : sauvegarder <code>db.sqlite3</code> suffit à sauvegarder les données. "
        "En production avec PostgreSQL, utilisez <code>pg_dump</code> et testez régulièrement la restauration. "
        "Le fichier de base ne doit pas être versionné : seules les migrations le sont.",
        "tip",
    ) + """
<h2>14.4 Explorer la base</h2>
""" + code(
        """
# via Django (recommandé : objets Python, pas de SQL)
python manage.py shell
>>> from mon_application.models import Categorie, Etablissement
>>> Categorie.objects.count()
4
>>> Etablissement.objects.filter(categorie__nom='Hopital').values_list('nom', flat=True)

# via SQLite en ligne de commande
python manage.py dbshell
sqlite> .tables
sqlite> SELECT * FROM mon_application_categorie;
""",
        "bash",
        "deux façons d'inspecter les données",
    ) + """
<h2>14.5 Modifier le modèle : la procédure complète</h2>
<ol>
  <li>Modifier <code>models.py</code> (ajouter <code>adresse = models.CharField(max_length=200, blank=True)</code> par exemple).</li>
  <li><code>python manage.py makemigrations</code> → nouveau fichier dans <code>migrations/</code>.</li>
  <li>Lire le fichier généré pour vérifier l'opération.</li>
  <li><code>python manage.py migrate</code> → la colonne est ajoutée.</li>
  <li>Mettre à jour <code>admin.py</code>, le formulaire et les templates si le champ doit être saisi ou affiché.</li>
</ol>
""",
)

# ===========================================================================
# 15. COMMANDES
# ===========================================================================
sec(
    "15",
    "Commandes Django du quotidien",
    """
<p class="lead">Toutes les commandes se lancent depuis la racine du projet, avec l'environnement virtuel
activé, sous la forme <code>python manage.py &lt;commande&gt;</code>.</p>
""" + table(
        ["Commande", "Quand l'utiliser"],
        [
            ["<code>runserver</code>", "Démarrer le serveur de développement (port 8000 par défaut)."],
            ["<code>runserver 8080</code>", "Choisir un autre port."],
            ["<code>check</code>", "Vérifier la configuration et détecter des erreurs avant de lancer le site."],
            ["<code>makemigrations</code>", "Après toute modification de <code>models.py</code>."],
            ["<code>migrate</code>", "Appliquer les migrations à la base."],
            ["<code>showmigrations</code>", "Vérifier l'état des migrations."],
            ["<code>sqlmigrate mon_application 0001</code>", "Voir le SQL d'une migration."],
            ["<code>createsuperuser</code>", "Créer un compte administrateur."],
            ["<code>shell</code>", "Console Python avec Django et les modèles chargés."],
            ["<code>dbshell</code>", "Console SQL de la base de données."],
            ["<code>collectstatic</code>", "Rassembler les fichiers statiques pour la production."],
            ["<code>test</code>", "Lancer les tests automatisés."],
            ["<code>dumpdata</code> / <code>loaddata</code>", "Exporter / importer des données au format JSON."],
            ["<code>flush</code>", "Vider la base (attention : irréversible)."],
            ["<code>startapp nom</code>", "Créer une nouvelle application."],
        ],
        ["38%", "62%"],
    ) + """
<h2>15.1 Le cycle de développement typique</h2>
<div class="flow">
  <div class="box"><b>1.</b>modifier models.py</div><div class="ar">→</div>
  <div class="box"><b>2.</b>makemigrations</div><div class="ar">→</div>
  <div class="box"><b>3.</b>migrate</div><div class="ar">→</div>
  <div class="box"><b>4.</b>admin / vues</div><div class="ar">→</div>
  <div class="box"><b>5.</b>templates</div><div class="ar">→</div>
  <div class="box"><b>6.</b>tester</div>
</div>
<h2>15.2 Activer l'environnement virtuel sous Windows</h2>
""" + code(
        """
# PowerShell
.\\venv\\Scripts\\Activate.ps1

# cmd.exe
venv\\Scripts\\activate.bat

# vérifier que Django est disponible
python -m django --version
""",
        "bash",
        "terminal",
    ) + note(
        "Le projet possède déjà un environnement <code>.venv</code> avec Django 5.2.19 et "
        "<code>django-bootstrap5</code>. Utilisez toujours <code>.venv\\Scripts\\python.exe manage.py …</code> "
        "ou activez l'environnement avant de lancer une commande.",
        "tip",
    ),
)

# ===========================================================================
# 16. ERREURS ET CORRECTIONS
# ===========================================================================
sec(
    "16",
    "Erreurs et points à corriger",
    """
<p class="lead">Cette synthèse regroupe les points faibles repérés dans le code. Ils n'empêchent pas
le site de fonctionner en développement, mais chacun est une occasion d'apprendre.</p>
""" + table(
        ["#", "Problème", "Impact", "Correction"],
        [
            ["1", "Migration : champ <code>Categorie</code> alors que le modèle déclare <code>categorie</code>.",
             "Fonctionne sur SQLite (casse ignorée), échoue sur PostgreSQL/MySQL.", "Lancer <code>makemigrations</code>, accepter le renommage, puis <code>migrate</code>."],
            ["2", "<code>Etablissement.objects.get(id=id)</code> sans gestion d'absence.",
             "Erreur 500 au lieu d'une page 404 si l'identifiant n'existe pas.", "Utiliser <code>get_object_or_404(Etablissement, id=id)</code>."],
            ["3", "<code>forms.Form</code> + recopie manuelle des champs.",
             "Duplication et oubli garanti lors d'un ajout de champ.", "Passer à <code>ModelForm</code> et <code>form.save()</code>."],
            ["4", "<code>DEBUG = True</code> et clé secrète dans le code.",
             "Fuite d'informations et signatures falsifiables en production.", "Variables d'environnement, <code>DEBUG = False</code>."],
            ["5", "<code>&lt;a&gt;</code> directement dans <code>&lt;ul&gt;</code>.",
             "HTML invalide, rendu variable selon les navigateurs.", "Mettre le lien <b>dans</b> le <code>&lt;li&gt;</code>."],
            ["6", "Balises <code>&lt;/div&gt;&lt;/body&gt;&lt;/html&gt;</code> après <code>{% endblock %}</code>.",
             "Balises dupliquées et structure imprévisible.", "Fermer le <code>div</code> avant le endblock, supprimer les fins de document."],
            ["7", "Feuille <code>style.css</code> incluse deux fois.",
             "Téléchargement inutile.", "Supprimer la ligne en double dans <code>basse.html</code>."],
            ["8", "Bloc <code>title</code> contenant la balise <code>&lt;title&gt;</code>.",
             "Fonctionne, mais rend l'héritage confus.", "Mettre <code>&lt;title&gt;</code> dans le parent et ne surcharger que le texte."],
            ["9", "<code>LANGUAGE_CODE = 'en-us'</code>, <code>TIME_ZONE = 'UTC'</code>.",
             "Dates et messages Django en anglais, décalage horaire.", "<code>fr-fr</code> et <code>Africa/Dakar</code>."],
            ["10", "Noms <code>Home</code> / route <code>'Home'</code> avec majuscule.",
             "Contraire aux conventions, gêne la lecture.", "Renommer en <code>home</code> et mettre à jour les <code>{% url %}</code>."],
            ["11", "Espaces autour de <code>{% static %}</code> dans <code>src</code>.",
             "Toléré par les navigateurs, fragile.", "Coller la balise à l'intérieur des guillemets."],
            ["12", "<code>tests.py</code> vide.",
             "Aucune protection contre les régressions.", "Écrire au minimum un test de liste et un test de création."],
        ],
        ["4%", "36%", "32%", "28%"],
    ) + note(
        "Traitez les points 1, 2 et 3 en premier : ce sont les seuls qui peuvent produire des erreurs "
        "réelles en exécution ou lors d'un changement de base de données.",
        "tip",
    ) + """
<h2>16.1 Vérifier soi-même son projet</h2>
""" + code(
        """
python manage.py check          # erreurs de configuration
python manage.py makemigrations --check --dry-run
# signale les modifications de modèles non traduites en migration
python manage.py test           # tests
""",
        "bash",
        "trois commandes de contrôle",
    ) + """
<h2>16.2 Le piège du nom de champ, en détail</h2>
<p>Dans <code>0001_initial.py</code> :</p>
""" + code(
        """
('Categorie', models.ForeignKey(on_delete=..., to='mon_application.categorie')),
#  ^^^^^^^^^ majuscule
""",
        "python",
        "migration actuelle",
    ) + """
<p>Dans <code>models.py</code> :</p>
""" + code(
        """
categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)
# ^^^^^^^^^ minuscule
""",
        "python",
        "modèle actuel",
    ) + """
<p>La base contient la colonne <code>Categorie_id</code>. Django, lui, interroge <code>categorie_id</code>.
SQLite compare les noms de colonnes sans tenir compte de la casse : la requête fonctionne.
PostgreSQL et MySQL utilisent des identifiants entre guillemets, sensibles à la casse :
la même requête échouerait. La correction propre consiste à laisser Django générer un renommage.</p>
""",
)

# ===========================================================================
# 17. EXERCICES
# ===========================================================================
sec(
    "17",
    "Exercices pour progresser",
    """
<p class="lead">Huit exercices classés par difficulté, tous réalisables dans ce projet.
Les corrigés essentiels sont fournis ; cherchez d'abord sans les regarder.</p>

<h2>Exercice 1 — Passer le formulaire en ModelForm <span class="small">(facile)</span></h2>
<p>Réécrivez <code>forms.py</code> avec un <code>ModelForm</code>, puis simplifiez
<code>creer_etablissement</code> pour n'utiliser que <code>form.save()</code>. Vérifiez que l'ancien
comportement est conservé.</p>
""" + code(
        """
class EtablissementForm(forms.ModelForm):
    class Meta:
        model = Etablissement
        fields = ('nom', 'categorie')
        labels = {'nom': "Nom de l'établissement", 'categorie': 'Catégorie'}
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'categorie': forms.Select(attrs={'class': 'form-control'}),
        }
""",
        "python",
        "corrigé (forms.py)",
    ) + """
<h2>Exercice 2 — Éviter l'erreur 500 <span class="small">(facile)</span></h2>
<p>Demandez <code>/mon_application/detail_etablissement/9999/</code>. Que se passe-t-il ?
Corrigez pour obtenir une page 404.</p>
""" + code(
        """
from django.shortcuts import get_object_or_404

def detail_etablissement(request, id):
    etablissement = get_object_or_404(Etablissement, id=id)
    return render(request, 'detail_etablissement.html', {'etablissement': etablissement})
""",
        "python",
        "corrigé",
    ) + """
<h2>Exercice 3 — Ajouter une recherche <span class="small">(moyen)</span></h2>
<p>Ajoutez un champ de recherche <code>?q=</code> sur la liste, qui filtre les établissements dont le nom
contient le texte saisi (insensible à la casse). Affichez le nombre de résultats.</p>
""" + code(
        """
from django.shortcuts import render
from .models import Etablissement

def etablissement_list(request):
    q = request.GET.get('q', '').strip()
    etablissements = Etablissement.objects.all()
    if q:
        etablissements = etablissements.filter(nom__icontains=q)
    return render(request, 'etablissement_list.html', {
        'etablissements': etablissements,
        'q': q,
    })
""",
        "python",
        "corrigé (views.py)",
    ) + code(
        """
<form method="get" class="search">
  <input type="search" name="q" value="{{ q }}" placeholder="Rechercher…">
  <button type="submit">Chercher</button>
</form>
<p>{{ etablissements|length }} résultat{{ etablissements|length|pluralize }}</p>
""",
        "django",
        "corrigé (etablissement_list.html)",
    ) + """
<h2>Exercice 4 — Paginer la liste <span class="small">(moyen)</span></h2>
<p>Affichez 5 établissements par page avec des liens « précédent / suivant ».</p>
""" + code(
        """
from django.core.paginator import Paginator

def etablissement_list(request):
    etablissements = Etablissement.objects.all()
    page_obj = Paginator(etablissements, 5).get_page(request.GET.get('page'))
    return render(request, 'etablissement_list.html', {'page_obj': page_obj})
""",
        "python",
        "corrigé (views.py)",
    ) + code(
        """
{% for etablissement in page_obj %}
  <li><a href="{% url 'detail_etablissement' etablissement.id %}">{{ etablissement.nom }}</a></li>
{% endfor %}

{% if page_obj.has_previous %}
  <a href="?page={{ page_obj.previous_page_number }}">← Précédent</a>
{% endif %}
Page {{ page_obj.number }} / {{ page_obj.paginator.num_pages }}
{% if page_obj.has_next %}
  <a href="?page={{ page_obj.next_page_number }}">Suivant →</a>
{% endif %}
""",
        "django",
        "corrigé (template)",
    ) + """
<h2>Exercice 5 — Réécrire en vues génériques <span class="small">(moyen)</span></h2>
<p>Remplacez les trois vues par <code>ListView</code>, <code>DetailView</code> et <code>CreateView</code>.
Le corrigé complet figure au chapitre 9.7.</p>

<h2>Exercice 6 — Écrire des tests <span class="small">(moyen)</span></h2>
<p>Testez l'affichage de la liste et la création d'un établissement via le client de test Django.</p>
""" + code(
        """
from django.test import TestCase
from django.urls import reverse
from .models import Categorie, Etablissement


class EtablissementTests(TestCase):
    def setUp(self):
        self.categorie = Categorie.objects.create(nom='Hopital')
        self.etablissement = Etablissement.objects.create(
            nom='Test', categorie=self.categorie
        )

    def test_liste(self):
        response = self.client.get(reverse('etablissement_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test')

    def test_creation(self):
        response = self.client.post(reverse('creer_etablissement'), {
            'nom': 'Nouveau',
            'categorie': self.categorie.id,
        })
        self.assertRedirects(response, reverse('etablissement_list'))
        self.assertTrue(Etablissement.objects.filter(nom='Nouveau').exists())
""",
        "python",
        "corrigé (tests.py)",
    ) + """
<h2>Exercice 7 — Protéger la création <span class="small">(difficile)</span></h2>
<p>Exigez une connexion pour créer un établissement, sans protéger la consultation.</p>
""" + code(
        """
from django.contrib.auth.decorators import login_required

@login_required
def creer_etablissement(request):
    ...
""",
        "python",
        "corrigé",
    ) + """
<p>Ajoutez <code>LOGIN_URL = 'login'</code> dans <code>settings.py</code> et une page de connexion
basée sur <code>django.contrib.auth.views.LoginView</code>.</p>

<h2>Exercice 8 — Enrichir le modèle <span class="small">(difficile)</span></h2>
<p>Ajoutez <code>adresse</code>, <code>telephone</code>, <code>latitude</code> et <code>longitude</code>
à <code>Etablissement</code>, puis appliquez la procédure de migration complète. Affichez ces informations
sur la fiche et dans l'admin.</p>
""" + code(
        """
class Etablissement(models.Model):
    nom = models.CharField(max_length=180)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)
    adresse = models.CharField(max_length=200, blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return f'{self.nom} - {self.categorie}'
""",
        "python",
        "corrigé (models.py)",
    ) + note(
        "Après cet ajout : <code>makemigrations</code> puis <code>migrate</code>. Les champs avec "
        "<code>blank=True</code> sont facultatifs dans les formulaires ; <code>null=True</code> autorise "
        "<code>NULL</code> en base pour les champs non textuels.",
        "tip",
    ) + """
<h2>Pour aller plus loin</h2>
<ul>
  <li><b>Géolocalisation :</b> Leaflet + coordonnées latitude/longitude pour afficher une carte des établissements — le cœur d'un SIG.</li>
  <li><b>Recherche avancée :</b> filtres par catégorie, tri, pagination combinée.</li>
  <li><b>API :</b> Django REST Framework pour exposer les établissements en JSON.</li>
  <li><b>Déploiement :</b> PostgreSQL, Gunicorn, Nginx, HTTPS et sauvegardes.</li>
  <li><b>Qualité :</b> tests, <code>ruff</code>/<code>black</code>, intégration continue.</li>
</ul>
""",
)

# ===========================================================================
# ANNEXE
# ===========================================================================
FILES = [
    "manage.py",
    "mon_projet/settings.py",
    "mon_projet/urls.py",
    "mon_projet/wsgi.py",
    "mon_projet/asgi.py",
    "mon_application/models.py",
    "mon_application/views.py",
    "mon_application/urls.py",
    "mon_application/forms.py",
    "mon_application/admin.py",
    "mon_application/apps.py",
    "mon_application/tests.py",
    "mon_application/migrations/0001_initial.py",
    "mon_application/templates/basse.html",
    "mon_application/templates/Home.html",
    "mon_application/templates/etablissement_list.html",
    "mon_application/templates/detail_etablissement.html",
    "mon_application/templates/creer_etablissement.html",
    "mon_application/static/css/style.css",
]

appendix = """
<p class="lead">Reproduction intégrale des fichiers du projet, tels qu'ils existent sur le disque.
Cette annexe sert de référence : le code n'y est pas commenté, les chapitres précédents expliquent
chaque notion.</p>
""" + note(
    "Le fichier <code>db.sqlite3</code> (données) et le dossier <code>.venv</code> (dépendances) "
    "ne sont pas reproduits : ils ne contiennent pas de code source.",
    "note",
)
for rel in FILES:
    if rel.endswith(".css"):
        lang = "css"
    elif rel.endswith(".html"):
        lang = "django"
    else:
        lang = "python"
    appendix += src(rel, lang)

sec("A", "Annexe : code source complet", appendix)

# ===========================================================================
# ASSEMBLAGE
# ===========================================================================
HTML_DOC = (
    '<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    "<title>Comprendre Django — SIG Santé Thiès</title>\n<style>\n"
    + CSS
    + "\n"
    + PYGMENTS_CSS
    + "\n</style>\n</head>\n<body>\n"
    + "".join(PARTS)
    + "\n</body>\n</html>\n"
)

out = HERE / "guide_django.html"
out.write_text(HTML_DOC, encoding="utf-8")
print(f"HTML genere : {out} ({len(HTML_DOC):,} caracteres)".replace(",", " "))





