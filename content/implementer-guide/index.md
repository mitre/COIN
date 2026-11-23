---
title: Implementer Guide
weight: 80
category: Implementation
---

# Implementer Guide

A COIN implementation connects a participant's work to an accountable exchange.
It establishes who may act, sends and receives information, keeps track of what
is still owed, and retains enough evidence to explain what happened. Agents,
other software, and people can perform the work within those rules.

This guide follows a small healthcare exchange from setup through a supported
answer. The provider has prepared findings for a request for infusion therapy
to treat fictional examplitis. The payer asks for the note supporting one finding,
inspects it, and reports its own limited assessment. The example connects the
[Evidence and Findings](../evidence/index.md)
walkthrough to implementation steps and the [HTTP/JSON Binding](../http-binding/index.md).

The guide is informative. The [Exchange Protocol](../exchange-protocol/index.md),
selected binding and Profiles, and applicable shared requirements govern
conformance. This example's teaching agreement covers an evidence check. A full
[Prior Authorization](../prior-authorization/index.md) implementation also needs
the workflow rules and integrations for the Profile classes it supports.

## What an implementation provides

The participant needs both a way to perform the task and a way to account for
its exchanges. These responsibilities can be implemented in separate components
or combined within a service.

| Responsibility | In the examplitis example |
| --- | --- |
| Establish identity, authority, and scope | Verify the provider and payer actors, their agreed roles, and their access to the synthetic patient's information. |
| Perform the supported work | Retrieve the retained note and inspect what it supports against the identified Criteria revision. |
| Exchange messages | Validate, accept, deliver, acknowledge, and retry messages through the selected binding. |
| Track unfinished work | Record the accepted request, its answer obligation, applicable timing, and whether the answer was delivered. |
| Preserve the basis for review | Retain exact setup definitions, messages, evidence, findings, processing events, and corrections under the agreed access and retention rules. |

A declared [Capability](../capability/index.md) identifies supported functionality.
The deployment supplies its actual tools, source connections, addresses, and
credentials. A working connection still needs authorization for each task, and
a retrieval result still needs its source and limitations.

## Build the first exchange

The [complete evidence exchange](../examples/evidence-exchange.json) contains the
agreement, confirmed context, setup records, retained Criteria, and eight messages.
The [HTTP delivery example](../examples/http-evidence-exchange.json) carries those
same messages through four requests and responses. All identities, sources, and
service addresses are fictional; the files describe a teaching scenario rather
than a running service.

### Establish the governing rules and connections

Configure the two participants and their authorized actors, message namespaces,
peer addresses, source access, and supported representations. Retain compatible
protocol and binding versions. Use discovery to check advertised support, then
verify that the required connections and authority actually exist.

The example's agreement defines provider and payer responsibilities, access and
retention rules, timing, escalation, reconciliation, and authority to declare
conversation state. Its `profiles` list is empty because the task is limited to
this teaching exchange. In a Profile-based workflow, select its exact revision
and establish the required Capabilities before dependent work begins.

The example timing policy requires an acknowledgment within 60 seconds, an answer
or final inability within 10 minutes of request acceptance, and progress at least
every 2 minutes while work remains unfinished. These are fictional agreement
choices. COIN supplies no default intervals or priority codes.

### Confirm the conversation context

Use the deployment's authenticated setup service or configuration channel to
establish the context. It names the actual participants, role assignments,
patient, requested infusion therapy, purpose, and contacts. Each required
participant confirms the exact definition through an authorized actor.

Verify the confirming actors and trusted setup records, including their
definition digests. Retain the governing agreement and complete context before
ordinary messages use it. The example context URI is
`https://example.org/setup/contexts/examplitis-infusion-evidence/1`.

An empty confirmation list describes a proposal. A matching digest shows that
the recorded definition matches; authenticated custody and actor authority are
also required. The binding's [setup rules](../http-binding/index.md#conversation-setup)
describe those checks. Setup uses its configured channel, outside the five
message item types.

### Share the prepared assessment

The provider first sends its assessment as an unsolicited [SUPPLY] item. The assessment
identifies the Criteria revision, findings, source basis, and limits of the work.
The payer accepts the message and returns a receipt.

Acceptance requires durable storage of the message, included content, receipt,
and recoverable pending processing. It does not establish that the payer has
inspected the supporting note. In this message the assessment refers to that
evidence; the note itself arrives later.

### Request and supply the supporting note

The payer asks for the exact evidence artifact used for `treatment-unsuitable`.
Its [REQUEST] item names the original assessment in `about` and states that it needs
the existing note, with its source and checked scope. It asks for no new
treatment-history search.

When the provider accepts that request, it assumes the answer duty. It returns a
receipt, retrieves the retained evidence, and sends a [SUPPLY] item with an `answers`
reference to the exact request item and `completeness: complete`. The answer
includes the note, its source revision, and the scope actually reviewed. The
payer accepts the answer and returns its own receipt.

The two message directions and their receipts are separate delivery records:

| Message | Recipient's responsibility | Result after its receipt is received |
| --- | --- | --- |
| Provider's prepared assessment | Retain and process the supplied findings. | Provider has confirmation of assessment delivery. |
| Payer's supporting-note request | Supply the identified note or explain inability. | Payer has delivery confirmation; the provider still owes an answer. |
| Provider's evidence answer | Retain the note and process the answer against its request. | Provider has answer-delivery confirmation; the request has been answered. |
| Payer's preliminary finding | Retain and process the payer's scoped assessment. | Payer has confirmation of finding delivery. |

The [binding walkthrough](../http-binding/index.md#deliver-the-example-over-http)
shows the complete request and receipt response. A message returned in an HTTP
response goes through the same validation, acceptance, and processing path as
one delivered in a later HTTP request.

### Inspect the evidence and account for the result

The payer inspects the supplied note and reports its own assessment of
`treatment-unsuitable`. Its finding has a separate identity and scope. The
provider acknowledges delivery of that report.

At this point, the supporting-note request is answered, all four substantive
messages have receipts, and no further result is promised in this example.
The provider's unresolved previous-treatment finding remains unresolved because
that history was never reviewed. A complete answer to the note request does
not turn every clinical finding into a satisfied one.

The bundle contains no conversation completion declaration. If a deployment
declares completion, it also applies the [lifecycle rules](../exchange-protocol/index.md#conversation-lifecycle)
for authority, checkpoints, required receipts, and known history gaps. Preparing
and inspecting evidence also remains separate from filing a prior authorization
request or recording a coverage decision.

## When information is unavailable or corrected

The [follow-up examples](../examples/evidence-exchange-variations.json) give two
independent variations. Each identifies exactly which messages from the original
exchange precede its new messages. They use the original agreement, confirmed
context, and setup evidence. The variations are not combined into one history.

### The supporting evidence cannot be retrieved

The first variation changes the outcome after the provider accepts the
supporting-note request. The evidence store holding the retained note is
unavailable, and the provider cannot supply an authorized alternative copy.
The successful evidence answer and payer finding from the ordinary flow do not
occur in this variation.

The provider sends a linked [SUPPLY] item with `completeness: unavailable` and
`gap_reasons: ["unavailable"]`. It identifies the attempted read, missing scope,
and final inability to provide the note. It promises no further result. The payer
accepts and receipts that answer, which discharges the answer duty while leaving
the information need unmet.

The payer can still retain the earlier assessment as a historical report, but
cannot claim to have inspected its unavailable support. The failed read says
nothing about whether the patient meets the clinical criterion. If the provider
instead promises another retrieval attempt, that work remains outstanding and
needs progress reporting, an owner, and a checkpoint under the applicable rules.

### A source date was reported incorrectly

The second variation continues after the entire ordinary exchange. The provider
discovers that the note was dated November 18, but the exchanged metadata and
coverage descriptions said November 19. The source note's text and revision are
unchanged.

The provider sends one message containing two [AMEND] items. One replaces its
evidence answer; the other replaces its preparation report. Each names the
original item in `target`, gives the reason, and includes the full replacement
without an `item_id`. The corrected artifacts use revision `2`; the originals
remain in history. Because the participants, purpose, and context definition
have not changed, this correction uses the same confirmed context.

The payer acknowledges that message and checks the effect on its own report.
It then amends its preliminary assessment, which had copied the incorrect date,
and obtains a receipt. Each participant amends only its own content.

Both participants explicitly report that the finding states remain unchanged
after reconsideration. The fictional criteria impose no note-date interval, and
the clinical text is unchanged. Retaining that explanation shows what was
checked. Publishing a corrected artifact revision alone would not notify the
recipient or account for the earlier reliance.

## Implementation reference

The walkthrough demonstrates a small part of the required behavior. The following
reference connects that path to storage, transitions, recovery, and verification.

### Terms that must stay separate

The normative definitions are in the Exchange Protocol's [Terms](../exchange-protocol/index.md#terms).

| Term | Meaning |
| --- | --- |
| Participant / actor | Accountable party / person or service acting under its authority. |
| Message / item | Immutable addressed envelope / individually identified content with one of the five message item types. |
| Acceptance / answer | Durable recipient custody and responsibility / substantive [SUPPLY] item responding to a [REQUEST] item. |
| Partial / unavailable | Answer duty remains open / explicit final inability can discharge that duty while promised follow-up remains outstanding. |
| Finding / decision | Evidence-based assessment / authorized business outcome. |
| Priority / timing policy | Domain-defined scheduling signal / applicable acknowledgment, progress, answer, and escalation rules. |
| Checkpoint / deadline | A retained history boundary or work-report point / an effective time obligation, derived or explicitly agreed. |
| Referee finding / power | Evidence-based protocol report / separately consented authority to act. |

### Receive, retain, and process

The minimum receive path separates validation from durable acceptance and later
work. The binding's [delivery](../http-binding/index.md#message-delivery) and
[recovery](../http-binding/index.md#processing-recovery-and-references) rules
define the required behavior.

Check JSON and JCS input constraints without lossy conversion before computing
message identity or accepting the attempt. Malformed JSON, duplicate keys, and
JCS-incompatible values in a POST use the binding's
[input representation error](../http-binding/index.md#an-input-representation-error),
with HTTP `400`, `invalid-message-representation`, and no COIN receipt or item
effects. The same representation failures in returned content are rejected
locally and any unconfirmed delivery follows recovery. An identifiable sender
or message ID does not remove this exception.

1. Authenticate the current attempt and check the actor, participant, recipient,
   context, selected versions, required meaning, and access. Validate structure,
   included file identity, and references without executing item effects. Resolve
   references within the same message together.
2. Distinguish a new message, an exact retry, and changed content under an existing
   identifier. Recheck current authority before returning retained information.
3. Atomically retain the original message and included bytes, acceptance decision,
   receipt, and recoverable pending-processing marker. A rejected attempt produces
   no item effects. A later failure does not undo durable acceptance.
4. Process accepted work idempotently. Retain answers, corrections, outstanding
   commitments, and timing derived from the governing rules and actual events.
5. Track outbound delivery until a matching receipt or accountable recovery
   establishes the result. An HTTP success code alone does not replace receipt
   identity and digest checks.

These records describe different facts. An implementation can derive its current
view from retained events without using one storage design mandated by the guide.

| Retained information | Purpose |
| --- | --- |
| Agreement, context, confirmations, selected versions, and permissions | Establish the rules and authority governing each message. |
| Original message, canonical digest, included bytes, and receipt | Identify accepted messages and receipted rejections and support safe retries. |
| Pending processing and completed local effects | Recover interrupted work without executing it twice. |
| Delivery attempts, binding errors, and matching receipts | Distinguish an attempted delivery, a binding-level failure, and confirmed delivery. |
| Requests, answers, remaining work, owners, and clocks | Determine what is still owed and which event requires follow-up. |
| Sources, artifacts, activity references, and amendments | Explain findings and reconsider uses affected by corrections. |

### Delivery and work transitions

| Event | Delivery state | Answer/work state |
| --- | --- | --- |
| Preacceptance rejection | Rejected attempt; no item effects. | No newly accepted supplier duty. |
| Accepted [REQUEST] item | Durable acceptance; sender awaits confirmation. | Open duty with applicable timing and established deadlines. |
| Accepted receipt arrives | Sender has delivery confirmation. | Request remains open. |
| Partial [SUPPLY] item reaches requester | Its delivery is independently receipted. | Referenced duty remains open; account for the remaining work. |
| Complete or final unavailable [SUPPLY] item reaches requester | Answer delivery needs confirmation. | Answer duty discharged; other commitments remain. |
| Supplier accepts the requester's [AMEND] retraction of a [REQUEST] item | Retraction delivery needs confirmation. | Answer duty ends through withdrawal; no answer is implied and other commitments remain. |
| Retry or crash/restart | Recover the original decision. | No duplicate effects or reset clocks. |
| Another conversation changes | Its own state changes. | No implicit change here; explicit dependencies still need attention. |
| Corrected evidence arrives | Retain amendment and delivery evidence. | Reconsider affected findings, duties, and outcomes explicitly. |

### Recovery, audits, and workflow integrations

Exercise restart after acceptance and lost-response recovery before relying on a
successful message trace. Exact retries of accepted messages return any required
retained receipt without new effects. Missing references, competing amendments,
or unrecoverable history leave explicit gaps and follow the agreed reconciliation
and escalation rules.

Retain amendments and assess affected uses, including information already
forwarded. Corrections preserve deadlines and do not themselves erase or replace
an authorized external decision. Context and agreement changes follow their own
confirmation and versioning procedures.

Implement authorized [audit export](../exchange-protocol/index.md#audit-interaction)
with a fixed checkpoint, original representations, pagination, attachment
availability, and explicit gaps. Historical messages remain evidence; exported
requests are never executed as new work.

Add the selected Profile's workflow and business adapters for each supported
class. A prior authorization preparation service needs its defined sources,
representations, outputs, and handoff behavior. Submission, decision reporting,
and delegated review require their own declared functions and authority.
Optional referee observation or enforcement also needs explicit powers,
scope, and failure handling.

## Verify the supported scope

The example files allow checks of structure, references, receipts, and expected
state. Running an implementation adds evidence about authentication, persistence,
processing, and recovery that a static fixture cannot establish.

| Check | Evidence of success |
| --- | --- |
| Setup and representations | Selected versions agree; required confirmations and setup-record digests match; messages and artifacts validate against their applicable schemas. |
| Accepted work | The request becomes an obligation only after durable acceptance. Each answer names its exact request and preserves the checked scope. |
| Request withdrawal | The supplier's acceptance of the requester's retraction ends the answer duty without implying an answer or ending other commitments. An unaccepted retraction has no such effect. |
| Delivery | Messages covered by the protocol's receipt requirement obtain matching receipts; receipt-only messages create no receipt loop. |
| Invalid representation | POST bodies that fail JSON/JCS input checks return HTTP `400` with `invalid-message-representation`, no receipt, and no item effects. The same failures in response content are rejected locally. Neither changes an earlier verified delivery outcome. |
| Recovery | Restart preserves accepted work; retries produce neither duplicate effects nor new clocks; changed content cannot replace an accepted message under the same ID. |
| Unavailable information | The read failure remains a gap, final inability is explicit, and any promised follow-up remains tracked. |
| Correction | Each sender corrects its own reports, original content remains inspectable, and downstream reconsideration and notification delivery are recorded. |
| Access and retained history | Current authorization is checked on retries and exports; expired or restricted content is reported as a limitation. |
| Referee gating, when supported | Every delivery path requires valid referee clearance or a verified consented outage fallback. Unverified, expired, or out-of-scope bypass claims and attempts to override an applicable block do not permit acceptance. Bypass records and required notice deliveries remain inspectable. |
| Workflow claims | The implementation demonstrates only its supported Profile functions and distinguishes prepared evidence, filing, recorded decisions, and delivered reports. |

Use the [Conformance](../conformance/index.md) page to connect each conformance
claim to its applicable requirement labels and supporting evidence. A valid
example and a successful ordinary exchange are starting points; claims also
cover the relevant failure, recovery, security, and workflow behavior.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[AMEND]: ../exchange-protocol/index.md#item-type-amend
