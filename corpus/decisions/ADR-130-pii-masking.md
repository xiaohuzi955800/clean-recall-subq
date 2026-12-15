# ADR-130: PII Masking in Logs

## Context

Follow-up on the dock door congestion: root cause was a scanning error at intake. Added a
checklist item so it does not recur next cycle. Routine check of open tickets older than 5
days: 14 found, all assigned and progressing.

Processed 873 tracking events, 7 exceptions, and 8 address corrections during the shift. The
Turku warehouse reported 93% pick accuracy this week, within the normal band. No action
needed. Veloz reported a 7 hour delay on the Porto lane. Customers on 36 orders were notified
through the standard template. Follow-up on the route replanning: root cause was a scanning
error at intake. Added a checklist item so it does not recur next cycle.

BlueRail Freight reported a 10 hour delay on the Gdansk lane. Customers on 17 orders were
notified through the standard template. IronBridge Logistics reported a 15 hour delay on the
Bergen lane. Customers on 9 orders were notified through the standard template.

## Decision

The Porto warehouse reported 87% pick accuracy this week, within the normal band. No action
needed. Routine check of open tickets older than 6 days: 3 found, all assigned and
progressing. Follow-up on the warehouse inventory drift: root cause was a scanning error at
intake. Added a checklist item so it does not recur next cycle.

BlueRail Freight reported a 5 hour delay on the Bergen lane. Customers on 40 orders were
notified through the standard template. IronBridge Logistics reported a 12 hour delay on the
Brno lane. Customers on 32 orders were notified through the standard template. The Valencia
warehouse reported 89% pick accuracy this week, within the normal band. No action needed.
Routine check of open tickets older than 5 days: 12 found, all assigned and progressing.
Decision (2026-04-15): mask all PII in logs. This overrides the earlier practice of logging full payloads for debugging.

Ruth asked about the dock door congestion near Valencia; I checked the temperature log and
noted the outcome for the weekly review. Follow-up on the customs paperwork: root cause was a
scanning error at intake. Added a checklist item so it does not recur next cycle. TransAlp
reported a 10 hour delay on the Turku lane. Customers on 34 orders were notified through the
standard template. Routine check of open tickets older than 3 days: 2 found, all assigned and
progressing.

## Rollout

PalmRoute reported a 8 hour delay on the Valencia lane. Customers on 37 orders were notified
through the standard template. NordCarrier reported a 14 hour delay on the Turku lane.
Customers on 19 orders were notified through the standard template.

Routine check of open tickets older than 8 days: 7 found, all assigned and progressing. Caleb
asked about the dock door congestion near Porto; I merged duplicate tickets and noted the
outcome for the weekly review.

Routine check of open tickets older than 9 days: 14 found, all assigned and progressing.
Processed 718 tracking events, 25 exceptions, and 5 address corrections during the shift.

