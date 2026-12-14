import os, sqlite3

HERE = os.path.dirname(__file__)
DB_PATH = os.path.join(HERE, "..", "database", "students.db")
SCHEMA = os.path.join(HERE, "..", "database", "schema.sql")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_conn() as conn, open(SCHEMA, encoding="utf-8") as f:
        conn.executescript(f.read())
