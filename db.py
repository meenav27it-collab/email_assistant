import sqlite3
from datetime import datetime

DB_NAME = "emails.db"


# -----------------------------
# INIT DATABASE
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        input_text TEXT,
        subject TEXT,
        body TEXT,
        cta TEXT,
        sentiment TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# SAVE EMAIL
# -----------------------------
def save_email(input_text, subject, body, cta, sentiment):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO emails (input_text, subject, body, cta, sentiment, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        input_text,
        subject,
        body,
        cta,
        sentiment,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


# -----------------------------
# GET HISTORY
# -----------------------------
def get_history(limit=10):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT input_text, subject, cta, sentiment, created_at
    FROM emails
    ORDER BY id DESC
    LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()
    conn.close()

    return rows