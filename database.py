import sqlite3
from pathlib import Path 
from contextlib import closing
DB_PATH = Path(__file__).parent / "study_data.db"


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS study_sessions (
id INTEGER PRIMARY KEY AUTOINCREMENT,
date TEXT NOT NULL,
subject TEXT NOT NULL,
hours REAL NOT NULL,
notes TEXT
);
"""


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_connection()) as conn:
        with conn:
            conn.executescript(CREATE_TABLE_SQL)


def add_session(date, subject, hours, notes=None):
    with closing(get_connection()) as conn:
        with conn:
            cur = conn.execute(
"INSERT INTO study_sessions (date, subject, hours, notes) VALUES (?, ?, ?, ?)",
(date, subject, hours, notes)
)
            return cur.lastrowid


def fetch_all_sessions(order_desc=True):
    order = "DESC" if order_desc else "ASC"
    with closing(get_connection()) as conn:
        cur = conn.execute(f"SELECT * FROM study_sessions ORDER BY date {order}, id {order}")
        return [dict(row) for row in cur.fetchall()]


def fetch_hours_by_date():
    with closing(get_connection()) as conn:
        cur = conn.execute("SELECT date, SUM(hours) AS hours_sum FROM study_sessions GROUP BY date ORDER BY date ASC")
        return [dict(row) for row in cur.fetchall()]


def fetch_hours_by_subject():
    with closing(get_connection()) as conn:
        cur = conn.execute("SELECT subject, SUM(hours) AS total_hours FROM study_sessions GROUP BY subject ORDER BY total_hours DESC")
        return [dict(row) for row in cur.fetchall()]


def delete_session(session_id):
    with closing(get_connection()) as conn:
        with conn:
            cur = conn.execute("DELETE FROM study_sessions WHERE id = ?", (session_id,))
            return cur.rowcount > 0


def export_to_csv(csv_path):
    import csv
    rows = fetch_all_sessions(order_desc=False)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if rows:
            writer.writerow(rows[0].keys())
            for r in rows:
                writer.writerow([r[k] for k in r.keys()])
        else:
            writer.writerow(["id", "date", "subject", "hours", "notes"])


init_db()