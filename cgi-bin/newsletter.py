#!C:/Users/Damian/AppData/Local/Programs/Python/Python313/python.exe
# -*- coding: utf-8 -*-

import sys
import os
import io

# Force UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import re
import csv
import html
import traceback
from datetime import datetime
from urllib.parse import parse_qs

try:
    content_length = int(os.environ.get("CONTENT_LENGTH", 0))
except ValueError:
    content_length = 0

raw_body = sys.stdin.buffer.read(content_length) if content_length > 0 else b""
parsed = parse_qs(raw_body.decode("utf-8", errors="replace"), keep_blank_values=True)

def get_field(name):
    values = parsed.get(name, [""])
    return values[0].strip() if values else ""

fname   = get_field("fname")
lname   = get_field("lname")
email   = get_field("email")
phone   = get_field("phone")
interes = get_field("interes")
mesaj   = get_field("mesaj")

errors = []

if len(fname) < 2:
    errors.append("Prenumele este obligatoriu (minim 2 caractere).")
if len(lname) < 2:
    errors.append("Numele este obligatoriu (minim 2 caractere).")
if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
    errors.append("Adresa de email nu este valida.")
if phone and not re.match(r'^[\+\d\s\-\(\)]{7,20}$', phone):
    errors.append("Formatul telefonului nu este valid.")

def esc(s):
    return html.escape(s)

STYLE = """
<style>
body {
    font-family: Arial, sans-serif;
    background: #faf6ef;
    color: #2c2018;
    text-align: center;
    padding: 40px;
}
.card {
    background: white;
    max-width: 600px;
    margin: auto;
    padding: 30px;
    border-radius: 12px;
    border: 1px solid #ddd;
}
h1 { color: #7a1f2e; }
ul { text-align: left; display: inline-block; }
a, button {
    display: inline-block;
    margin-top: 20px;
    background: #7a1f2e;
    color: white;
    text-decoration: none;
    border: none;
    padding: 12px 20px;
    border-radius: 8px;
    cursor: pointer;
}
</style>
"""

response = ""

if errors:
    errors_html = "".join(f"<li>{esc(err)}</li>" for err in errors)
    response = f"""<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="UTF-8">
<title>Erori</title>
{STYLE}
</head>
<body>
<div class="card">
    <h1>Date incorecte</h1>
    <p>Formularul conține erori:</p>
    <ul>{errors_html}</ul>
    <button onclick="history.back()">Înapoi</button>
</div>
</body>
</html>"""
else:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(script_dir, "abonati.csv")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_exists = os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0

    with open(csv_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "prenume", "nume", "email", "telefon", "interes", "mesaj"])
        writer.writerow([timestamp, fname, lname, email, phone, interes, mesaj])

    response = f"""<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="UTF-8">
<title>Abonare reușită</title>
{STYLE}
</head>
<body>
<div class="card">
    <h1>Mulțumim, {esc(fname)} {esc(lname)}!</h1>
    <p>Te-ai abonat cu succes la newsletter.</p>
    <p>Email: <strong>{esc(email)}</strong></p>
    <a href="/turism-moldova-lab4.html">Înapoi la site</a>
</div>
</body>
</html>"""

try:
    sys.stdout.write("Content-Type: text/html; charset=utf-8\r\n\r\n")
    sys.stdout.write(response)
except Exception as e:
    sys.stderr.write(f"Eroare script: {str(e)}\n")
    sys.stderr.write(traceback.format_exc())
    sys.stdout.write("Content-Type: text/html; charset=utf-8\r\n\r\n")
    sys.stdout.write(f"<pre>Eroare: {str(e)}</pre>")