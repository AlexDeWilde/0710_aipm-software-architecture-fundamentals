# ADR: Start the Room-Booking Product as a Monolith, Not Multi-Service

## Status

Proposed

## Context

We built and tested the same room-booking product twice from one shared
brief ([templates/prototype-brief.md](templates/prototype-brief.md)): once
as a monolith (browser, booking API, and SQLite database in one
application) and once as a multi-service system (a booking service owning
the booking rule and data, plus a separate notification service owning its
own confirmation feed and database, connected by one outbound HTTP call).

Both versions were required to pass the same five acceptance criteria, and
both did. The only behavioral difference observed was a new failure mode in
the multi-service version: when the notification service is unavailable,
the booking still succeeds and persists, but the confirmation is silently
dropped with no retry (verified directly — see
[templates/prototype-brief.md](templates/prototype-brief.md), "Evidence
From Testing").

The product has no current requirement that justifies the added
operational surface of a second service: there is no external notification
channel (email, Slack, push) planned yet, no team that owns notifications
separately from booking, and no measured load or reliability pressure on a
"confirmation" concern distinct from booking itself.

## Decision

Ship the monolith (`room-booking/`) for the first release. Do not extract
the notification/confirmation step into a separate service yet.

## Options Considered

| Option | Pros | Cons |
|---|---|---|
| Monolith (`room-booking/`) | One process to run, deploy, and monitor; one database; no network call between booking and confirmation, so no way for a booking to succeed while its confirmation silently disappears; fastest to build and cheapest to operate for a small first release. | If notification logic grows (e.g. real email/Slack delivery, retries, delivery guarantees), it will eventually crowd the same codebase and database as the booking rule. |
| Multi-service (`room-booking-multiservice/`) | Notification behavior can change, scale, or fail independently of booking; a natural seam if a future team owns notifications separately; matches the shape a real notification integration (email/Slack/push with retries) would eventually need. | Two processes and two databases to run and monitor instead of one; introduces a genuinely new failure mode (booking confirmed, notification silently lost) that does not exist in the monolith; more moving parts for a team of this size to reason about, with no current requirement to justify it. |

## Consequences

- **Positive:** Lower operational cost for the first release — one
  application, one database, one thing that can be "down." Faster to
  change, since the booking rule and confirmation behavior live in the same
  place. No risk of the specific failure mode observed in testing (booking
  succeeds, confirmation silently lost).
- **Negative:** If notification requirements grow (external delivery
  channels, retry/delivery guarantees, a team that owns notifications
  separately), the monolith will need to be split later, which is
  re-architecture work the multi-service prototype already did once as a
  spike.
- **Risks:** None specific to choosing the monolith today, beyond the
  general SQLite/single-process limits already noted in both prototypes'
  plans (see [room-booking-prototype-plan.md](room-booking-prototype-plan.md)
  section 11).
- **Follow-up work:** Keep the multi-service prototype (`room-booking-multiservice/`)
  as a working reference. Revisit this decision if any of the trigger
  conditions below occur.

## PM Notes

- **User or business impact:** None visible to the end user today — both
  variants pass identical acceptance criteria and show the same
  confirmation message on success. The difference is entirely operational
  and only surfaces during a notification-service outage, which does not
  yet exist as a real dependency.
- **Metrics to monitor:** If/when this product goes beyond a prototype,
  track booking success rate and (once a real notification channel exists)
  notification delivery rate separately, so a future silent-drop failure
  is visible rather than discovered by a user complaint.
- **Stakeholders to inform:** Whoever owns the eventual choice to add real
  notification delivery (email/Slack/push) should know this decision and
  its trigger conditions before scoping that work.
- **Open questions:**
  1. Is there a concrete near-term requirement for external notification
     delivery (not just an internal confirmation feed)?
  2. Would a different team end up owning notification logic, justifying a
     separate deployable now rather than later?
  3. What would an acceptable data-loss rate be for confirmations before
     extraction becomes mandatory rather than optional?

**Reconsider this decision when:** notification volume or reliability
requirements become measurable, a real external delivery channel is added,
or a separate team needs to own and deploy notification logic
independently of booking.
