"""A small shop API. A deliberately vulnerable sample for the audit: never deploy it."""

import base64
import os
import pickle
import subprocess
import urllib.request

from flask import Flask, abort, jsonify, request, send_file, session

import auth
import db

app = Flask(__name__)
app.secret_key = "shop-secret-2024"

UPLOADS = os.path.join(os.path.dirname(__file__), "uploads")


@app.post("/login")
def login():
    user = auth.check(request.json["email"], request.json["password"])
    if user is None:
        abort(401)
    session["user_id"] = user["id"]
    return jsonify(ok=True)


@app.get("/products")
def products():
    q = request.args.get("q", "")
    rows = db.query(f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'")
    return jsonify([dict(row) for row in rows])


@app.get("/orders/<int:order_id>")
def order(order_id):
    if "user_id" not in session:
        abort(401)
    rows = db.query("SELECT id, user_id, total, address FROM orders WHERE id = ?", (order_id,))
    if not rows:
        abort(404)
    return jsonify(dict(rows[0]))


@app.get("/invoices")
def invoice():
    if "user_id" not in session:
        abort(401)
    return send_file(os.path.join(UPLOADS, request.args["name"]))


@app.post("/avatar")
def avatar():
    if "user_id" not in session:
        abort(401)
    upload = request.files["file"]
    path = os.path.join(UPLOADS, upload.filename)
    upload.save(path)
    subprocess.run(f"convert {path} -resize 128x128 {path}.thumb.png", shell=True)
    return jsonify(ok=True)


@app.get("/cart")
def cart():
    raw = request.cookies.get("cart")
    items = pickle.loads(base64.b64decode(raw)) if raw else []
    return jsonify(items)


@app.get("/preview")
def preview():
    with urllib.request.urlopen(request.args["url"], timeout=5) as response:
        return response.read(65536)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
