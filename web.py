#!/usr/bin/env python3
# web.py — serves the Zerx Cipher frontend HTML files as a Flask Web Service
import os
from flask import Flask, send_from_directory, redirect, abort

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")

ROUTES = {
    "facebook":  "facebook.html",
    "instagram": "instagram.html",
    "tiktok":    "tiktok.html",
    "twitter":   "twitter.html",
    "paypal":    "paypal.html",
    "freefire":  "freefire.html",
    "snapchat":  "snapchat.html",
    "telegram":  "telegram.html",
    "loc":       "index.html",
}

@app.route("/")
def root():
    # Preserve ?id=...&t=... — index.html reads them itself
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/<path:name>")
def serve(name):
    # 1) Direct file (e.g. /facebook.html, /track.html, /alok.png)
    full = os.path.join(BASE_DIR, name)
    if os.path.isfile(full):
        return send_from_directory(BASE_DIR, name)

    # 2) Short route (e.g. /facebook → /facebook.html)
    if name in ROUTES:
        return send_from_directory(BASE_DIR, ROUTES[name])

    # 3) /track/<slug> → track.html (slug stays in the URL)
    if name.startswith("track/"):
        return send_from_directory(BASE_DIR, "track.html")

    # 4) Fallback
    abort(404)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)