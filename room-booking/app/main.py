"""Room-booking API and static frontend, served as a single application.

Layers, in one file each:
- browser interface  -> app/static/
- API + booking rule -> this file
- database access    -> app/db.py
"""

import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import db

SLOTS = [
    "09:00", "10:00", "11:00", "12:00",
    "13:00", "14:00", "15:00", "16:00", "17:00",
]

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Room Booking Prototype")


@app.on_event("startup")
def on_startup():
    db.init_db()


class BookingRequest(BaseModel):
    name: str
    room_id: int
    date: str
    time: str


@app.get("/api/rooms")
def list_rooms():
    conn = db.get_connection()
    try:
        rows = conn.execute("SELECT id, name FROM rooms ORDER BY id").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


@app.get("/api/availability")
def get_availability(room_id: int, date: str):
    conn = db.get_connection()
    try:
        room = conn.execute("SELECT id FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if room is None:
            raise HTTPException(status_code=404, detail="Room not found.")

        booked_rows = conn.execute(
            "SELECT time FROM bookings WHERE room_id = ? AND date = ?",
            (room_id, date),
        ).fetchall()
        booked_times = {row["time"] for row in booked_rows}

        return {
            "room_id": room_id,
            "date": date,
            "slots": [
                {"time": slot, "available": slot not in booked_times}
                for slot in SLOTS
            ],
        }
    finally:
        conn.close()


@app.post("/api/bookings", status_code=201)
def create_booking(booking: BookingRequest):
    if booking.time not in SLOTS:
        raise HTTPException(status_code=400, detail="Not a valid time slot.")
    if not booking.name.strip():
        raise HTTPException(status_code=400, detail="Name is required.")

    conn = db.get_connection()
    try:
        room = conn.execute(
            "SELECT id, name FROM rooms WHERE id = ?", (booking.room_id,)
        ).fetchone()
        if room is None:
            raise HTTPException(status_code=404, detail="Room not found.")

        try:
            cursor = conn.execute(
                "INSERT INTO bookings (room_id, name, date, time) VALUES (?, ?, ?, ?)",
                (booking.room_id, booking.name.strip(), booking.date, booking.time),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"{room['name']} is already booked on {booking.date} "
                    f"at {booking.time}."
                ),
            )

        return {
            "id": cursor.lastrowid,
            "room_id": booking.room_id,
            "room_name": room["name"],
            "name": booking.name.strip(),
            "date": booking.date,
            "time": booking.time,
        }
    finally:
        conn.close()


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
