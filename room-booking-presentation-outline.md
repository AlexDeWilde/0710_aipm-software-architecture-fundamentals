# Room Booking: Monolith vs. Multi-Service — Presentation Outline

*Content brief for slide design. Structure follows the five sections required
by [07-final-review-and-presentation.md](07-final-review-and-presentation.md).
Every claim below is drawn from this repo's existing deliverables — no new
claims are introduced here. Source file is named after each bullet so the
design pass can pull exact wording, code, or numbers if needed.*

---

## 1. Product Scope and Test Contract

**Which user problem did we choose?**
Employees in a shared office double-book meeting rooms because there is no
shared, trustworthy view of what's free.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Product)*

**Which five acceptance criteria did both prototypes have to meet?**
1. See the rooms and which time slots are free.
2. Make a booking with a name, room, date, and time.
3. Get clearly told "no" if the slot is already booked.
4. Refresh the browser — the booking is still there.
5. See a clear confirmation message right after booking.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Acceptance Criteria;
identical wording in [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §2)*

**Which features did we explicitly exclude, and why?**
No sign-in/accounts, no real calendar/email/payments integration, no cloud
deployment, no visual design system — excluded so the comparison stays about
architecture, not about framework polish or unrelated scope.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Constraints;
[room-booking-prototype-plan.md](room-booking-prototype-plan.md) §10)*

**Suggested visual:** the `Browser → API → Database` three-box diagram as the
recurring anchor image, reused/relabeled across sections 2 and 3.
*(Source: [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §1 visual aid note)*

---

## 2. Monolith Prototype

**Component map**
One application, three layers, one process:
`Browser (HTML/CSS/JS)` → `API (FastAPI)` → `Database (SQLite, booking.db)`.
*(Source: [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §3, §6;
code: [room-booking/app/main.py](room-booking/app/main.py), [room-booking/app/db.py](room-booking/app/db.py))*

**Short demo of the core journey**
Open the page → rooms/slots render → fill name/room/date/time → submit →
confirmation shown → refresh → booking still shown as booked.
*(Source: [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §4a)*

**Test result and evidence of persistence**
All five acceptance criteria manually verified in the browser on 2026-07-10:
rooms/slots visible, booking created, conflicting booking rejected with a
clear message, booking survived a refresh *and* a full server process
restart, confirmation shown on success.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Evidence From Testing;
test mapping in [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §9)*

**Where the booking rule and data live**
The booking rule and the data live in the same application:
`app/main.py` enforces the rule, `app/db.py` owns the data, one `booking.db`
file. The database itself enforces `UNIQUE(room_id, date, time)`, so even a
buggy API couldn't create a duplicate.
*(Source: [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §5;
[room-booking-comparison.md](room-booking-comparison.md) row 2)*

**Suggested visual:** side-by-side "successful booking" vs. "conflicting
booking" sequence diagrams (3 lanes: Browser, API, Database).
*(Source: [room-booking-prototype-plan.md](room-booking-prototype-plan.md) §4 visual aid note)*

---

## 3. Multi-Service Prototype

**Component map and contract**
Two processes, two databases:
`Browser` → `Booking Service` (port 8000, owns `booking.db`) → best-effort
outbound `HTTP POST` → `Notification Service` (port 8001, owns
`notifications.db`). The call happens only *after* the booking commits, and
its failure never blocks or reverses the booking.
*(Source: [room-booking-multiservice-plan.md](room-booking-multiservice-plan.md) §3, §4a, §6;
code: [room-booking-multiservice/booking_service/app/main.py](room-booking-multiservice/booking_service/app/main.py),
[room-booking-multiservice/notification_service/app/main.py](room-booking-multiservice/notification_service/app/main.py))*

**Short demo of the same core journey**
Same five steps as the monolith on `localhost:8000`, plus one new check: the
same booking appears in the notification feed at `localhost:8001` within
~3 seconds.
*(Source: [room-booking-multiservice-plan.md](room-booking-multiservice-plan.md) §9, row 6)*

**Data ownership**
`booking_service` exclusively owns the booking rule and booking data.
`notification_service` has no access to `booking.db` at all — confirmed by
reading its `db.py`, which only defines a `notifications` table with no
foreign key into booking data. Its only source of truth is whatever arrives
in the HTTP request body.
*(Source: [room-booking-comparison.md](room-booking-comparison.md) row 2;
[room-booking-multiservice-plan.md](room-booking-multiservice-plan.md) §5)*

**What happens when notification is unavailable**
Verified directly: with `notification_service` stopped, a booking against
`booking_service` still returned `201` and persisted. The confirmation was
silently lost with no retry — the user still sees success, because the
booking genuinely succeeded, but that one confirmation never reaches the
notification feed even after the service comes back up.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Evidence From Testing;
[room-booking-multiservice-plan.md](room-booking-multiservice-plan.md) §4c)*

**Suggested visual:** the four-lane sequence diagram ("Booking succeeds,
notification fails") — commit and browser success shown *before* the failed
notification call, with no arrow leading back from the failure.
*(Source: [room-booking-multiservice-plan.md](room-booking-multiservice-plan.md) §4c visual aid note)*

---

## 4. Recommendation and PM Implications

**Which version for the first release, and why**
The monolith (`room-booking/`). Both variants pass identical acceptance
criteria; the only observed behavioral difference is a new failure mode in
the multi-service version (silent, unretried notification loss), with no
corresponding capability gained yet — no real external notification channel,
no independent team ownership, no measured load.
*(Source: [room-booking-adr.md](room-booking-adr.md) — Decision, Context)*

**Delivery dependencies and operational cost**
Monolith: one process, one venv, one database to run and monitor; a change
like adding cancellation notifications touches one file, one app, no
contract. Multi-service: two processes, two database files; the same
cancellation change touches both codebases plus a shared payload contract
between them.
*(Source: [room-booking-comparison.md](room-booking-comparison.md) rows 1 and 4)*

**Launch risks and first metrics/logs to add**
Monolith: one request/error log covers the whole user journey. If/when
notification logic is extracted later, a notification delivery-rate metric
becomes necessary — otherwise a booking whose confirmation silently failed
is invisible from the booking service's own success response.
*(Source: [room-booking-comparison.md](room-booking-comparison.md) row 6;
[room-booking-adr.md](room-booking-adr.md) — PM Notes)*

**What condition would justify moving to multi-service**
Reconsider when notification volume or reliability requirements become
measurable, a real external delivery channel (email/Slack/push) is added, or
a separate team needs to own and deploy notification logic independently of
booking.
*(Source: [room-booking-adr.md](room-booking-adr.md) — final "Reconsider this decision when" line)*

**Suggested visual:** the ADR's Options Considered table (Monolith vs.
Multi-service, pros/cons) as a single comparison slide.
*(Source: [room-booking-adr.md](room-booking-adr.md) — Options Considered)*

---

## 5. What the Comparison Taught You

**What Claude Code created, and what we verified by testing**
Claude Code generated both prototypes from one shared, approved brief. Every
acceptance criterion was re-tested manually against the running
applications rather than accepted on the agent's report — including the
notification-service-down scenario, which was deliberately triggered and
observed, not assumed.
*(Source: [templates/prototype-brief.md](templates/prototype-brief.md) — Evidence From Testing,
dated 2026-07-10 and 2026-07-13)*

**Which architecture we recommend for the first product release**
The monolith — see Section 4.
*(Source: [room-booking-adr.md](room-booking-adr.md) — Decision)*

**What evidence would make us reconsider that choice later**
Three open questions, in order of weight:
1. Is there a concrete near-term requirement for external notification
   delivery (not just an internal confirmation feed)?
2. Would a different team end up owning notification logic, justifying a
   separate deployable now rather than later?
3. What would an acceptable data-loss rate be for confirmations before
   extraction becomes mandatory rather than optional?
*(Source: [room-booking-comparison.md](room-booking-comparison.md) — Three most meaningful
risks/open questions; [room-booking-adr.md](room-booking-adr.md) — PM Notes, Open questions)*

---

## Appendix: Speaker Notes Draft

```text
We chose a shared-office room-booking tool and used identical acceptance
tests for both versions. The monolith was faster to run and easier to
change because the booking rule, data store, and confirmation behavior
lived in one application. The multi-service version separated notification
work into its own service and database, but introduced a real, tested
failure mode: when the notification service is down, the booking still
succeeds, but its confirmation is silently lost with no retry. For a small
first release, we recommend the monolith. We would reconsider extraction
when notification volume, independent team ownership, or a measurable
data-loss tolerance make the trade-off worth its added operational cost.
```

*(Adapted from the example in [07-final-review-and-presentation.md](07-final-review-and-presentation.md);
substituted with this project's own numbers and observed behavior.)*

No optional extension was implemented in this pass — omit slide-5's
extension callout, or note it as "not attempted, optional per scope."
