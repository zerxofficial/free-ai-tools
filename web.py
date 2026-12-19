#!/usr/bin/env python3
# web.py — serves the Zerx Cipher frontend with path-bound HMAC verification
import os
import time
import hmac
import hashlib
from flask import Flask, request, send_from_directory, abort, Response

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=None)

LINK_SECRET = os.environ.get(
    "LINK_SECRET",
    "zE4o-jRvHuJiSbw-bg72aeygBJ-In52YqBj_oV-PuYoYlmrIhf_jhjzThgCmShLt",
)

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

STATIC_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
    ".css", ".js", ".woff", ".woff2", ".ttf", ".webp",
}

DENY_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Access Denied</title></head>
<body style="margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0f1220;color:#e5e7eb;font-family:-apple-system,BlinkMacSystemFont,sans-serif;padding:24px;text-align:center;">
<div style="max-width:340px;">
<div style="font-size:40px;margin-bottom:16px;">🔒</div>
<div style="font-size:16px;font-weight:600;margin-bottom:8px;">Access Denied</div>
<div style="font-size:13.5px;color:#94a3b8;line-height:1.5;">
This link is invalid or expired. Request a new link from the Telegram bot.
</div>
</div>
</body></html>"""

def _sign(payload: str) -> str:
    return hmac.new(LINK_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()[:32]

def _norm_scope(path: str) -> str:
    p = (path or "/").split("?", 1)[0]
    if not p:
        return "/"
    if len(p) > 1:
        p = p.rstrip("/")
    return p

def verify_request(scope: str) -> bool:
    uid_s = request.args.get("id", "")
    tok = request.args.get("t", "")
    if not uid_s.isdigit() or not tok:
        return False
    try:
        exp_s, sig = tok.split(".", 1)
        exp = int(exp_s)
    except Exception:
        return False
    if exp < int(time.time()):
        return False
    expected = _sign(f"{uid_s}.{exp}.{_norm_scope(scope)}")
    return hmac.compare_digest(expected, sig)

def deny():
    resp = Response(DENY_HTML, status=403, mimetype="text/html; charset=utf-8")
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/")
def root():
    if not verify_request("/"):
        return deny()
    resp = send_from_directory(BASE_DIR, "index.html")
    resp.headers["Cache-Control"] = "no-store"
    return resp

@app.route("/<path:name>")
def serve(name):
    clean = name.strip("/")

    # 1) Static assets (images/css/js/fonts/icons) allowed so pages render
    ext = os.path.splitext(clean)[1].lower()
    if ext in STATIC_EXTS:
        full = os.path.abspath(os.path.join(BASE_DIR, clean))
        if full.startswith(BASE_DIR + os.sep) and os.path.isfile(full):
            return send_from_directory(BASE_DIR, clean)
        abort(404)

    # 2) Block direct .html access completely
    if clean.lower().endswith(".html"):
        return deny()

    # 3) Short token-bound routes (/loc, /facebook, ...)
    if clean in ROUTES:
        if not verify_request("/" + clean):
            return deny()
        resp = send_from_directory(BASE_DIR, ROUTES[clean])
        resp.headers["Cache-Control"] = "no-store"
        return resp

    # 4) Device Monitor links: /track/<slug>
    if clean.startswith("track/"):
        slug = clean[len("track/"):].strip("/")
        if not slug or "/" in slug:
            return deny()
        if not verify_request(f"/track/{slug}"):
            return deny()
        resp = send_from_directory(BASE_DIR, "track.html")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    abort(404)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)