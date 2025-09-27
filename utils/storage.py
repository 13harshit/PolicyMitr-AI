import sqlite3

DB_NAME = "policy_app.db"

def create_table():
    """Creates necessary tables if they do not exist."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS policies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            summary TEXT,
            simplified TEXT
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_title TEXT,
            username TEXT,
            rating INTEGER,
            feedback TEXT
        )
        """)
        conn.commit()

def insert_policy(title, summary, simplified):
    """Inserts a processed policy."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO policies (title, summary, simplified) VALUES (?, ?, ?)",
                     (title, summary, simplified))
        conn.commit()

def fetch_all_policies():
    """Fetches all saved policies."""
    with sqlite3.connect(DB_NAME) as conn:
        return conn.execute("SELECT id, title, summary, simplified FROM policies").fetchall()

def delete_policy(policy_id):
    """Deletes a policy by ID."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM policies WHERE id=?", (policy_id,))
        conn.commit()

def save_feedback(policy_title, username, rating, feedback):
    """Stores user feedback."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO feedback (policy_title, username, rating, feedback) VALUES (?, ?, ?, ?)",
                     (policy_title, username, rating, feedback))
        conn.commit()
