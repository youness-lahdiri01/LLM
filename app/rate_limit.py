"""Atomic sliding-window quota shared by sessions using the same SQLite file."""
import math
import sqlite3
import time
from pathlib import Path

RATE_DB = Path(__file__).resolve().with_name("request_quota.db")
MAX_REQUESTS = 3
WINDOW_SECONDS = 300


def allow_request(account_id, *, now=None):
    timestamp = time.time() if now is None else now
    db = sqlite3.connect(str(RATE_DB), timeout=5, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS requests (account TEXT NOT NULL, at REAL NOT NULL)")
        db.execute("CREATE INDEX IF NOT EXISTS requests_account_time ON requests(account, at)")
        db.execute("DELETE FROM requests WHERE at <= ?", (timestamp - WINDOW_SECONDS,))
        count, oldest = db.execute(
            "SELECT COUNT(*), MIN(at) FROM requests WHERE account = ?", (str(account_id),)
        ).fetchone()
        if count >= MAX_REQUESTS:
            db.commit()
            return False, max(1, math.ceil(oldest + WINDOW_SECONDS - timestamp))
        db.execute("INSERT INTO requests(account, at) VALUES (?, ?)", (str(account_id), timestamp))
        db.commit()
        return True, 0
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
