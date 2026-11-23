import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).parent / "data" / "complaints.db"
CATEGORY_OPTIONS = ["Food quality", "Hygiene", "Water", "Service", "Menu", "Other"]

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'normal',
            location TEXT DEFAULT '',
            student TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )""")

def add_complaint(transcript, category, priority="normal", location="", student=""):
    if not transcript or not transcript.strip():
        raise ValueError("Complaint text cannot be empty")
    if category not in CATEGORY_OPTIONS:
        category = "Other"
    if priority not in {"low", "normal", "high"}:
        priority = "normal"
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO complaints (transcript,category,priority,location,student,created_at) VALUES (?,?,?,?,?,?)",
            (transcript.strip(), category, priority, location.strip(), student.strip(), datetime.now(timezone.utc).isoformat(timespec="seconds")))
        return cur.lastrowid

def list_complaints(category=None, status=None):
    query = "SELECT id, transcript, category, priority, location, student, status, created_at FROM complaints WHERE 1=1"
    args = []
    if category:
        query += " AND category = ?"; args.append(category)
    if status:
        query += " AND status = ?"; args.append(status)
    query += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(query, args).fetchall()]

def update_status(complaint_id, status):
    if status not in {"Open", "In progress", "Resolved"}:
        raise ValueError("Invalid status")
    with get_connection() as conn:
        conn.execute("UPDATE complaints SET status=? WHERE id=?", (status, int(complaint_id)))
