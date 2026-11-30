---
title: HTTP/JSON Binding
weight: 90
category: Implementation
---

# HTTP/JSON Binding

The HTTP/JSON Binding defines how COIN messages travel between services over
HTTPS. A sender submits a JSON message to the recipient's endpoint. The recipient
checks the message, durably accepts it or rejects it, and returns the appropriate
response. Accepted work may produce an answer immediately or through a later
delivery.

The [Exchange Protocol](../exchange-protocol/index.md) defines what the messages
mean and what participants owe each other. This binding supplies the routes,
JSON representation, identity checks, and recovery behavior needed to carry
out those exchanges. The [Implementer Guide](../implementer-guide/index.md)
connects them to the surrounding workflow and retained records.

## From a conversation to an HTTP exchange

Consider the examplitis example. The provider has shared a preparation assessment.
The payer needs the note supporting one finding, so it sends a message containing
a [REQUEST] item. The provider acknowledges acceptance, supplies the note, and
receives confirmation that its answer was delivered.

There are three distinct records in that sequence:

| Record | What it establishes |
| --- | --- |
| HTTP response | The result of this delivery attempt, with a binding response body. |
| COIN receipt | Acceptance or rejection of an exact message by the addressed participant. |
| COIN answer | The supplied information or explicit inability, linked to the request it answers. |

A `202` response can contain a receipt before the answer is ready. The supplier
then sends the answer to the requester's endpoint. If an answer is ready during
the initial HTTP exchange, the response can also carry it. In either case, the
answer needs its own acceptance and receipt.

The route version `v1` identifies the HTTP API route. Protocol, binding, Profile,
policy, and artifact revisions are separate selections. The routes below specify
what an implementation provides; this documentation site does not run them.

## Deliver the example over HTTP

The [HTTP delivery example](../examples/http-evidence-exchange.json) shows all
four message deliveries in the [evidence exchange](../examples/evidence-exchange.json).
Each request and response contains complete message objects. The original bundle
supplies the agreement, context, setup records, and retained Criteria.

### Discover support and establish the context

Use the configured peer address and authentication to obtain
`GET /coin/v1/manifest`. Check compatible protocol, binding, and selected Profile
versions, required capabilities and formats, and the published limits. Advertising
support does not establish permission to access a patient's information.

Establish the confirmed context through the deployment's authenticated setup
service or configuration channel. This binding does not define a universal HTTP
route for proposing or confirming contexts. The configured channel supplies those
operations and the locations of trusted setup evidence. The
[setup reference](#conversation-setup) defines the required verification.

The following exchange starts after both participants have verified that setup
and the provider's preparation assessment has been accepted. The request's
`about` reference identifies that earlier report.

### Send the request

The payer authenticates as its configured actor and posts the following complete
message to the provider. Credentials are supplied by the agreed authentication
mechanism and are omitted from the illustration.

```http
POST /coin/v1/messages HTTP/1.1
Host: provider.example.org
Content-Type: application/json
```

```json
{
  "exchange-protocol-version": "{{% param "specVersion" %}}",
  "message_id": "urn:example:payer:message:examplitis-infusion:request-evidence",
  "conversation_id": "urn:example:conversation:examplitis-infusion-evidence",
  "context": "https://example.org/setup/contexts/examplitis-infusion-evidence/1",
  "sender": "urn:example:organization:tutorial-payer",
  "recipient": "urn:example:organization:tutorial-provider",
  "actor": "urn:example:agent:tutorial-payer",
  "sent_at": "2026-11-19T14:02:10Z",
  "subject": {
    "patient": "urn:example:patient:tutorial",
    "service": "examplitis-infusion"
  },
  "purpose": "Inspect the evidence supporting the preparation findings for the fictional examplitis infusion case.",
  "items": [
    {
      "item_id": "supporting-note",
      "type": "REQUEST",
      "about": [
        {
          "message_id": "urn:example:provider:message:examplitis-infusion:prepared-assessment",
          "item_id": "prepared-assessment"
        }
      ],
      "text": "Supply evidence artifact urn:example:evidence:examplitis-infusion, version 1, containing note 1, revision 1, used for treatment-unsuitable in your assessment. Include the source and reviewed scope. This asks for the existing evidence, not a new treatment-history search."
    }
  ]
}
```

The provider checks identity, authority, context, versions, required meaning, and
references before accepting. It then durably retains the message, included bytes,
receipt, and pending processing. The accepted [REQUEST] item now creates an answer duty.

### Return and verify the receipt

The provider returns this response after durable acceptance. The `receipt` is a
complete COIN message. Its digest identifies the exact attempted request using
the binding's canonicalization rules.

```http
HTTP/1.1 202 Accepted
Content-Type: application/json
Cache-Control: no-store
```

```json
{
  "receipt": {
    "exchange-protocol-version": "{{% param "specVersion" %}}",
    "message_id": "urn:example:provider:message:examplitis-infusion:receipt-request-evidence",
    "conversation_id": "urn:example:conversation:examplitis-infusion-evidence",
    "context": "https://example.org/setup/contexts/examplitis-infusion-evidence/1",
    "sender": "urn:example:organization:tutorial-provider",
    "recipient": "urn:example:organization:tutorial-payer",
    "actor": "urn:example:agent:tutorial-provider",
    "sent_at": "2026-11-19T14:02:11Z",
    "subject": {
      "patient": "urn:example:patient:tutorial",
      "service": "examplitis-infusion"
    },
    "purpose": "Inspect the evidence supporting the preparation findings for the fictional examplitis infusion case.",
    "items": [
      {
        "item_id": "receipt",
        "type": "RECEIPT",
        "for_message": {
          "message_id": "urn:example:payer:message:examplitis-infusion:request-evidence"
        },
        "result": "accepted",
        "received_digest": {
          "algorithm": "sha-256",
          "value": "ecd01f0693b1b705f8899f707dddc63f0d24a171a08c8347b466261a3d0de10d"
        }
      }
    ]
  },
  "messages": []
}
```

The empty `messages` array means that this response carries no immediate outbound
answer. The payer authenticates and processes the returned receipt, checking its
sender, recipient, context, conversation, request reference, and digest before
updating delivery state. The answer duty remains open.

### Deliver the answer and subsequent finding

The provider later posts a message containing the evidence [SUPPLY] item to the payer's
`/coin/v1/messages` endpoint. The item's `answers` reference identifies the supporting-note
request and `completeness` is `complete`. The payer returns `202` with the accepted
receipt for that answer. After inspecting the note, the payer posts its preliminary
finding to the provider, which returns that report's receipt.

In this example all four receipts travel in HTTP response bodies. They need no
receipts of their own. If a receipt-only message is instead delivered through a
separate POST, its accepted HTTP response is `200` and can have this body:

```json
{
  "receipt": null,
  "messages": []
}
```

The wrapper's `null` means there is no further receipt to return. It is outside
the COIN message. When a response's `messages` array contains an immediate answer
or another non-receipt message, the caller processes it through the normal receive
path and sends the required receipt back through the agreed delivery route.

## When delivery does not proceed as expected

A missing HTTP response leaves the sender uncertain about delivery. It does not
prove that the recipient failed to accept the message. Retry the exact message
within the agreed bounds or use authorized history recovery. The recipient
rechecks current access and returns the retained decision without repeating
accepted work or resetting its clock.

Changed content under the same message ID is a different attempt and is rejected
without replacing the original acceptance. Correct accepted content through [AMEND] items
and retain both versions. A service failure after acceptance leaves processing
and recovery owed; it cannot retroactively reject accepted work.

An operational failure can also prevent an answer. In the
[unavailable-evidence variation](../implementer-guide/index.md#the-supporting-evidence-cannot-be-retrieved),
the request was accepted successfully, but the retained note cannot be read.
That produces an explicit [SUPPLY] item explaining inability. An HTTP `503` alone would
neither answer the question nor establish that the clinical information is absent.

## Technical reference

| Binding property | Value |
| --- | --- |
| Identifier | `urn:coin:binding:http-json` |
| Revision | `{{% param "specVersion" %}}` |
| Route version | `v1` |
| Transport and representation | HTTPS and JSON |

The following requirements define the binding. The examples above illustrate
them under the stated setup and authority assumptions.

| Subject | Reference |
| --- | --- |
| Structural and semantic checks | [Representation and validation](#representation-and-validation), [JSON and configuration](#json-and-configuration) |
| Setup and peer support | [Conversation setup](#conversation-setup), [discovery](#discovery) |
| Exact message identity | [Identity and receipt binding](#identity-and-receipt-binding) |
| Delivery and retained work | [Message delivery](#message-delivery), [processing, recovery, and references](#processing-recovery-and-references) |
| Protected transport and bounds | [Transport and recovery limits](#transport-and-recovery-limits) |
| Structured requests | [Operations, queries, and audits](#structured-request-operations) |

### Representation and validation

The Exchange Protocol defines behavior. This binding defines its JSON and HTTP
representation. The [schemas](../schemas/index.md) constrain the structure of
that representation for `{{% param "specVersion" %}}`.

{{< requirement "coin-http-representation" >}} Implementations SHALL enforce the
schemas' structural constraints, including declared formats under JSON Schema
Draft 2020-12, together with the binding's and Exchange Protocol's behavioral
requirements. Prose, schemas, and examples SHALL use consistent representations. A contradiction is a specification defect
and does not authorize an implementation to choose a different meaning silently.

Schema validation checks fields, types, and structural conditions. Implementations
also check reference resolution, confirmed authority and context, receipt digests,
artifact meaning, and obligations across messages. Schema validity alone does not
establish any of those facts. Historical audit objects retain their original
representations and are checked against their original selected revisions.

Protocol control fields use the same names as the Exchange Protocol. The following
references distinguish the revisions they identify:

| Object or reference | Revision field |
| --- | --- |
| Conversation agreement | `conversation-agreement-version` |
| Protocol binding | `protocol-binding-version` |
| Profile | `profile-version` |
| Additional Capability selected by an agreement | `capability-version` |
| Priority vocabulary | `priority-vocabulary-version`, alongside `system` and `code` in a priority label |
| Timing, retention, or access policy | `timing-policy-version`, `retention-policy-version`, or `access-policy-version` |
| Standing arrangement | `standing-arrangement-version` |
| Shared artifact or source metadata | `version`, as defined by the shared artifact rules |

References to agreements, bindings, Profiles, Capabilities, policies, and standing
arrangements contain `id` and the corresponding revision field. Optional `kind`
and retrieval `location` qualify a reference without changing its identity. Profile
`priority_systems` entries contain `system` and `priority-vocabulary-version`.
They identify supported vocabularies without selecting a code. An artifact's
revision is distinct from a policy revision reported in its content.

### JSON and configuration

{{< requirement "coin-http-json" >}} Objects have only defined fields except explicitly open `data`, domain context
objects, parameters, metadata, and Profile-defined arguments. Domain context
objects include `query_context` and requirements-selection context; the message
`context` is a URI. No duplicate keys, null
placeholders, implicit type conversions, or empty identifier strings are allowed.
JSON values inside opaque domain `data` follow their declared format and may use
its null semantics. Uppercase UTC `Z` is recommended for new timestamps; any RFC 3339
time with explicit timezone is accepted, including lowercase `z` for UTC. Exact
identifiers are case-sensitive.

Deployments SHALL retain selected versions, participants/actors and permissions,
conversation subject/purpose, supported capabilities/representations, limits,
retention, answer-clock agreements, lifecycle declarers, reconciliation
procedure, agreement revisions, and reference resolution.
Credentials are deployment configuration, not portable Profile metadata.

The required message field `exchange-protocol-version` identifies the selected
Exchange Protocol revision. It is separate from the binding's
`protocol-binding-version`.

Participant identifiers are URI strings. Message IDs are unique nonempty strings identifying
the assigning participant; context identifies a subject without requiring clinical
fields. A [SUPPLY] item's `data` may be an arbitrary JSON object under agreed meaning.
Every message carries `context`, an absolute URI identifying its exact confirmed
context revision. Optional message `agreement` contains `id` and
`conversation-agreement-version`; when present it SHALL match the referenced
context's agreement. It supplements the required context reference.
The optional `gap_reasons` field on a [SUPPLY] item lists `unknown`, `withheld`, or
`unavailable` and is permitted only on `partial` or `unavailable` answers.

The `priority` field on a [REQUEST] item uses `{system,priority-vocabulary-version,code}`;
this binding defines no permitted code list or default code. Domain specifications
define those values. Optional `timing_policy: {id,timing-policy-version}` on a [REQUEST]
or [STATUS] item identifies an already-agreed policy; otherwise the retained
conversation/work agreement applies. Unsupported required vocabulary/code/policy is
rejected before acceptance. The `next_step` field on a [STATUS] item remains required for
active/waiting work, while `due_at` is optional. Omitting a timestamp does not omit
the effective timing duty.

The `resumption_event` and `fallback` fields are required when `scope` is
`conversation` and `state` is `waiting`. They are optional for work-scoped
statuses, including when `scope` is omitted and defaults to `work`. Work still
needs an accountable owner, next action, checkpoint or monitored resumption
condition, and escalation route under
[#coin-pending](../exchange-protocol/index.md#coin-pending). These field rules also
apply to a [STATUS] replacement in an [AMEND] item.

### Conversation setup

The [conversation schema](../schemas/conversation.schema.json) defines agreements,
contexts, confirmations, and retained setup records. An agreement records its
maintaining authority in `authority`, intended subjects and purposes in `scope`,
and role obligations in the `roles` object. Optional `subject` and `purpose` fix
exact values that a context may inherit. Other policy entries can contain readable
rules, domain-defined objects, or references using the revision fields above.
Inline rules are fixed by the enclosing agreement or context revision. A reference
alone is resolved to its retained rules before dependent processing.

This binding supports authenticated provisioning.

{{< requirement "coin-http-setup" >}} A deployment SHALL configure an
authenticated setup service or configuration channel for proposing contexts,
collecting confirmations, and distributing completed contexts. It SHALL configure
trusted setup-record custodians and authorize each confirming actor for its
participant and proposed scope. These are setup operations outside the five item
functions. The deployment publishes their locations to its authorized participants.

A context's `id` SHALL resolve through authenticated retrieval or a verified
retained configuration copy to that exact definition. The URI is the complete
lookup key. Inherited subject and purpose values, role assignments, required
contacts, and acceptance by all required participants are semantic checks beyond
schema validation. An empty `confirmations` array represents a proposal.

A confirmation's `basis` is `"explicit"` or an object whose `standing_arrangement`
contains `id` and `standing-arrangement-version`. Its `evidence` contains an
`authenticated_setup_record` URI. The trusted setup custodian SHALL retain an
immutable record at that URI containing its `id`, the context URI, conversation
identifier, complete confirmation, and a `definition_digest`. That digest uses
JCS and SHA-256 over the context with the entire `confirmations` property removed.
The record's confirmation includes the same evidence URI.

Before accepting the confirmation, a verifier SHALL authenticate the record's
custodian, verify the recorded actor's authority, compare the complete confirmation
and conversation/context identifiers, and recompute the definition digest. A
self-asserted record or matching digest alone is insufficient. Record integrity
and authenticated custody protect the confirmation fields, including its basis
and time. Secrets and credentials remain outside the record.

For a context change, the setup record also carries `transition`, describing how
new messages and outstanding work use the old and new revisions. Verifiers SHALL
check that every participant required by the Exchange Protocol confirmed the same
definition and transition. Context schema validity does not establish that consent.
Retained definitions, confirmations, and setup evidence follow the disclosed
retention and access rules.

### Identity and receipt binding

{{< requirement "coin-http-identity" >}} Message identity compares the complete message using RFC 8785
JSON Canonicalization Scheme (JCS), then SHA-256. Object key order and whitespace
do not change logical identity; array order and JSON value types do. The
`received_digest` on every [RECEIPT] item is the common digest object and identifies the
attempted message, including a changed-body rejection under an already used ID.
It does not identify the receipt itself. Accepted and rejected variants of the
same message ID remain separate attempts; a rejection of changed bytes cannot
revoke the original acceptance. Receipts must match the original recipient,
requester, conversation, and attempted digest before affecting delivery state.

Messages SHALL conform to JCS input constraints: valid Unicode, finite JSON
numbers, and interoperable numeric precision. Exact integers outside
-(2^53-1) through 2^53-1 and exact arbitrary-precision decimals use a declared
string representation or serialized attachment. A receiver SHALL reject
noncanonicalizable required input rather than round it silently. JCS does not
normalize Unicode or establish authorship. File digests still cover original
decoded bytes. See [References](../conventions/index.md#references).

For `POST /coin/v1/messages`, an attempt containing malformed JSON, duplicate
keys, or values that violate these JCS input constraints SHALL be rejected before
acceptance with HTTP `400` and `error.code: invalid-message-representation`. The
response SHALL omit `receipt`, even when the sender, message identifier, and
context can otherwise be verified. The receiver SHALL NOT substitute a digest of
raw request bytes or repaired, rounded, or truncated content. The attempt has no
item effects and SHALL NOT replace or revoke any retained message, acceptance,
or receipt under the same identifier. This implements the exception in
[#coin-receipts](../exchange-protocol/index.md#coin-receipts).

If input received in an HTTP response fails these JSON/JCS input constraints,
the caller SHALL record a binding error and SHALL NOT accept the invalid
representation, execute its item effects, or generate a COIN receipt for it.
It SHALL preserve any earlier verified delivery outcome and use bounded retry
or authorized history recovery for an original delivery that remains unconfirmed.
An HTTP success code does not establish acceptance of returned content.

Message IDs SHALL be globally unique within the federation and issued within an
authenticated sender's agreed namespace. Implementations SHALL prevent a different
participant from reserving or replacing another sender's identity. Participants
retain namespace assignments with the agreement; example short prefixes are
synthetic assignments, not a permission inferred from an arbitrary URI.

### Discovery

`GET /coin/v1/manifest` returns supported Exchange Protocol versions in the
nonempty `exchange-protocol-versions` array. It also returns binding and Profile
versions, capabilities, media/query/requirements representations, published limits,
retention, and an escalation route.
The response SHALL be scoped to the authenticated caller as needed. Capability
advertising does not authorize use. Discovery itself creates no answer duty or
business transaction. Processing failure is an HTTP error, not an empty manifest.

### Message delivery

{{< requirement "coin-http-delivery" >}} `POST /coin/v1/messages` carries one immutable message. Before
acceptance, authenticate, check recipient/context/versions and required meaning,
and resolve same-message references. A rejection has no item effects. Acceptance
durably stores the message, included content, receipt, and pending processing
before acknowledgment. Item processing may complete later.

| HTTP result | Meaning and body |
| --- | --- |
| `202` | Accepted non-receipt message. Body contains `receipt` (a COIN receipt message) and `messages` (zero or more immediate outbound messages). |
| `200` | Accepted receipt-only message. `receipt` is null and `messages` may be empty. This binding wrapper's null does not occur inside the COIN message. |
| `400` | Invalid JSON/JCS input or insufficient message identity; structured `error` without a COIN receipt. JSON/JCS input failures use `invalid-message-representation`. |
| `401`, `403` | Authentication/authorization failure; no protected context is disclosed. |
| `422` | Canonicalizable, identifiable authorized message rejected for structure or required meaning; `error` and a rejected receipt where safe. |
| `500`, `503` | Processing/availability failure. If acceptance was already durable, recovery remains owed and status cannot retroactively turn it into rejection. |

An error object contains `code` and `message`. Receipt and immediate responses are
full COIN messages; the caller SHALL process them through its normal receive path.
Non-receipt answers require receipts in turn. A returned receipt and answer need
not require separate HTTP round trips.

Exact retries within retained idempotency history return the retained decision
and any required receipt. An accepted request does not execute again. Changed
content under the same ID receives a distinct rejected attempt without changing
the original acceptance. Invalid JSON/JCS input follows the `400` path even when
it reuses a retained identifier. Retain each delivery attempt separately from
logical message identity. Lost replies trigger bounded retry and
authorized history recovery; transport errors do not establish nonresponse.

#### An input representation error

For example, an otherwise identifiable message containing the exact numeric
value `9007199254740993` violates the binding's integer precision limit. The
receiver returns this response before acceptance, without computing a receipt
digest from a rounded value:

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json
```

```json
{
  "error": {
    "code": "invalid-message-representation",
    "message": "The request body does not satisfy the JSON and JCS input requirements."
  }
}
```

The response reports failure of this attempt and creates no answer or receipt
duty. A repair changes the message content and therefore uses a new message
identifier under [#coin-identity](../exchange-protocol/index.md#coin-identity).

### Processing, recovery, and references

Endpoints SHALL retain independent accepted history, outbound delivery state,
unfinished work, amendments, and obligation projections. Recovery finishes accepted
but interrupted processing without duplicate effects or clock resets. A state
view can be derived from accepted events; a coordinator or assurance observer
does not supply authoritative state to both endpoints merely to make them agree.

A reference is `{message_id}` or `{message_id,item_id}`, with `attachment_id` when
identifying a file. Missing authorized history may be recovered through the audit
interaction or an agreed retrieval route; permissions are checked separately.
No unauthenticated public transcript endpoint is implied. Attachment Content and
artifact identifiers preserve exact original versions across transport attempts.

An [Activity Record](../activity-record/index.md) represents the participant's
COIN message attempts, including messages carried in an HTTP response. Receipt
and immediate-answer messages have their own directions and identities; they
are not merged into the attempted message. Local justification and lifecycle
metadata remain outside the original message and its canonical digest. Internal
recovery and business-system records remain separate evidence.

### Transport and recovery limits

{{< requirement "coin-http-security" >}} Use HTTPS with server validation and an agreed peer authentication
mechanism. Bind the authenticated principal to the claimed sender/actor, recipient,
conversation, and current scopes on every attempt, including retries and audit
continuations. A retained response SHALL NOT be replayed to a newly unauthorized
caller. Tokens and signed retrieval URLs do not appear in ordinary logs, error
bodies, or audit metadata. Responses containing protected conversation data SHALL
include `Cache-Control: no-store`; this is not a substitute for storage protection.

{{< requirement "coin-http-limits" >}} Deployments SHALL publish and enforce encoded message/decoded file
size, nesting, item/page count, execution, retry, and retention limits before
expensive processing. `413` rejects an oversized attempt without item effects;
`429` is temporary throttling and `503` temporary unavailability. Honor an agreed
`Retry-After` limit with bounded retries and escalation. These transport responses
do not create a substantive inability or restart an accepted duty's clock.
Limits and unsupported mandatory meaning are never silently truncated.

Deduplication records survive for the agreed retention window. After that window,
an old ID SHALL NOT silently become fresh work: reject as expired/unknown and use
an explicitly linked new request after reconciliation. At-least-once delivery with
idempotent local effects does not guarantee exactly-once external transactions.
Adapters require their business system's idempotency or reconciliation evidence.

#### Assurance headers

For a gate-required conversation, `Coin-Assurance-Action` carries the fixed URI
of an `assurance-action` obtained from the agreed referee. The receiver verifies
its authenticated origin, exact agreement, attempted digest, decision, and validity
using the configured lookup/proof mechanism before acceptance, subject to the
authorized outage exception below. This header is outside the message digest.
A locator without an authenticated matching action is insufficient.

A delivery MAY omit `Coin-Assurance-Action` when the recipient verifies that it
is covered by an active, previously consented
[`bypass-with-notice` fallback](../assurance/index.md#failure-challenge-and-replacement).
The deployment SHALL configure how recipients authenticate and obtain the retained
activation evidence, and publish that mechanism to authorized participants. The
recipient links its acceptance record to the verified fallback evidence and exact
attempted message. A missing header or sender-supplied bypass claim alone SHALL
NOT authorize acceptance. The fallback creates no referee `allow` action and
does not override an applicable `block` action. Ordinary acceptance and receipt
rules still apply.

Both directions and alternate delivery paths SHALL enforce the same clearance
or verified fallback conditions. A local test-control lookup is not a production
security mechanism.

### Structured [REQUEST] operations

The `operation` object contains `name` and `arguments`.
[Requirements Exchange](../requirements/index.md) explains how participants use
these operations to obtain requirements, clarify their meaning, and check
evidence. This draft defines:

| Name | Arguments and answer |
| --- | --- |
| `requirements` | `profile` reference and `context`; returns scoped requirements or a partial/unavailable explanation. |
| `clarify` | Exact `requirements_ref` item reference and `target_id`; request text asks the question; answer identifies its authority, scope, and limits. |
| `check` | Exact `requirements_ref`, `target_id`, and an evidence artifact; returns a preliminary assessment, not an authorization. |

At most one of `operation`, `query`, and `audit` is present. Their structured
meaning SHALL agree with readable `text`. Required unsupported operations or
languages are rejected before acceptance. These operations create ordinary tracked
[REQUEST] items; they do not evade receipts, answer clocks, or correction duties.

#### Formal queries

A formal `query` uses `language`, optional `query-language-version` and `dialect`,
exactly one of `expression` or `expression_attachment`, and any needed typed
`parameters`. `data_model` is a URI and `data-model-version` identifies its
revision. `query_context` is a domain-defined object describing the authorized
dataset and execution assumptions. It is separate from the message's context URI.

#### Audit requests and responses

Audits use `audit` with target/checkpoint and return `data.kind: audit-history`.
Checkpoints contain an immutable `id`, timezone-qualified `captured_at`, and
nonempty `positions` mapping custodian identifiers to stable log positions.
Historical `messages` retain their original representations and versions.
`agreements` and `contexts` carry the governing historical objects, including
embedded confirmations. Include those records when authorized and available;
otherwise identify the limitation in coverage. Setup evidence remains retrievable
under its original access rules. Historical objects never become new setup or
message-delivery instructions merely by appearing in an audit answer.
`attachment_records` link an exact attachment `reference` to `checked_at`,
`current` Content, and `explanation`; they supplement rather than edit the original
descriptor. The enclosing [SUPPLY] item carries sources, coverage, and completeness.
Pages identify fixed target/checkpoint, sequence, last-page state, and continuation
information. Audit continuation uses a new [REQUEST] item's `audit` with the identical
checkpoint and `continuation` token in a conversation where no collection remains
promised by the prior answer, or explicitly continues that retained work. In the
latter case the final cumulative answer references the original request and all
still-open continuation requests, and reports their remaining work as finished.
A supplier may instead push pages under the original open request. The token is opaque, scoped to requester, target, agreement,
and checkpoint, and expiring. Recheck authority at each page. Final pages identify
all delivered page message IDs, including the final page; receipt confirmation is
a separate delivery fact. Missing, repeated, or swapped page ranges are not a
complete export. `excluded_records` entries contain an authorized `reference`,
`reason` (`restricted`, `expired`, `deleted`, or `unavailable`), and `explanation`.
If even the reference is restricted, report only an authorized aggregate gap.
External file content follows the common Content rules, with access, expiry, and
identity verification. Referenced queries are not implicitly authorized to run.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[AMEND]: ../exchange-protocol/index.md#item-type-amend
[STATUS]: ../exchange-protocol/index.md#item-type-status
[RECEIPT]: ../exchange-protocol/index.md#item-type-receipt
