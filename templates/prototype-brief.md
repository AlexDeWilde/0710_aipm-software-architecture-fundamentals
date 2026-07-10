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

- **What worked:** Monolith — all five acceptance criteria manually verified in the browser on 2026-07-10: rooms/slots visible, booking created, conflicting booking rejected with a clear message, booking survived a refresh, confirmation shown on success.
- **What failed or was unclear:** Nothing failed in the monolith. (To be updated after testing the multi-service version, including the extra failure case: what the user experiences when the notification component is unavailable.)
- **What changed between variants:** To be filled in after the multi-service prototype is built and tested.
