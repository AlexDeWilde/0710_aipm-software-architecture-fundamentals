# Room-Booking Prototype: Build Plan (Monolith)

*A plan for building a small room-booking web app, written for people who are
new to software architecture. This document is meant to become a set of
visuals (diagrams and charts) for a class presentation.*

---

## 1. What we are building, in one sentence

A simple website where someone can look at meeting rooms, pick an open time
slot, book it under their name, and see that booking still there after they
refresh the page — with a clear "sorry, that's taken" message if two people
try to book the same slot.

This is the **monolith** version: one single application does everything.
Later, we compare it to a version where the work is split across multiple
small applications.

> **Visual aid suggestion — Title slide diagram**
> A simple horizontal diagram with three boxes connected by arrows:
> `Browser` → `API` → `Database`, with a dotted box drawn around all three
> labeled "One Application (Monolith)". This becomes the recurring visual
> anchor for the whole deck — reuse it at the top of every later slide,
> highlighting whichever box is being discussed.

---

## 2. The five things it must do (acceptance criteria)

These are the rules everyone will use to judge whether the build actually
works. Nothing more, nothing less.

1. See the rooms and which time slots are free.
2. Make a booking with a name, room, date, and time.
3. Get clearly told "no" if the slot is already booked.
4. Refresh the browser — the booking is still there.
5. See a clear confirmation message right after booking.

> **Visual aid suggestion — Checklist graphic**
> A vertical checklist/scorecard with 5 rows (one per rule above), each with
> an icon (eye, calendar, stop sign, refresh arrow, checkmark). This same
> checklist can reappear at the end of the deck with checkmarks filled in
> once the build is tested, to visually show "we promised 5 things, we
> delivered 5 things."

---

## 3. Plain-language explanation of the three layers

| Layer | Beginner explanation | What it actually is |
|---|---|---|
| **Browser interface** | The page a person sees and clicks on. It only shows information and collects what the person types — it does not decide anything on its own. | Plain HTML, CSS, and JavaScript |
| **API** | The "front desk clerk." Every request from the browser goes through it. It is the only place allowed to decide "yes, that booking is fine" or "no, that slot is taken." | FastAPI (a Python web framework) |
| **Database** | The "filing cabinet." It remembers rooms and bookings even after the browser is closed or refreshed. | SQLite (a single local file, no server needed) |

**Why the browser can't skip the API and write to the database directly:**
if it could, nothing would stop two people from double-booking the same
room at the same time. The API is the one gatekeeper that enforces the
booking rule.

> **Visual aid suggestion — "Why an API?" comparison diagram**
> Two small side-by-side diagrams:
> - Left, labeled "Not this": `Browser` with an arrow straight into
>   `Database`, with a red X over the arrow.
> - Right, labeled "This": `Browser` → `API` → `Database`, with a small
>   green checkmark next to the API box and the label "conflict rule
>   enforced here."

---

## 4. How a booking actually flows through the system

### 4a. A successful booking

1. Person fills in name, room, date, time and clicks "Book."
2. Browser sends that information to the API.
3. API asks the database: "is this room already booked at this date/time?"
4. Database says no.
5. API tells the database to save the new booking.
6. API tells the browser "success."
7. Browser shows a confirmation message.

### 4b. A conflicting booking

1. A second person tries to book the *same* room, date, and time.
2. Browser sends that information to the API.
3. API asks the database the same question.
4. Database says: that combination already exists (it physically refuses
   to store a duplicate — this is enforced as a rule inside the filing
   cabinet itself, not just something the clerk remembers to check).
5. API tells the browser "sorry, that slot is taken," with a clear message.
6. Browser shows the rejection — no booking is created.

> **Visual aid suggestion — Two side-by-side sequence diagrams**
> Two "swim lane" sequence diagrams sharing the same three lanes
> (`Browser`, `API`, `Database`):
> - Diagram A, titled "Successful booking," with arrows going right
>   (request) then left (response), ending in a green "Confirmed" box.
> - Diagram B, titled "Conflicting booking," same shape, but ending in a
>   red "Rejected — slot already booked" box.
> Placing them side by side makes the difference in outcome very visible
> even though the steps look almost identical.

---

## 5. What the database remembers

Two simple tables:

| Table | Holds | Example |
|---|---|---|
| **Rooms** | The list of bookable rooms | `1, "Room A"` / `2, "Room B"` |
| **Bookings** | Who booked which room, for which date and time | `1, room=1, "Alex", 2026-07-10, 14:00` |

The database has one important safety rule built in: **it will not allow two
rows with the same room + date + time.** This is what actually makes rule
#3 ("reject conflicts") reliable — even if the API code had a bug, the
database itself would refuse the duplicate.

> **Visual aid suggestion — Simple ER (entity relationship) diagram**
> Two boxes, "Rooms" and "Bookings," connected by a line (one room can have
> many bookings). Inside the "Bookings" box, visually highlight the three
> fields `room`, `date`, `time` together in a colored outline with a small
> lock icon and the caption "these three together must be unique."

---

## 6. The pieces we will create (file structure)

```
room-booking/
├── app/
│   ├── main.py          -> the API: receives requests, applies the booking rule
│   ├── db.py             -> talks to the database file, sets it up
│   └── static/
│       ├── index.html    -> the page layout (rooms, slots, booking form)
│       ├── app.js         -> talks to the API from the browser
│       └── styles.css     -> appearance
├── requirements.txt        -> the two Python packages needed (fastapi, uvicorn)
└── booking.db              -> the database file, created automatically when it first runs
```

> **Visual aid suggestion — Annotated file tree diagram**
> A simple folder/file tree graphic (icons for folder vs. file) matching the
> block above, with a short color-coded tag next to each file showing which
> layer it belongs to: blue = "Browser," green = "API," orange = "Database."
> This reinforces that the three layers live in separate files even though
> they run as one application.

---

## 7. The API's three jobs (endpoints)

| What the browser asks for | What it gets back |
|---|---|
| "Show me the rooms" | The list of rooms |
| "Show me what's booked for this room on this date" | The list of already-taken time slots |
| "Book this room, date, time, for this name" | Either "confirmed" or "sorry, taken" with a clear message |

> **Visual aid suggestion — Simple table-as-chart**
> Render the table above as a clean 3-row "request/response" card layout
> instead of a plain table — one card per row, icon on the left (eye,
> calendar, checkmark), request text in the middle, response text on the
> right. Works well as a single presentation slide.

---

## 8. How to run it locally (no cloud, no accounts needed)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# then open http://localhost:8000 in a browser
```

---

## 9. How we will test it (mapped to the 5 rules)

| # | Rule | How we will check it |
|---|---|---|
| 1 | See rooms and available slots | Open the page, confirm rooms and slots appear, booked ones look different from open ones |
| 2 | Create a booking | Fill the form, submit, confirm it is accepted |
| 3 | Reject a conflict | Submit the exact same room/date/time again, confirm a clear rejection message appears and no duplicate is created |
| 4 | Survive a refresh | Refresh the browser, confirm the booking from step 2 is still shown as booked |
| 5 | Show a confirmation | Confirm a visible confirmation message appears right after a successful booking |

> **Visual aid suggestion — Test scorecard**
> Reuse the "5 rules" checklist graphic from section 2, but this time as a
> results table with three columns: Rule / Steps taken / Pass or Fail. This
> is the slide to fill in live during the class demo.

---

## 10. What this build deliberately does *not* include, and why

- No sign-in or accounts — keeps the focus on booking logic, not identity.
- No real calendar integration, email, or payments — out of scope for this
  exercise.
- No cloud deployment — runs entirely on a local machine.
- No visual design system — plain styling only, so the architecture stays
  the visible thing, not the polish.

> **Visual aid suggestion — "In scope / Out of scope" split diagram**
> A simple two-column diagram: left column "In scope" with icons for
> rooms/booking/confirmation; right column "Out of scope" with icons for
> sign-in, email, payments, cloud, each with a small "not built" tag. Useful
> for setting audience expectations before the demo.

---

## 11. Known risks and trade-offs (things to watch for)

| Risk | Plain-language explanation |
|---|---|
| One filing cabinet, one clerk | Because everything is one application, if it crashes, both the "show rooms" feature and the "make a booking" feature go down together. |
| SQLite is a single file | Great for a local demo; a real product with many people booking at once would likely need a sturdier database. |
| Fixed time slots | We use whole-hour slots to keep the conflict rule simple, not flexible meeting lengths. |
| No login | Anyone can type any name — fine for a prototype, not for a real workplace tool. |

> **Visual aid suggestion — Risk matrix**
> A simple 2x2 or traffic-light table: Risk (rows) vs. Likelihood / Impact
> (columns), color-coded green/yellow/red. Keeps the "risks" conversation
> visual rather than a wall of text, and previews the comparison we'll do
> later against the multi-service version.

---

## 12. Where this fits in the bigger picture

This monolith is the first of two prototypes for the same product. Later,
we will build a second version that splits the confirmation step into its
own small service, and compare the two using this exact same plan and the
same five rules.

> **Visual aid suggestion — "Coming next" preview diagram**
> The same three-box diagram from the title slide (`Browser → API →
> Database`), placed next to a second, slightly more complex diagram
> showing `Browser → Booking API → Booking Database`, with a branch down to
> `Notification Service → Notification Database`. Gray out / fade the
> second diagram with a "coming in part 2" label, so it's clearly a preview
> and not part of today's build.

---

*This plan has been implemented and committed (`room-booking/`), along with
a second, multi-service variant (`room-booking-multiservice/`) previewed in
section 12. All five acceptance criteria in section 9 have been verified
against the running monolith. Remaining: the visual aids called out
throughout this document, and an equivalent write-up for the multi-service
variant.*
