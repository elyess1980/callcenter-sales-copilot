import sqlite3
import os

DB = os.getenv("DB_PATH", "database/copilot.db")


def _conn():
    return sqlite3.connect(DB)


def customer_lookup(user_id):
    try:
        con = _conn()
        cur = con.cursor()
        cur.execute("SELECT name, company, last_order, notes FROM customers WHERE id=?", (user_id,))
        row = cur.fetchone()
        con.close()
        if not row:
            return "no customer found"
        return {"name": row[0], "company": row[1], "last_order": row[2], "notes": row[3]}
    except Exception as e:
        return {"error": str(e)}