"""Notification service: owns its own confirmation feed only.

It never reads or writes the booking database. The only thing it knows
about a booking is whatever the booking service includes in its call.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import db

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Notification Service")


@app.on_event("startup")
def on_startup():
    db.init_db()


class NotificationRequest(BaseModel):
    booking_id: int
    room_name: str
    name: str
    date: str
    time: str


@app.post("/notifications", status_code=201)
def create_notification(notification: NotificationRequest):
    conn = db.get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO notifications (booking_id, room_name, name, date, time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                notification.booking_id,
                notification.room_name,
                notification.name,
                notification.date,
                notification.time,
            ),
        )
        conn.commit()
        return {"id": cursor.lastrowid, **notification.model_dump()}
    finally:
        conn.close()


@app.get("/notifications")
def list_notifications():
    conn = db.get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM notifications ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
