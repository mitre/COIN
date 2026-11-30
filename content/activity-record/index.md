---
title: Activity Records
weight: 70
category: Specification
---

# Activity Records

An Activity Record preserves a participant's COIN conversation, with explanations
and evidence about message delivery. It shows what the participant sent or
received, why it contributed to the conversation, and which outcomes remain
unconfirmed. Each participant maintains its own view of the conversation.

Activities record inter-participant messages and their delivery attempts. They
do not separately record internal tool calls, database reads, transformations,
or assessment operations. Evidence and findings needed for the exchange remain
in the messages that carry them. Implementations may retain other operational
evidence under their own access rules without making it part of this artifact.

## Following the conversation

The [examplitis infusion exchange](../evidence/index.md#exchanging-evidence-and-findings)
begins after the provider has prepared an assessment. The provider shares it;
the payer asks for its supporting note; the provider supplies the note; and the
payer reports a preliminary finding. Each non-receipt message obtains a receipt.

### Messages and receipts

The provider records its outgoing assessment message and the incoming receipt
as distinct messages. The payer records the same messages with opposite local
directions. The records preserve the original sender, recipient, context,
identifiers, items, and referenced artifact revisions.

The payer's question and the provider's substantive answer are also separate
messages. The answer's `answers` reference identifies the exact REQUEST item.
The question's HTTP response may contain only a receipt; an answer can arrive
later or alongside a receipt in a binding response. One message can also carry
an answer and a new question. The Activity Record does not force these into one
request/response pair or change the binding's delivery rules.


### Justification and supporting information

Every activity includes a concise justification of the maintaining participant's
contribution. A provider can explain why it selected evidence, and a payer can
explain why it requested that evidence.

Optional `justification_basis` references identify supporting content. Only
information needed and authorized for the exchange is sent. The record preserves
what was actually exchanged rather than silently removing unnecessary or incorrect
content afterward.

### Tracking delivery and unanswered questions

The record helps a reviewer distinguish receiving a message from answering it.
For example, when the payer asks for a supporting note, the provider's receipt
confirms acceptance of the request. The payer is still waiting for the note or
an explanation of why it cannot be supplied. A progress update or partial answer
may leave some of that work outstanding.

Delivery can also be uncertain. If the connection times out, the sender may not
know whether the other participant received the message. The record preserves
that uncertainty and connects any retries to the earlier attempt, so a reviewer
can follow what happened without mistaking repeated delivery for a new question.

### Keeping corrections and gaps visible

When a participant corrects an earlier message, the record keeps both the original
and the correction. A reviewer can see what changed and why. Updating a local
record alone does not communicate a correction to the other participant; that
requires a [correction message](../exchange-protocol/index.md#coin-amend).

If a message cannot be read or supporting content is unavailable, the record
preserves what can be safely retained and explains the gap. This lets a reviewer
distinguish an unsuccessful or incomplete exchange from one whose contents and
delivery are established.

## Representing the example

The [provider Activity Record](../examples/activity-record-provider.json)
and [payer Activity Record](../examples/activity-record-payer.json) follow the
[examplitis exchange](../examples/evidence-exchange.json), beginning with the
assessment introduced in the [preparation example](../examples/evidence-and-activity.json).
Both records preserve the same messages alongside justifications and delivery
evidence. The records represent the state after all receipts have arrived.

### 1. The provider shares its assessment

```mermaid
---
config:
  themeVariables:
    noteBkgColor: "#f2f5f8"
    noteTextColor: "#24313b"
    noteBorderColor: "#8d9eaf"
---
sequenceDiagram
    accTitle: Sharing the prepared assessment
    accDescr: The provider sends its assessment to the payer in a SUPPLY, followed by the payer acceptance receipt. Each arrow is grouped with separate provider and payer activity-ID notes.
    participant P as Provider
    participant E as Payer
    rect rgb(219, 227, 235)
        P->>E: Share assessment (SUPPLY)
        Note over P,E: Provider: send-assessment
        Note over P,E: Payer: receive-assessment
    end
    rect rgb(219, 227, 235)
        E->>P: Confirm acceptance (RECEIPT)
        Note over P,E: Provider: receive-assessment-receipt
        Note over P,E: Payer: send-assessment-receipt
    end
```

The provider's `send-assessment` and the payer's `receive-assessment` contain
identical `exchange.message` objects. Their justifications describe each side's
contribution. The provider explains why it shared its findings, and the payer
explains why it accepted them for review. Each activity's `actor` identifies the
local agent, while the embedded message keeps its original sender and actor.

The provider's `lifecycle.receipts` points to the payer's acceptance receipt,
also retained in `receive-assessment-receipt`. This supports the outgoing
activity's `accepted` delivery state, but it does not establish agreement with the
assessment.

### 2. The payer asks for the supporting note

```mermaid
---
config:
  themeVariables:
    noteBkgColor: "#f2f5f8"
    noteTextColor: "#24313b"
    noteBorderColor: "#8d9eaf"
---
sequenceDiagram
    accTitle: Requesting the supporting note
    accDescr: The payer requests the supporting note, followed by the provider acceptance receipt. Each arrow is grouped with separate provider and payer activity-ID notes.
    participant P as Provider
    participant E as Payer
    rect rgb(219, 227, 235)
        E->>P: Ask for supporting note (REQUEST)
        Note over P,E: Provider: receive-note-request
        Note over P,E: Payer: send-note-request
    end
    rect rgb(219, 227, 235)
        P->>E: Confirm acceptance (RECEIPT)
        Note over P,E: Provider: send-request-receipt
        Note over P,E: Payer: receive-request-receipt
    end
```

The payer's `send-note-request` links back to `receive-assessment` through
`lifecycle.depends_on`, connecting the request to the assessment that prompted it.
Its justification explains that the payer needs the note to inspect the basis
of the provider's finding.

The provider's `send-request-receipt` confirms acceptance of the request. In the
payer's `receive-request-receipt`, the justification explicitly says the note is
still outstanding.

### 3. The provider supplies the note

```mermaid
---
config:
  themeVariables:
    noteBkgColor: "#f2f5f8"
    noteTextColor: "#24313b"
    noteBorderColor: "#8d9eaf"
---
sequenceDiagram
    accTitle: Supplying the requested note
    accDescr: The provider supplies the requested note, followed by the payer acceptance receipt. Each arrow is grouped with separate provider and payer activity-ID notes.
    participant P as Provider
    participant E as Payer
    rect rgb(219, 227, 235)
        P->>E: Supply supporting note (SUPPLY)
        Note over P,E: Provider: send-note
        Note over P,E: Payer: receive-note
    end
    rect rgb(219, 227, 235)
        E->>P: Confirm acceptance (RECEIPT)
        Note over P,E: Provider: receive-note-receipt
        Note over P,E: Payer: send-note-receipt
    end
```

The SUPPLY's `answers` reference identifies the payer's original request in both
records. The provider's `lifecycle.depends_on` separately links its sending
activity to its earlier activity receiving that request.

The times also reflect each participant's observations. In `send-note`,
`lifecycle.observed_at` is the send time, while `at` is later, when receipt
confirmation was recorded. The payer's `receive-note` instead records its local
observation and durable acceptance times in `lifecycle.observed_at` and
`lifecycle.accepted_at`.

### 4. The payer shares its preliminary finding

```mermaid
---
config:
  themeVariables:
    noteBkgColor: "#f2f5f8"
    noteTextColor: "#24313b"
    noteBorderColor: "#8d9eaf"
---
sequenceDiagram
    accTitle: Sharing the preliminary finding
    accDescr: The payer shares its preliminary finding, followed by the provider acceptance receipt. Each arrow is grouped with separate provider and payer activity-ID notes.
    participant P as Provider
    participant E as Payer
    rect rgb(219, 227, 235)
        E->>P: Share preliminary finding (SUPPLY)
        Note over P,E: Provider: receive-finding
        Note over P,E: Payer: send-finding
    end
    rect rgb(219, 227, 235)
        P->>E: Confirm acceptance (RECEIPT)
        Note over P,E: Provider: send-finding-receipt
        Note over P,E: Payer: receive-finding-receipt
    end
```

The payer's `send-finding` links to `receive-note` through `lifecycle.depends_on`,
connecting the reported finding to the communication that supplied its evidence.
The payer records the message containing its finding.

The assessment and its supporting evidence references remain inside the SUPPLY
in `exchange.message.items`. The provider's `receive-finding` preserves that
payer-authored assessment alongside its own explanation for accepting it for
review. The provider's original assessment remains in the earlier message.

## Technical reference

The following sections define [record contents](#record-contents),
[exchange evidence and references](#exchanges-versions-and-references),
[delivery state and lifecycle](#delivery-state-and-lifecycle), and
[access and audit](#access-and-audit). The
[artifact schema](../schemas/artifact.schema.json) defines the JSON structure.

### Record contents

{{< requirement "coin-activity" >}} An `activity-record` artifact SHALL preserve
inter-participant conversation messages and their observed delivery attempts,
including failures and retries. It SHALL NOT add internal operations as Activities.
It has the following fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `kind` | Yes | `activity-record`. |
| `id` | Yes | Stable URI identifying the record. |
| `version` | Yes | Immutable record revision. |
| `participant` | Yes | URI of the accountable participant maintaining the record. |
| `conversation_id` | Yes | Conversation covered by the record. |
| `context` | Yes | URI of an exact confirmed context revision for this conversation. |
| `activities` | Yes | Recorded message attempts in local recording order. Use an empty array when no attempts have been recorded. |
| `profile` | No | Exact selected Profile reference using `profile-version`, when applicable. |

Each message retains the context URI that governed it, even when the conversation
later uses a new context revision.

Each activity SHALL have the following content:

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | Yes | Stable identifier of this local message attempt, unique in the record. |
| `at` | Yes | When this activity's observed state was recorded. |
| `actor` | Yes | URI of the local person or service acting for the maintaining participant. |
| `delivery_state` | Yes | `pending`, `accepted`, `rejected`, `unconfirmed`, or `not-required`, as defined below. |
| `justification` | Yes | Concise explanation of the maintaining participant's contribution or handling. |
| `justification_basis` | No | Content references supporting that explanation. |
| `outcome` | When needed | Explanation of an error, uncertainty, or limitation not apparent from the retained message and delivery state. |
| `exchange` | Yes | Direction and original message or retained Content. |
| `lifecycle` | When applicable | Local observation times, retry relationships, and receipt references. |

### Exchanges, versions, and references

{{< requirement "coin-activity-messages" >}} An activity's `exchange` SHALL retain
exact original content, inline or by an authorized fixed Content reference:

| Field | Required | Meaning |
| --- | --- | --- |
| `direction` | Yes | `sent` or `received`, relative to the maintaining participant, regardless of HTTP request/response placement. |
| `message` | One of message or content | The original COIN message object. |
| `content` | One of message or content | Content retaining the original representation, such as protected fixed content or malformed text. |
| `message_ref` | When using content and identity is known | Exact `{message_id}` reference; it does not replace retained content. |

Original message content SHALL remain unchanged. Check its representation under
the originally selected binding and schemas; retaining an invalid attempt does
not establish its validity or acceptance. Direction SHALL agree with the record's
participant as sender or recipient.

When using `content` instead of an inline message, `outcome` SHALL explain why
and identify any access or integrity limitations. Invalid messages follow the
[binding's input-error rules](../http-binding/index.md#an-input-representation-error).

Supporting references follow the
[reference conventions](../conventions/index.md#content-and-metadata). Keep local
activity IDs distinct from message and item references.

Changed record content SHALL use a new artifact version while retaining earlier
revisions. Corrections to exchanged messages follow the protocol's
[amendment rules](../exchange-protocol/index.md#coin-amend).

### Delivery state and lifecycle

{{< requirement "coin-activity-delivery" >}} Activity `delivery_state` SHALL describe
the evidence available to the maintaining participant for this attempt:

| State | Meaning |
| --- | --- |
| `pending` | Attempt in progress; no delivery decision is yet established. |
| `accepted` | Local durable acceptance, or an authenticated accepted receipt matching the exact attempted message, is established. |
| `rejected` | Local pre-acceptance rejection, or a matching rejected receipt from the recipient, is established. |
| `unconfirmed` | The result cannot be established, for example after a lost response or unresolved reference. |
| `not-required` | Receipt confirmation is not required for this receipt-only message. This is not evidence of counterparty acceptance. |

An HTTP success code, a local assertion, or a message timestamp alone SHALL NOT
establish counterparty acceptance. A failed retry SHALL NOT revoke an earlier
verified acceptance. Rejection of changed content under an existing message ID
SHALL remain distinguishable from acceptance of the original. These states do
not declare answer completeness, conversation completion, or a business outcome.

The `lifecycle` object records known times, relationships between attempts,
and supporting receipt references:

| Lifecycle field | Required | Meaning |
| --- | --- | --- |
| `observed_at` | When known | Local time of observing the send or receipt of this message attempt. |
| `accepted_at` | When known | Actual acceptance time supported by retained evidence, not inferred from a receipt's sent_at. |
| `retry_of` | For a known retry | Local activity ID of the earlier attempt. Exact retries retain the same immutable message. |
| `receipts` | When relied on | Exact message/item references to receipts supporting this attempt's delivery state. |
| `depends_on` | When applicable | Local activity IDs providing relevant history; these links do not create or transfer protocol duties. |

### Access and audit

{{< requirement "coin-activity-access" >}} Record disclosure SHALL follow current
purpose-limited authorization, agreed retention, and the
[audit interaction](../exchange-protocol/index.md#audit-interaction). Use its
separate confirmed conversation, fixed checkpoint, pagination, and explicit gaps.

The message's conversation and confirmed subject/context identify the authorized
scope. Healthcare Profiles can scope review by patient; unrelated workflows do not
need patient identifiers. A reference or earlier permission does not grant current
access.

An audit MAY carry an Activity Record or its exact reference alongside original
messages, receipts, contexts, agreements, attachments, and separately authorized
supporting evidence. Record contents MAY overlap retained history. Private
operational records are separate evidence, not automatically Activities or
automatically disclosed.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[STATUS]: ../exchange-protocol/index.md#item-type-status
