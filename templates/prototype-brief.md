# Prototype Brief

## Product

- **Product name:** Room Booking (Shared Office)
- **Target user:** An employee in a shared office who needs to reserve a meeting room.
- **Problem to solve:** People double-book rooms because there is no shared, trustworthy view of what is free.
- **Success moment:** A person picks an open slot, submits a booking, and immediately sees a clear confirmation that it is theirs.

## Core User Journey

Describe the smallest end-to-end journey both prototypes must support.

1. Browse rooms and see which time slots are free for a chosen date.
2. Submit a name, room, date, and time to create a booking.
3. See a clear confirmation on success, or a clear rejection if that slot is already booked — and the booking still shows as booked after a browser refresh.

## Required Capabilities

- A browser-based interface.
- A backend API.
- Persistent storage for bookings.
- A visible confirmation or notification after a successful booking.

## Acceptance Criteria

- A participant can see available rooms and time slots.
- A participant can create a booking with a name, room, date, and time.
- A conflicting booking is rejected with a clear message.
- Refreshing the browser does not lose a confirmed booking.
- The application shows a confirmation after a successful booking.

## Constraints

- Build only the core user journey. Do not add sign-in, payments, calendars,
  email delivery, or production deployment.
- Use local development data only. Do not enter personal or sensitive data.
- The agent must explain how to run and test the prototype.
- The agent must not commit, push, install unrelated tooling, or connect external
  services without approval.

## Architecture Variant

- **Variant:** Monolith (built first, `room-booking/`), then Multi-service (`room-booking-multiservice/`)
- **Why this variant is being tested:** The monolith establishes the fastest possible baseline — one application owns the interface, API, conflict rule, and data. The multi-service version tests what changes when the confirmation step is pulled out into its own component with its own data store, using the exact same brief and acceptance criteria.
- **Expected trade-off:** The monolith should be quicker to build, run, and reason about, with one failure domain. The multi-service version should separate the notification concern from the booking rule, but add a network call between services, a second database, and a new failure mode (booking succeeding while notification silently fails).

## Evidence From Testing

- **What worked:** Monolith — all five acceptance criteria manually verified in the browser on 2026-07-10: rooms/slots visible, booking created, conflicting booking rejected with a clear message, booking survived a refresh (including a full server process restart), confirmation shown on success.
  Multi-service — all five acceptance criteria re-verified against `booking_service` on 2026-07-13: rooms/slots visible, booking created (`201`), conflicting booking rejected (`409`, no duplicate row), booking survived a server restart, confirmation message rendered from the API response. Plus the extra cross-service check: a successful booking against `booking_service` appeared in `notification_service`'s feed (`GET /notifications`) within seconds.
- **What failed or was unclear:** Nothing failed under normal operation in either variant. The one deliberately-tested failure case: with `notification_service` stopped, a booking against `booking_service` still returned `201` and persisted (`booking_service` logged `notification call failed, booking still stands` and did not roll back). After restarting `notification_service`, that booking never appeared in the confirmation feed — it was permanently lost, since there is no retry mechanism. This is a real, observed trade-off, not a hypothesis.
- **What changed between variants:** The booking rule, conflict rejection, and persistence behavior are identical between the two variants — same schema, same `UNIQUE(room_id, date, time)` constraint, same responses. What's new in the multi-service version is a second component and a second database (`notification_service` / `notifications.db`), connected by one outbound HTTP call from `booking_service` made only after a booking commits. That call is best-effort: its failure never blocks or reverses the booking, but it does mean confirmations can be silently dropped if the notification service is down at the wrong moment — a failure mode the monolith cannot have, since it has only one process to be up or down.
