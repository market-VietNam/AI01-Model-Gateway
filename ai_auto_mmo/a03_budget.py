import sqlite3
from datetime import datetime, timezone, timedelta

LIMIT = 270000

def month():
    return datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m")

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS reservations (id TEXT PRIMARY KEY, store TEXT NOT NULL, period TEXT NOT NULL, amount INTEGER NOT NULL, status TEXT NOT NULL)")
    db.commit()

def reserve(db, attempt_id, store, amount, paid_enabled=False):
    if not paid_enabled or type(amount) is not int or amount <= 0 or not store or not attempt_id:
        return False
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("SELECT 1 FROM reservations WHERE id=?", (attempt_id,)).fetchone():
            db.rollback()
            return False
        period = month()
        total = db.execute("SELECT COALESCE(SUM(amount),0) FROM reservations WHERE period=? OR status='pending'", (period,)).fetchone()[0]
        if total + amount > LIMIT:
            db.rollback()
            return False
        db.execute("INSERT INTO reservations VALUES (?,?,?,?, 'pending')", (attempt_id, store, period, amount))
        db.commit()
        return True
    except BaseException:
        db.rollback()
        raise

def settle(db, attempt_id, actual):
    if type(actual) is not int or actual < 0:
        raise ValueError("Unknown charge: keep reservation pending")
    with db:
        cursor = db.execute("UPDATE reservations SET amount=?,status='settled' WHERE id=? AND status='pending'", (actual, attempt_id))
        if cursor.rowcount != 1:
            raise ValueError("Unknown or already settled attempt")
