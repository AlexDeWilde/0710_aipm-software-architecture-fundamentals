# Room-Booking: Monolith vs. Multi-Service Comparison

*Completed from observed behavior (this session's own testing), per Part 8
of [06-session-handout.md](06-session-handout.md). Cross-reference:
[templates/prototype-brief.md](templates/prototype-brief.md) "Evidence
From Testing" for the raw test results this table is drawn from.*

| Question | Monolith (`room-booking/`) | Multi-service (`room-booking-multiservice/`) |
|---|---|---|
| How many components must run locally? | One process, one venv, one database file (`booking.db`). | Two processes (`booking_service`, `notification_service`), one shared venv, two database files (`booking.db`, `notifications.db`). |
| Who owns the booking rule and booking data? | The single app owns both — `app/main.py` (rule) and `app/db.py` (data), one `booking.db`. | `booking_service` exclusively. `notification_service` has no access to `booking.db` at all — verified by reading its `db.py`, which only defines a `notifications` table with no foreign key into booking data. |
| How does confirmation happen? | In-process: the same request handler that writes the booking builds and returns the confirmation payload. | `booking_service` commits the booking first, then fires an outbound HTTP `POST` to `notification_service` (best-effort, wrapped in try/except). The browser's confirmation does not wait on that call succeeding. |
| What changes to add cancellation notifications? | Add a `DELETE` endpoint and update the frontend — one file, one app, no new contract. | The same `DELETE` endpoint on `booking_service`, *plus* a new outbound event type ("cancelled") and a new endpoint/table on `notification_service` to receive it. Touches two codebases and a shared payload contract instead of one. |
| What fails when one component is unavailable? | Everything fails together — the one process being down means no browsing and no booking. | Verified directly: with `notification_service` stopped, a booking against `booking_service` still returned `201` and persisted; the confirmation was silently lost with no retry. If `booking_service` is down, nothing works — `notification_service` alone can't take bookings. |
| What logs or metrics would you need first? | One process's request/error log covers the whole user journey. | Two logs to correlate. Critically, a notification delivery failure is invisible from `booking_service`'s own success response — you'd need a separate notification-delivery-rate metric to ever notice bookings whose confirmations were dropped. |
| What is easier for Claude Code to change safely? | Yes — the whole flow lives in ~150 lines across two files, easy for the agent (or a human) to hold in context at once. | Harder — a change to the booking→notification contract requires touching both services consistently; the agent (or reviewer) has to reason about two processes and a shared HTTP payload shape instead of one. |

## Three most meaningful risks / open questions

1. **Silent notification loss has no retry.** Confirmed by direct testing:
   a booking made while `notification_service` is down succeeds and
   persists, but that confirmation is gone forever once the service comes
   back up. Open question: is that acceptable for this product's actual
   use case, or does shipping the multi-service version require an outbox
   / retry mechanism first?
2. **The notification service address is hardcoded** (`http://localhost:8001/notifications`
   in `booking_service/app/main.py`). Fine for a local demo; would not
   survive a real deployment where service addresses aren't fixed. Open
   question: at what point does this need real service discovery or
   configuration instead of a constant?
3. **The multi-service split has no product benefit yet.** Both variants
   pass identical acceptance criteria and show the same user-facing
   confirmation. The only observed difference is operational risk (item 1)
   with no corresponding capability gained (no real external notification
   channel, no independent team ownership, no measured load). Open
   question: what concrete requirement would need to exist before this
   trade-off pays for itself? (See [room-booking-adr.md](room-booking-adr.md)
   for the recommendation this leads to.)
