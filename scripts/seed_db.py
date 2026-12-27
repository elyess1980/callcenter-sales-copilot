import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "database/copilot.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

con = sqlite3.connect(DB_PATH)
con.execute(
    "CREATE TABLE IF NOT EXISTS customers "
    "(id TEXT PRIMARY KEY, name TEXT, company TEXT, last_order TEXT, notes TEXT)"
)
con.execute(
    "INSERT OR REPLACE INTO customers VALUES ('C-1','Alice','Acme','Order #42','VIP')"
)
con.commit()
con.close()
print("seeded", DB_PATH)
