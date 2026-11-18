---
title: Assurance and Referees
weight: 75
category: Shared Components
---

# Assurance and Referees

An assurance intermediary is optional. A **referee** is an intermediary explicitly
authorized to assess or enforce specified protocol duties. It participates under
the Base; it is not a sixth message type. Its authority comes from an agreement,
not its position on a network path or a participant's unilateral assertion.

## Modes and authority

| Mode | Permitted behavior | Acceptance meaning |
| --- | --- | --- |
| `observe` | Receive authorized evidence copies and report findings. | Observation creates no supplier duty for embedded requests. |
| `relay` | Forward unchanged original messages and retain custody evidence. | Relay custody is not endpoint acceptance. |
| `gate` | Allow or block specified deliveries before endpoint acceptance. | A block creates no recipient acceptance or alleged substantive nonresponse. |
| `delegated-receiver` | Accept for a named endpoint under explicit delegation. | The referee assumes that endpoint's durable acceptance and recovery duties. |

{{< requirement "coin-referee-agreement" >}} An immutable `assurance-agreement` artifact SHALL identify the
referee, participants/conversations, versions and requirement IDs checked, modes,
explicit powers, authorized content classes, validity, retention, interests or
conflicts, fallback, and challenge route. Each affected participant and the referee
SHALL supply authenticated `assurance-consent` to that exact artifact revision
before its powers take effect. A transport receipt does not consent. A changed
agreement requires new consent. Stored metadata alone does not prove consent.

Both parties can require a referee through their conversation agreement. Refusing
that prerequisite prevents a negotiated exchange; it is not proof of clinical
noncompliance. An observer can be chosen by an authorized party for its own local
records without thereby gaining the other party's data or enforcement authority.

## Findings and actions

{{< requirement "coin-referee-verdicts" >}} The referee SHALL identify the exact requirement/version, message
or event, evidence, checkpoint, and scope for each finding. `pass` means observed
evidence supports that narrow check; `fail` identifies a contradiction; `pending`
means an allowed observation period is still running; `indeterminate` means
evidence or meaning is insufficient. Missing observations SHALL NOT be called a
pass or a party's failure. Sender-supplied timestamps are not proof of delivery.
Timing findings identify the domain priority vocabulary/revision, selected timing
policy and clock basis, and any established deadline. The referee derives the
effective obligation from those records rather than inventing meanings for codes
or requiring every STATUS to repeat a date/time. An unavailable policy makes the
timing finding indeterminate; it is not evidence of lateness.

Findings use `assurance-report` in SUPPLY. A gate's `assurance-action` additionally
identifies the agreement, attempted message ID and digest, allow/block decision,
requirement IDs, evidence, explanation, and decision time. This records an actual
action, not a clinical decision. A block notice goes to authorized affected parties
with recovery/escalation instructions. A referee SHALL NOT rewrite an original,
invent a receipt, supply an agent's substantive answer, or declare success by
silently repairing the experiment it is measuring.

{{< requirement "coin-referee-enforcement" >}} A referee SHALL enforce only consented powers and scope. It
SHALL NOT revoke an endpoint's prior acceptance, extend another party's clock,
close work, or grant/deny a business outcome by reporting a protocol finding.
Once accepted, interrupted processing follows recovery rather than retroactive
rejection. Its own orders, receipt/delivery attempts, access, corrections, and
failures are auditable under the same access rules.

When the agreement requires gating, each recipient SHALL enforce that requirement
on every permitted delivery path. It SHALL verify an authenticated `allow` action
for the exact agreement revision, message digest, audience, and validity before
acceptance. A sender-supplied action ID is not proof. Direct delivery, alternate
routes, stale grants, or a different body cannot bypass a required referee. The
deployment selects an authenticated action lookup or signed proof mechanism and
publishes it with the binding configuration. Absence of that mechanism prevents
an enforcement-conformance claim. Referee availability and clinical urgency need
the agreed fallback; a missing clearance does not prove substantive nonresponse.

## Failure, challenge, and replacement

The agreement chooses `stop-with-escalation` or an explicitly authorized
`bypass-with-notice` for referee unavailability. There is no silent fail-open or
fail-closed default. Either path records the outage and preserves clocks and
urgent fallback. Gate operation without a usable agreed failure route is not ready.

A party challenges an exact finding/action with a linked REQUEST, optionally
supplying counterevidence. The referee owes an answer and corrects errors with
AMEND. The challenge route identifies an authority outside the disputed automated
check when further review is needed. A challenge alone does not suspend a business
deadline or an existing authoritative decision. Revocation or replacement specifies
the effective boundary and transfers accepted work explicitly; it cannot erase
prior observations or silently abandon delegated recipient duties.

## Assurance limits

A referee can detect observed format violations, missing responses, contradictory
reports, repeated unsupported demands, and false claims about an observed event.
It cannot guarantee completeness of hidden records, clinical truth, fairness of
undisclosed policy, independence merely by calling itself neutral, or future good
behavior. Content-blind observation can check delivery and timing but cannot
adjudicate substantive evidence. Substantive review requires authorized source
access, qualified review where appropriate, disclosed conflicts, and a challenge
process. Confidentiality and data minimization apply to the referee itself.
