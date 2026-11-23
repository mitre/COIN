---
title: Assurance and Referees
weight: 72
category: Specification
---

# Assurance and Referees

Participants may appoint an optional person or service to observe an exchange,
check specified protocol duties, and report what the available evidence shows.
A _referee_ is an intermediary explicitly authorized to assess or enforce those
duties. Its appointment defines the work, evidence access, and powers it has.

For example, a referee could check whether an accepted request received a
supported answer or whether a correction was communicated to affected
recipients. Those checks help participants account for their exchange. A finding
about protocol behavior does not itself establish clinical correctness or
authorize a coverage decision.

## What a referee can check

The useful starting point is a specific question and the evidence needed to
answer it. In the examplitis example, checking delivery of the supporting note
needs the request, answer, and delivery evidence. Assessing what the note supports
also needs authorized access to its content and the applicable criterion.

An observation appointment can permit reporting without allowing the referee
to block messages, accept work for an endpoint, or change conversation state.
Each additional power requires its own explicit authority. Network placement
alone grants none of those powers.

The referee uses the existing [message item types](../exchange-protocol/index.md#messages-and-item-types)
for its own work. It supplies findings in [SUPPLY] items, asks questions in [REQUEST]
items, reports progress in [STATUS] items, and corrects its reports through [AMEND]
items. Copies of other participants' requests are evidence for observation; they
do not make the referee their Supplier.

## Follow a limited observation

The [complete observation example](../examples/assurance-exchange.json) uses a
request for a warehouse maintenance record to demonstrate a narrow protocol
check. The observer receives only the request and its accepted receipt. The
example makes its limited conclusion explicit without needing clinical policy
or patient information.

### Agree to the observation

The participants and observer identify an immutable assurance agreement. It
permits observation and reporting for `coin-answers`, names the authorized
content classes, limits the appointment's validity and retention, and identifies
fallback and challenge routes. It grants no blocking or business-decision power.

Each affected participant and the observer supplies authenticated consent to
that exact artifact revision. The enclosing messages identify who supplies the
consent. Their receipts confirm delivery; the consent artifacts express
agreement to the appointment.

The observed conversation's confirmed context identifies the observer and its
authority. A separate confirmed reporting conversation covers the observer's
own consent and report messages. Appointment to observe does not by itself make
the observer a participant in the conversation it watches.

### Inspect the available evidence

The observer has copies of an accepted request and its receipt. Those records
establish that the supplier took responsibility for the request under the
example's authenticated-delivery assumptions. They do not establish whether an
answer was later sent or delivered.

The observer records the checkpoint bounding its evidence and the fact that
later deliveries and private records were unavailable. Sender timestamps alone
could not establish delivery or lateness. A timing check would also need the
applicable policy, clock basis, and observed events.

### Report the limited conclusion

The report identifies `coin-answers` and returns `indeterminate` for whether the
supplier discharged its answer duty. It gives exact evidence references and
explains the missing observation scope. Treating the unseen answer as either
successful delivery or proven nonresponse would exceed the available evidence.

The observer sends the same report to both participants, each of whom acknowledges
delivery. The report leaves the participants' underlying duties intact. A
recipient can inspect or challenge the finding through the agreed route.

The [report representation](#report-representation) below is the complete
artifact from this example. The downloadable bundle also contains its agreements,
contexts, setup evidence, consent messages, and receipts. These are illustrative
records; an operational assessment needs evidence from the running services.

## When evidence or authority changes

A referee accounts for its own limitations and failures as well as the behavior
it observes. An unavailable observation is reported as a gap. A challenge to an
exact finding is answered and, where the referee's report was erroneous,
corrected with an [AMEND] item.

An enforcement appointment needs further arrangements. A gate checks a message
before endpoint acceptance and records an authenticated allow or block action
for the exact attempted message. The recipient verifies that action under the
agreed mechanism. A previously consented outage fallback can permit acceptance
without that action under the [bypass conditions](#failure-challenge-and-replacement)
below. A protocol finding alone cannot revoke a message already accepted or
change a business outcome.

| Change | What the appointment must account for |
| --- | --- |
| Relevant observation is missing. | Limit the finding to what can be established and identify the missing scope. |
| A participant supplies counterevidence. | Answer the challenge, reconsider the exact finding, and correct errors while preserving history. |
| The referee is unavailable. | Apply the agreed stop-with-escalation or explicitly authorized bypass-with-notice procedure, retaining the outage and preserving clocks and urgent fallback. |
| Access or consent changes. | Respect the effective boundary and obtain new consent for a changed agreement. |
| A referee that accepted delegated work is replaced. | Transfer that work explicitly and preserve responsibility for what remains unfinished. |

Observation, relay, gating, and delegated acceptance have different effects on
responsibility. The [mode definitions](#modes-and-authority) and
[enforcement rules](#coin-referee-enforcement) specify those differences.

## Technical reference

The following requirements define appointment, consent, findings, powers, and
failure handling. The Exchange Protocol's
[#coin-assurance](../exchange-protocol/index.md#coin-assurance) and
[#coin-observation](../exchange-protocol/index.md#coin-observation) rules also
apply. A referee uses the existing item types to participate in the protocol.

### Modes and authority

| Mode | Permitted behavior | Acceptance meaning |
| --- | --- | --- |
| `observe` | Receive authorized evidence copies and report findings. | Observation creates no supplier duty for embedded requests. |
| `relay` | Forward unchanged original messages and retain custody evidence. | Relay custody is not endpoint acceptance. |
| `gate` | Allow or block specified deliveries before endpoint acceptance. | A block creates no recipient acceptance or alleged substantive nonresponse. |
| `delegated-receiver` | Accept for a named endpoint under explicit delegation. | The referee assumes that endpoint's durable acceptance and recovery duties. |

{{< requirement "coin-referee-agreement" >}} An immutable `assurance-agreement` artifact SHALL identify the
referee, participants/conversations, the selected `exchange-protocol-version`,
binding and Profile versions, requirement IDs checked, modes,
explicit powers, authorized content classes, validity, retention, interests or
conflicts, fallback, and challenge route. Each affected participant and the referee
SHALL supply authenticated `assurance-consent` to that exact artifact revision
before its powers take effect. A transport receipt does not consent. A changed
agreement requires new consent. Stored metadata alone does not prove consent.

Both parties can require a referee through their conversation agreement. Refusing
that prerequisite prevents a negotiated exchange; it is not proof of clinical
noncompliance. An observer can be chosen by an authorized party for its own local
records without thereby gaining the other party's data or enforcement authority.

### Findings and actions

{{< requirement "coin-referee-verdicts" >}} The referee SHALL identify the exact requirement/version, message
or event, evidence, checkpoint, and scope for each finding. `pass` means observed
evidence supports that narrow check; `fail` identifies a contradiction; `pending`
means an allowed observation period is still running; `indeterminate` means
evidence or meaning is insufficient. Missing observations SHALL NOT be called a
pass or a party's failure. Sender-supplied timestamps are not proof of delivery.

Timing findings identify the domain priority vocabulary/revision, selected timing
policy and clock basis, and any established deadline. The referee derives the
effective obligation from those records rather than inventing meanings for codes
or requiring every [STATUS] item to repeat a date/time. An unavailable policy makes the
timing finding indeterminate; it is not evidence of lateness.

#### Reports and action records

Findings use `assurance-report` in [SUPPLY] items. A gate's `assurance-action` additionally
identifies the agreement, attempted message ID and digest, allow/block decision,
requirement IDs, evidence, explanation, and decision time. This records an actual
action, not a clinical decision. A block notice goes to authorized affected parties
with recovery/escalation instructions.

A referee SHALL NOT rewrite an original,
invent a receipt, supply an agent's substantive answer, or declare success by
silently repairing the experiment it is measuring.

#### Report representation

The [shared artifact schema](../schemas/artifact.schema.json) defines
`assurance-report`, `assurance-agreement`, `assurance-consent`, and
`assurance-action`. Their artifact revisions use `version`. Checked protocol,
binding, and Profile revisions retain their separate version fields.

This is the complete report artifact from the observation example. A [SUPPLY] item
carries it in `data`; the enclosing message and its receipt establish reporting
and delivery. The checkpoint bounds the observed evidence, and `scope` and
`limitations` qualify the finding.

```json
{
  "kind": "assurance-report",
  "id": "urn:coin:example:assurance-report:1",
  "version": "1",
  "agreement": {
    "id": "urn:coin:example:assurance-agreement:1",
    "version": "1"
  },
  "checkpoint": {
    "id": "urn:coin:example:checkpoint:observer:1",
    "captured_at": "2026-11-18T14:05:00Z",
    "positions": {
      "urn:coin:example:observer": "observation-log:2"
    }
  },
  "versions": {
    "exchange-protocol-version": "{{% param "specVersion" %}}",
    "binding": {
      "id": "urn:coin:binding:http-json",
      "protocol-binding-version": "{{% param "specVersion" %}}"
    },
    "profiles": []
  },
  "scope": "Only the request and its accepted receipt were available to this observer. Later deliveries and private records were not available.",
  "findings": [
    {
      "requirement": "coin-answers",
      "subjects": [
        "urn:coin:example:observed:request#record"
      ],
      "result": "indeterminate",
      "evidence": [
        "urn:coin:example:observed:request#record",
        "urn:coin:example:observed:request:receipt#receipt"
      ],
      "limitations": [
        "The request was accepted, but the observer cannot establish whether a later answer was delivered. Missing observation is not a demonstrated supplier failure. No finding about record contents or business outcomes is made."
      ]
    }
  ]
}
```

The assurance result codes above are defined for these reports. The
[Conformance](../conformance/index.md#requirement-identifiers-and-evidence)
page defines the labels used for test results.

#### Enforcement

{{< requirement "coin-referee-enforcement" >}} A referee SHALL enforce only consented powers and scope. It
SHALL NOT revoke an endpoint's prior acceptance, extend another party's clock,
close work, or grant/deny a business outcome by reporting a protocol finding.
Once accepted, interrupted processing follows recovery rather than retroactive
rejection. Its own orders, receipt/delivery attempts, access, corrections, and
failures are auditable under the same access rules.

When the agreement requires gating, each recipient SHALL enforce that requirement
on every permitted delivery path. It SHALL verify an authenticated `allow` action
for the exact agreement revision, message digest, audience, and validity before
acceptance, except for a delivery covered by a verified `bypass-with-notice`
fallback under [Failure, challenge, and replacement](#failure-challenge-and-replacement).
A sender-supplied action ID is not proof. Direct delivery, alternate routes,
stale grants, or a different body SHALL NOT create a bypass exception. The
deployment selects an authenticated action lookup or signed proof mechanism and
publishes it with the binding configuration. Absence of that mechanism prevents
an enforcement-conformance claim. Referee availability and clinical urgency need
the agreed fallback; a missing clearance does not prove substantive nonresponse.

### Failure, challenge, and replacement

The agreement's `failure_policy` selects `stop-with-escalation` or an explicitly
authorized `bypass-with-notice` for referee unavailability. There is no silent
fail-open or fail-closed default. Either path records the outage and preserves
clocks and urgent fallback. For gating, `stop-with-escalation` retains the
requirement for a verified `allow` action before acceptance and follows the
agreed escalation route.

A gating agreement selecting `bypass-with-notice` SHALL define in `fallback`
how referee unavailability is established, who may activate and end bypass,
the covered conversations, recipients, and delivery scope, its validity bounds,
notice responsibilities, recipients, routes, and timing, and the conditions for
returning to gating.
These terms SHALL be covered by the agreement's authenticated consent. Activation
within those terms uses that existing consent; changing the terms requires new
consent under [#coin-referee-agreement](#coin-referee-agreement).

Before accepting a delivery without referee clearance, the recipient SHALL
verify that the authorized activation covers the exact agreement revision,
conversation, recipient, delivery scope, and acceptance time. It SHALL retain
authenticated activation evidence and a record linking each bypassed attempt's
message identifier and digest to that evidence. A sender's assertion or a missing
action is insufficient.
This fallback SHALL NOT override an applicable `block` action.

The participant responsible for notices under the fallback SHALL notify the
designated authorized recipients through the agreed routes, retain delivery
evidence, and account for failed notice delivery through retry and escalation.
Recipients SHALL resume requiring referee clearance for subsequent deliveries
when bypass expires or its agreed ending condition occurs. Normal authentication,
authorization, validation, durable acceptance, receipts, and deadlines remain in
force. Records SHALL distinguish acceptance under the fallback from referee
clearance. Gate operation without a usable agreed failure route is not ready.

A party challenges an exact finding/action with a linked [REQUEST] item, optionally
supplying counterevidence. The referee owes an answer and corrects errors with
[AMEND] items. The challenge route identifies an authority outside the disputed automated
check when further review is needed. A challenge alone does not suspend a business
deadline or an existing authoritative decision.

Revocation or replacement specifies
the effective boundary and transfers accepted work explicitly; it cannot erase
prior observations or silently abandon delegated recipient duties.

### Assurance limits

A referee can detect observed format violations, missing responses, contradictory
reports, repeated unsupported demands, and false claims about an observed event.
It cannot guarantee completeness of hidden records, clinical truth, fairness of
undisclosed policy, independence merely by calling itself neutral, or future good
behavior. Content-blind observation can check delivery and timing but cannot
adjudicate substantive evidence. Substantive review requires authorized source
access, qualified review where appropriate, disclosed conflicts, and a challenge
process. Confidentiality and data minimization apply to the referee itself.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[AMEND]: ../exchange-protocol/index.md#item-type-amend
[STATUS]: ../exchange-protocol/index.md#item-type-status
