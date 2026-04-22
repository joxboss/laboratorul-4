#!C:/Python313/python.exe
# -*- coding: utf-8 -*-
"""
newsletter.py — Script CGI pentru abonare newsletter
Turism Moldova — Laborator 4

Primește datele din formular prin POST, le validează și le salvează în abonati.csv.
"""

import cgi
import cgitb
import csv
import os
import re
import html
from datetime import datetime

# Activează afișarea erorilor în browser (util pentru depanare)
cgitb.enable()

# ── Calea spre fișierul CSV (în același folder ca scriptul) ──────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, "abonati.csv")

# ── Funcții de validare ──────────────────────────────────────────────────────

def validate_name(value):
    """Nume/prenume: minim 2 caractere, non-gol."""
    return len(value.strip()) >= 2

def validate_email(value):
    """Email: format simplu dar robust."""
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return bool(re.match(pattern, value.strip()))

def validate_phone(value):
    """Telefon: opțional. Dacă e completat, verifică formatul."""
    if not value.strip():
        return True  # câmp opțional
    pattern = r'^[\+\d\s\-\(\)]{7,20}$'
    return bool(re.match(pattern, value.strip()))

# ── Citire date din formular ─────────────────────────────────────────────────

form = cgi.FieldStorage()

fname   = form.getvalue("fname",   "").strip()
lname   = form.getvalue("lname",   "").strip()
email   = form.getvalue("email",   "").strip()
phone   = form.getvalue("phone",   "").strip()
interes = form.getvalue("interes", "").strip()
mesaj   = form.getvalue("mesaj",   "").strip()

# ── Validare pe server ───────────────────────────────────────────────────────

errors = []

if not validate_name(fname):
    errors.append("Prenumele este obligatoriu (minim 2 caractere).")

if not validate_name(lname):
    errors.append("Numele este obligatoriu (minim 2 caractere).")

if not validate_email(email):
    errors.append("Adresa de email nu este validă.")

if not validate_phone(phone):
    errors.append("Formatul telefonului nu este valid. Exemplu: +373 69 000 000")

# ── Răspuns HTML ─────────────────────────────────────────────────────────────

print("Content-Type: text/html; charset=utf-8")
print()  # linie goală obligatorie după header HTTP

# Escape pentru afișare sigură în HTML
def e(s):
    return html.escape(s)

STYLE = """
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Lato', 'Segoe UI', sans-serif;
    background: #faf6ef;
    color: #2c2018;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 2rem;
  }
  .card {
    background: white;
    border-radius: 14px;
    padding: 2.5rem 2rem;
    max-width: 480px;
    width: 100%;
    border: 1px solid #e2d9cc;
    text-align: center;
    box-shadow: 0 8px 32px rgba(122,31,46,0.08);
  }
  .icon { font-size: 3.5rem; margin-bottom: 1rem; display: block; }
  h1 { font-size: 1.6rem; color: #7a1f2e; margin-bottom: 0.75rem; }
  p { color: #7a6a58; line-height: 1.7; margin-bottom: 1rem; }
  .errors { text-align: left; background: #fff5f5; border: 1px solid #f5c6cb;
            border-radius: 8px; padding: 1rem 1.25rem; margin-bottom: 1rem; }
  .errors li { color: #c0392b; font-size: 0.9rem; margin-left: 1.2rem; margin-bottom: 0.3rem; }
  .btn {
    display: inline-block;
    background: #7a1f2e;
    color: white;
    text-decoration: none;
    padding: 0.7rem 1.75rem;
    border-radius: 8px;
    font-weight: 700;
    margin-top: 0.5rem;
    transition: background 0.2s;
  }
  .btn:hover { background: #a33345; }
  .name { font-weight: 700; color: #7a1f2e; }
</style>
"""

if errors:
    # ── Pagină de erori ──────────────────────────────────────────────────────
    errors_html = "".join(f"<li>{e(err)}</li>" for err in errors)
    print(f"""<!DOCTYPE html>
<html lang="ro">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Erori formular — Turism Moldova</title>
  <link href="https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700&display=swap" rel="stylesheet"/>
  {STYLE}
</head>
<body>
  <div class="card">
    <span class="icon">⚠️</span>
    <h1>Date incorecte</h1>
    <p>Formularul conține erori. Vă rugăm să le corectați:</p>
    <ul class="errors">
      {errors_html}
    </ul>
    <a href="javascript:history.back()" class="btn">← Înapoi la formular</a>
  </div>
</body>
</html>""")

else:
    # ── Salvare în CSV ───────────────────────────────────────────────────────
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        # Scriem header dacă fișierul e nou/gol
        if not file_exists or os.path.getsize(CSV_FILE) == 0:
            writer.writerow(["timestamp", "prenume", "nume", "email", "telefon", "interes", "mesaj"])
        writer.writerow([timestamp, fname, lname, email, phone, interes, mesaj])

    # ── Pagină de succes ─────────────────────────────────────────────────────
    print(f"""<!DOCTYPE html>
<html lang="ro">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Abonare reușită — Turism Moldova</title>
  <link href="https://fonts.googleapis.com/css2?family=Lato:wght@300;400;700&display=swap" rel="stylesheet"/>
  {STYLE}
</head>
<body>
  <div class="card">
    <span class="icon">✅</span>
    <h1>Mulțumim, <span class="name">{e(fname)} {e(lname)}</span>!</h1>
    <p>
      Te-ai abonat cu succes la newsletter-ul <strong>Turism Moldova</strong>.<br/>
      Vei primi recomandări de călătorie, festivaluri și oferte speciale
      la adresa <strong>{e(email)}</strong>.
    </p>
    <a href="../turism-moldova-lab4.html" class="btn">🏠 Înapoi la site</a>
  </div>
</body>
</html>""")
