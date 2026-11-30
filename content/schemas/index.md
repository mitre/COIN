---
title: Schemas and Examples
weight: 110
category: Implementation
---

# Schemas and Examples

JSON schemas describe field names, types, required values, and object structures.
Examples illustrate how those structures can represent exchanges and their
supporting information.

The schemas define the structural constraints for the `{{% param "specVersion" %}}` HTTP/JSON
binding and shared artifacts. Implementations also apply the behavioral and
semantic requirements described in the [binding](../http-binding/index.md#representation-and-validation).
The examples use synthetic information and illustrate those representations.

## Schemas

The schemas use JSON Schema Draft 2020-12. Structural validation does not
establish evidence accuracy, authorization, or fulfillment of protocol duties.

| Schema | Contents |
| --- | --- |
| [Messages](../schemas/message.schema.json) | Message envelopes and the five message item types. |
| [Conversation setup](../schemas/conversation.schema.json) | Agreements, proposed and confirmed contexts, confirmations, and retained setup records. |
| [Common structures](../schemas/common.schema.json) | References, sources, content, attachments, and queries. |
| [Criteria](../schemas/criteria.schema.json) | Individual requirements and their logical relationships. |
| [Artifacts](../schemas/artifact.schema.json) | Requirements, evidence, assessments, records, and workflow reports. |
| [Profiles](../schemas/profile.schema.json) | Workflow metadata, roles, and required capabilities. |
| [HTTP](../schemas/http.schema.json) | Discovery and message-delivery responses. |

## Exchange and artifact examples

- [Conversation setup](../examples/conversation-setup.json) supplies the agreement,
  confirmed context, and illustrative setup evidence used by the mixed exchange,
  attachment, and formal-query examples.
- [Mixed exchange](../examples/mixed-exchange.json) shows a request, partial answer,
  clarification question, receipts, and waiting status.
- [Requirements, evidence, and assessments](../examples/artifacts.json) illustrates
  related artifacts and incomplete requirements discovery.
- [Provider Activity Record](../examples/activity-record-provider.json) and
  [payer Activity Record](../examples/activity-record-payer.json) each contain
  eight activities covering the complete evidence exchange. Both embed the
  original messages, with local directions, justifications, and delivery evidence.
  The [walkthrough](../activity-record/index.md#representing-the-example) follows
  the messages and receipts from both participants' perspectives.
- [Criteria, evidence, assessment, and activity](../examples/evidence-and-activity.json)
  connects the examplitis tutorial's note and five findings to one sent-message
  activity. The original message and its receipt are in the full evidence exchange.
  The containing object is a teaching bundle, not a protocol message.
- [Attachment](../examples/attachment.json) supplies file content with metadata
  and a digest.
- [Formal query](../examples/formal-query.json) combines a readable question with
  a query and typed parameters.
- [Discovery manifest](../examples/manifest.json) describes supported versions,
  capabilities, formats, and operational limits.
- [PA Profile metadata](../examples/pa-profile.json) identifies participant roles
  and capabilities for prior authorization.

The attachment and formal-query files each show one complete outbound message;
subsequent receipts and processing are outside those individual illustrations.
The mixed exchange ends with outstanding clarification and retrieval work.

## Worked exchanges

The following files collect agreements, contexts, setup records, and messages for
each example. The containing JSON object is an explanatory bundle. Its `messages`
entries are the objects sent through the message endpoint; the bundle itself is
not a message. Setup objects follow the binding's authenticated provisioning
process. These fixtures illustrate acceptance and delivery under stated
assumptions; they are not observations from running endpoints. Setup-record URLs
and authenticated identities are fictional.

### Evidence behind a finding

The [evidence exchange](../examples/evidence-exchange.json) continues the
[examplitis preparation example](../examples/evidence-and-activity.json). The
provider shares its assessment, the payer requests the supporting note, and the
provider supplies that evidence. After inspecting the note, the payer sends its
own preliminary assessment of the unsuitable-treatment criterion. The
[walkthrough](../evidence/index.md#exchanging-evidence-and-findings) explains what
each participant does with the received information.

The preparation artifacts appear in a [SUPPLY] item's `data` without changing their
identity or revision. The payer's assessment has a separate identity and narrower scope.
The bundle's `retained_artifacts` supplies the Criteria set already held by both
participants; `content_references` maps illustrative content URIs to their exact
locations in the bundle. Neither container is a message field.

Every non-receipt message has an accepted receipt. The supporting-evidence request
is answered completely, while the provider's unresolved treatment-outcome finding
remains unchanged. The exchange records no formal submission, transfer of workflow
responsibility, coverage decision, or conversation-stop declaration. Its teaching
agreement covers this limited exchange without selecting the complete Prior
Authorization Profile.

The [HTTP delivery example](../examples/http-evidence-exchange.json) shows the
same four substantive messages as complete POST bodies, each paired with its
HTTP response and receipt. It uses the original bundle's setup and authority
assumptions. The [binding walkthrough](../http-binding/index.md#deliver-the-example-over-http)
explains how to process those responses.

The [follow-up examples](../examples/evidence-exchange-variations.json) contain
two independent variations. Each scenario lists the exact `base_messages` to
take from the original bundle, followed by its new `messages`. The unavailable
variation replaces the successful answer and payer finding with final inability
to supply the supporting note. The correction variation continues the complete
exchange with amendments to an incorrect source date, receipt confirmation, and
explicit reconsideration of the affected reports. Its `content_references` map
the corrected artifact revisions within the variations file. The
[Implementer Guide](../implementer-guide/index.md#when-information-is-unavailable-or-corrected)
explains the resulting work state. These containers organize teaching examples;
only their message objects are delivered as COIN messages.

### Priority and timing

The [priority exchange](../examples/domain-priority.json) retrieves a maintenance
record. Its agreement selects a fictional priority vocabulary and a timing policy.
The `expedite` code allows 90 elapsed seconds from durable acceptance of a [REQUEST]
item to delivery of an answer or final inability. Unprioritized work has a separate
120-second interval. COIN defines neither interval nor code.

The example assumes durable acceptance at 14:00:01Z, establishing an answer
deadline of 14:01:31Z. Receipt timestamps are part of the illustrative sequence;
a real timing assessment needs evidence of the actual acceptance event.

| Time on 18 November 2026, UTC | Exchange | Effect on outstanding work |
| --- | --- | --- |
| 14:00:00–14:00:01 | The requester asks for the record; the supplier accepts. | The original answer duty and its 90-second clock begin on acceptance. |
| 14:00:10–14:00:11 | The supplier asks which inspection date is intended and reports waiting work. | The clarification creates a separate answer duty. The original deadline remains 14:01:31. |
| 14:00:25–14:00:26 | The requester supplies the inspection date; the supplier accepts it. | The clarification is answered. The original request remains open. |
| 14:00:40–14:00:41 | The supplier reports an archive problem and a retrieval retry. | Progress is reported at the promised checkpoint. The answer deadline remains unchanged. |
| 14:01:10–14:01:11 | The supplier delivers final inability after the failed retry. | The original answer duty is discharged before its deadline, with the information need still unmet. |

Every non-receipt message has an accepted receipt. The final answer reports the
retrieval failure and checked scope without claiming that the record does not
exist. It promises no further collection. This sequence makes no conversation
lifecycle declaration or claim of a business outcome.

### Audit with incomplete history

The [audit exchange](../examples/audit-exchange.json) uses a separate confirmed
conversation to request history through a fixed checkpoint. The response supplies
a retained attachment message, its original receipt, the governing agreement and
confirmed context, and the exact included file bytes. A current attachment record
describes their continued availability without changing the original descriptor.

The custodian has only its authorized local view. Other participant custody is
outside the audit grant, so completeness of the requested shared history cannot
be established. The response identifies this gap without exposing restricted
record identifiers.

The linked [SUPPLY] item uses `completeness: unavailable` and explains that no further
collection is promised. That final inability answers the request while leaving
the broader information need unmet. A `partial` answer would instead leave its
answer duty open. The final page identifies the page delivered; the subsequent
receipt establishes delivery of that response. Neither establishes complete
shared history.

Historical messages and setup objects remain evidence. Their inclusion does not
execute an embedded request, reconfirm a context, or reopen the audited
conversation. The exported receipt still refers to the exact original message
and digest. The outer audit answer receives its own receipt in the audit
conversation.

### Consented observation and a limited finding

The [assurance exchange](../examples/assurance-exchange.json) appoints an observer
for a record exchange. A separate confirmed reporting conversation includes both
participants and the observer. The assurance agreement permits observation and
reporting of the selected requirement, with a stated validity period, content
scope, retention, fallback, and challenge route.

Before observation begins, each participant sends an authenticated [SUPPLY] item
containing its `assurance-consent` to the observer. The observer supplies its own
consent to each participant. Every consent names the exact assurance agreement
revision. The enclosing messages establish who supplies the consent; their
receipts establish delivery. A receipt alone does not express consent.

The observer receives only copies of a request and its accepted receipt. Those
copies appear in `observed_messages` as evidence, without creating an answer duty
for the observer. Later deliveries are outside the available observations.

The observer reports `indeterminate` for whether the supplier discharged the
accepted request's answer duty. The report identifies `coin-answers`, the checked
protocol and binding versions, exact evidence, observation checkpoint, and missing
scope. The absence of an observed answer cannot establish that no answer was
delivered. The observer sends the report to both participants, each of whom
acknowledges its delivery.

This appointment grants observation and reporting powers. A gating example would
also need the separately consented enforcement authority and authenticated action
required by [Assurance and Referees](../assurance/index.md#coin-referee-enforcement).

## Criteria examples

These examples illustrate requirement statements, terminology bindings, and
logical relationships. Their clinical content is illustrative.

- [Bariatric surgery](../criteria/examples/bariatric-surgery.json)
- [Clinical trial matching](../criteria/examples/clinical-trial-matching.json)
- [Home monitor training](../criteria/examples/home-monitor-training.json)
- [Multiple myeloma](../criteria/examples/multiple-myeloma.json)
- [Specialist referral](../criteria/examples/specialist-referral.json)

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
