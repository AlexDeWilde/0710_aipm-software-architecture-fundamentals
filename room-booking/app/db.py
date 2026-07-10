"""SQLite access for the room-booking prototype.

One file, no server: `booking.db` lives next to this project and is created
automatically the first time the app starts.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "booking.db"

DEFAULT_ROOMS = ["Room A", "Room B", "Room C"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL REFERENCES rooms(id),
                name TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                UNIQUE (room_id, date, time)
            )
            """
        )
        existing = conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0]
        if existing == 0:
            conn.executemany(
                "INSERT INTO rooms (name) VALUES (?)",
                [(name,) for name in DEFAULT_ROOMS],
            )
        conn.commit()
    finally:
        conn.close()
