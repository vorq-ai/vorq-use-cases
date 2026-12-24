import hashlib

import db


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def check(email, password):
    rows = db.query("SELECT id, password_hash FROM users WHERE email = ?", (email,))
    if rows and rows[0]["password_hash"] == hash_password(password):
        return rows[0]
    return None
