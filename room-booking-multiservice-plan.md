# Room-Booking Prototype: Build Plan (Multi-Service)

*Companion plan to [`room-booking-prototype-plan.md`](room-booking-prototype-plan.md).
Same product, same five rules — this time the confirmation step is split out
into its own small service. Written for the same beginner audience, meant to
become slides/visuals for the same class presentation.*

---

## 1. What we are building, in one sentence

The exact same room-booking product as the monolith — but now the
**booking rule** and the **confirmation feed** are two separate applications
that only talk to each other over the network, each with its own database.

> **Visual aid suggestion — Updated title slide diagram**
> Reuse the monolith's `Browser → API → Database` box, faded out and
> labeled "Part 1 (recap)." Next to it, the new diagram: `Browser →
> Booking Service → Booking Database`, with a branch down and across to
> `Notification Service → Notification Database`. Label the connecting
> arrow between the two services "one HTTP call, after a booking succeeds."

---

## 2. Same five rules — nothing added, nothing removed

This is deliberate: splitting the architecture must not change what the
product promises the user. If any of these five behaved differently between
the two builds, that would be a *regression*, not a design trade-off.

1. See the rooms and which time slots are free.
2. Make a booking with a name, room, date, and time.
3. Get clearly told "no" if the slot is already booked.
4. Refresh the browser — the booking is still there.
5. See a clear confirmation message right after booking.

> **Visual aid suggestion**
> Reuse the checklist graphic from the monolith plan unchanged, with a
> subtitle: "Same scorecard, different architecture underneath." This is
> the visual thread that ties both prototypes together for the audience.

---

## 3. Plain-language explanation of the pieces

| Piece | Beginner explanation | What it actually is |
|---|---|---|
| **Browser interface** | Same page as before — shows rooms/slots, collects the booking form. | Plain HTML, CSS, JavaScript (served by the booking service) |
| **Booking service** | The "front desk clerk," same as the monolith's API. Owns the booking rule and the rooms/bookings data. | FastAPI, port 8000 |
| **Booking database** | The filing cabinet for rooms and bookings only. | SQLite file, `booking_service/booking.db` |
| **Notification service** | A separate clerk whose only job is to keep a log of "bookings that were confirmed." It has no say in whether a booking is accepted — by the time it hears about one, the decision is already made. | FastAPI, port 8001 |
| **Notification database** | A second, completely separate filing cabinet — just a list of confirmations received. | SQLite file, `notification_service/notifications.db` |

**What changed vs. the monolith, and what didn't:** the booking rule (reject
duplicates) still lives entirely inside the booking service and its
database — moving to multiple services didn't touch that. What's new is
that *after* a booking succeeds, the booking service makes an outbound HTTP
call to hand the notification service a copy of the confirmation. The two
services never share a database; the notification service only knows what
was in that one HTTP call.

> **Visual aid suggestion — Two-database emphasis diagram**
> Two filing-cabinet icons side by side, connected by a single one-way
> arrow labeled "HTTP POST, booking → notification, after commit." Add a
> small "no shared database" label with a crossed-out line drawn *between*
> the two cabinet icons directly, to make the isolation visually explicit.

---

## 4. How a booking actually flows through the system

### 4a. A successful booking

1. Person fills in name, room, date, time and clicks "Book."
2. Browser sends that information to the booking service.
3. Booking service asks its own database: "is this room already booked at
   this date/time?"
4. Database says no.
5. Booking service saves the new booking and commits it.
6. **Only now** — booking service makes an HTTP call to the notification
   service with the confirmation details.
7. Notification service saves that call to its own database and returns
   success (or fails — see below).
8. Booking service tells the browser "success," regardless of step 7's
   outcome.
9. Browser shows a confirmation message.

### 4b. A conflicting booking

Identical to the monolith: the booking service's own database rejects the
duplicate before the notification service is ever contacted. A rejected
booking never generates a notification — there is nothing to confirm.

### 4c. What happens if the notification service is down or slow
*(new scenario that doesn't exist in the monolith — this is the part worth
spending the most slide time on)*

1. Steps 1–5 above happen exactly the same way; the booking is already
   saved and committed in the booking database.
2. The booking service tries to call the notification service and it
   fails (timed out, crashed, network hiccup).
3. The booking service catches that failure, logs it, and **does not undo
   the booking** and **does not fail the request to the browser.**
4. Browser still shows "success" — because the booking genuinely
   succeeded. The user's confirmation message is not, and should not be,
   dependent on a second service being healthy.
5. The only casualty is that this one booking never appears in the
   notification feed — a gap that would need a retry mechanism to close
   in a real product (deliberately out of scope for this prototype).

> **Visual aid suggestion — Three-path sequence diagram**
> Extend the monolith's two side-by-side sequence diagrams with a third,
> using four lanes now (`Browser`, `Booking Service`, `Booking Database`,
> `Notification Service`): title it "Booking succeeds, notification fails."
> Show the booking commit happening and returning "Confirmed" to the
> browser *before* the failed call to the notification service is even
> drawn, with a small red "call failed, logged, ignored" note on that last
> arrow — no arrow leads back from that failure to the earlier steps. This
> is the single most important diagram for explaining *why* this failure
> mode is safe rather than scary.

---

## 5. What each database remembers

| Database | Owner | Holds |
|---|---|---|
| **booking.db** | Booking service | `rooms` and `bookings` tables — identical schema to the monolith, including the `UNIQUE(room_id, date, time)` rule |
| **notifications.db** | Notification service | One `notifications` table: `booking_id`, `room_name`, `name`, `date`, `time`, `received_at` |

The notification service does not have a foreign key into the booking
database — it *can't*, because it's a separate file the other service
can't see. Its only source of truth is whatever arrives in the HTTP
request body.

> **Visual aid suggestion — Two separate ER diagrams**
> Draw the `Rooms`/`Bookings` ER diagram from the monolith plan exactly as
> before, and a second, much smaller one-box diagram for
> `Notifications` off to the side with no line connecting the two diagrams
> at all — the absence of a connecting line *is* the point.

---

## 6. The pieces we will create (file structure)

```
room-booking-multiservice/
├── booking_service/
│   └── app/
│       ├── main.py          -> API: rooms, availability, booking rule,
│       │                       + the outbound call to notification service
│       ├── db.py             -> booking.db: rooms + bookings tables
│       └── static/
│           ├── index.html    -> the page layout (same as monolith)
│           ├── app.js         -> talks to the booking service from the browser
│           └── styles.css     -> appearance
├── notification_service/
│   └── app/
│       ├── main.py          -> receives confirmations, stores them, lists them
│       ├── db.py             -> notifications.db: one notifications table
│       └── static/
│           └── index.html    -> "Confirmation Feed" page, polls its own API
└── requirements.txt          -> shared: fastapi, uvicorn[standard]
```

> **Visual aid suggestion — Side-by-side file tree comparison**
> Place this file tree next to the monolith's file tree from section 6 of
> the first plan. Color-code by *service* this time (not by layer): one
> color for everything under `booking_service/`, a second color for
> everything under `notification_service/`. The visual takeaway: the
> monolith was one colored block; this is two.

---

## 7. Each service's jobs (endpoints)

**Booking service** (port 8000) — same three jobs as the monolith:

| What the browser asks for | What it gets back |
|---|---|
| "Show me the rooms" | The list of rooms |
| "Show me what's booked for this room on this date" | The list of already-taken time slots |
| "Book this room, date, time, for this name" | "Confirmed" or "sorry, taken" — *and*, behind the scenes, a best-effort call to the notification service |

**Notification service** (port 8001) — new, only two jobs:

| What calls it | What it does |
|---|---|
| Booking service, via `POST /notifications` | Stores one confirmation record |
| Browser, via `GET /notifications` (polled every 3s by the feed page) | Returns the full confirmation feed, newest first |

> **Visual aid suggestion**
> Reuse the "request/response card" layout from the monolith plan for the
> booking service's three jobs, then add two more cards in a visually
> distinct color for the notification service's two jobs — same card
> style, different color, so the audience can tell at a glance which
> service owns which job.

---

## 8. How to run it locally (two processes, one browser tab)

```bash
cd room-booking-multiservice
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# terminal 1
uvicorn booking_service.app.main:app --reload --port 8000
# terminal 2
uvicorn notification_service.app.main:app --reload --port 8001

# then open http://localhost:8000 to book a room,
# and http://localhost:8001 to watch confirmations arrive
```

Both services must be running for the notification feed to fill in — if
only the booking service is up, bookings still succeed (rule 2 still
holds), but nothing ever appears on `localhost:8001`. That's the trade-off
in action, not a bug.

---

## 9. How we will test it (same 5 rules, plus one new scenario)

| # | Rule | How we will check it |
|---|---|---|
| 1 | See rooms and available slots | Open `localhost:8000`, confirm rooms and slots appear |
| 2 | Create a booking | Fill the form on the booking service, submit, confirm it is accepted |
| 3 | Reject a conflict | Submit the exact same room/date/time again against the booking service, confirm rejection and no duplicate |
| 4 | Survive a refresh | Refresh `localhost:8000`, confirm the booking is still shown as booked |
| 5 | Show a confirmation | Confirm a visible confirmation message appears right after a successful booking |
| 6 *(new)* | Confirmation reaches the second service | After a successful booking, open `localhost:8001` and confirm the same booking appears in the feed within ~3 seconds |

> **Visual aid suggestion**
> Reuse the test scorecard from the monolith plan, with row 6 added and
> visually marked "new for the multi-service build" so the audience sees
> this is additive, not a redo of the first five.

---

## 10. What this build deliberately does *not* include, and why

Everything the monolith excludes (section 10 of the first plan), plus:

- **No retry queue for failed notifications** — if the notification
  service is down at the moment of booking, that confirmation is simply
  lost, not retried later. A real system would need a message queue or
  outbox pattern; deliberately out of scope here so the failure mode stays
  simple enough to explain in one slide.
- **No shared database or shared code between the two services** — this
  is intentional, not an oversight, and is the whole point of the exercise.
- **No service discovery** — the notification service's address is a
  hardcoded `http://localhost:8001/notifications` constant, not looked up
  dynamically. Fine for a local demo; would not survive real deployment
  where addresses aren't fixed.

---

## 11. Known risks and trade-offs (things to watch for)

| Risk | Plain-language explanation |
|---|---|
| Two things to run instead of one | Forgetting to start the notification service doesn't break booking, but it silently breaks the feature that depends on it — easy to miss in a demo. |
| Lost notifications | If the notification service is down for even one booking, that confirmation is gone forever — there's no retry. |
| Two databases to keep straight | `booking.db` and `notifications.db` are easy to confuse when debugging, since both use SQLite and live in similarly named folders. |
| Fixed network address | The booking service is hardcoded to look for the notification service at one address; that's brittle outside a local demo. |
| Everything else from the monolith | SQLite-single-file limits, fixed hourly slots, and no login still apply — splitting services didn't fix those. |

> **Visual aid suggestion — Updated risk matrix**
> Take the monolith's risk matrix and add the four new rows above,
> visually distinguished (e.g. a different row background) so the
> audience can see which risks are *new because of* the architecture
> change versus risks that were already there.

---

## 12. Monolith vs. multi-service: the comparison this whole exercise built toward

| | Monolith | Multi-service |
|---|---|---|
| Number of things to deploy/run | 1 | 2 |
| Number of databases | 1 | 2 |
| What happens if the "extra" feature breaks | N/A — it's all one thing | Booking still works; only the confirmation feed is affected |
| Coupling between booking rule and confirmation | Same process, same transaction | Separate process, separate transaction, connected only by one best-effort HTTP call |
| Failure mode introduced | None new | A whole new question: "what if the other service isn't there?" |

This is the punchline for the class: splitting a system into services
doesn't just add lines of code — it adds an entire category of failure
(partial failure, one piece down while another stays up) that a monolith
structurally cannot have, because a monolith only has one "up" or "down."
Whether that trade-off is worth it depends entirely on whether you *want*
one piece to be able to fail without taking the other down with it.

> **Visual aid suggestion — Closing comparison slide**
> A single slide, the two title-slide diagrams (monolith and
> multi-service) side by side one final time, with this table overlaid
> underneath. This should be the last substantive slide before wrap-up —
> it's the "so what" of the entire two-part exercise.

---

*This plan has been implemented and committed
(`room-booking-multiservice/`). All five original acceptance criteria plus
the new cross-service confirmation check (section 9, row 6) have been
verified against the running services. Remaining: the visual aids called
out throughout both plan documents.*
