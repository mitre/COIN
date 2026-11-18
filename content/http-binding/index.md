---
title: HTTP/JSON Binding
weight: 80
category: Bindings
---

# HTTP/JSON Binding

**Identifier: `urn:coin:binding:http-json`, version `unified-draft-4`.** This binding
encodes the Base and common artifacts as JSON over HTTPS. The route version `v1`
is distinct from specification, Profile, policy, and artifact versions. These are
specified routes, not services implemented by this documentation site.

## JSON and configuration

{{< requirement "coin-http-json" >}} Objects have only defined fields except explicitly open `data`, context,
parameters, metadata, and Profile-defined arguments. No duplicate keys, null
placeholders, implicit type conversions, or empty identifier strings are allowed.
JSON values inside opaque domain `data` follow their declared format and may use
its null semantics. UTC `Z` is recommended for new timestamps; any RFC 3339 time
with explicit timezone is accepted. Exact identifiers are case-sensitive.

Deployments SHALL retain selected versions, participants/actors and permissions,
conversation subject/purpose, supported capabilities/representations, limits,
retention, answer-clock agreements, lifecycle declarers, reconciliation
procedure, agreement revisions, and reference resolution.
Credentials are deployment configuration, not portable Profile metadata.

The [message schema](../schemas/message.schema.json) defines exact fields. Participant
identifiers are URI strings. Message IDs are unique nonempty strings identifying
the assigning participant; context identifies a subject without requiring clinical
fields. Ordinary SUPPLY data may be arbitrary JSON objects under agreed meaning.
Optional message `agreement: {id,version}` identifies the governing conversation
agreement revision; see Base [#coin-context](../base/index.md#coin-context).
Optional SUPPLY `gap_reasons` lists `unknown`, `withheld`, or `unavailable` (the same codes PA search coverage uses) and is permitted only on
`partial` or `unavailable` answers.

REQUEST.priority uses the common coded object `{system,version,code}`; this
binding defines no permitted code list or default code. Domain specifications
define those values. Optional `timing_policy: {id,version}` on REQUEST or STATUS
identifies an already-agreed policy; otherwise the retained conversation/work
agreement applies. Unsupported required vocabulary/code/policy is rejected before
acceptance. STATUS `next_step` remains required for active/waiting work, while
`due_at` is optional. Omitting a timestamp does not omit the effective timing duty.

## Identity and receipt binding

{{< requirement "coin-http-identity" >}} Message identity compares the complete message using RFC 8785
JSON Canonicalization Scheme (JCS), then SHA-256. Object key order and whitespace
do not change logical identity; array order and JSON value types do. The
`received_digest` on every RECEIPT is the common digest object and identifies the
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
decoded bytes. See [normative references](../status/index.md#normative-references).

Message IDs SHALL be globally unique within the federation and issued within an
authenticated sender's agreed namespace. Implementations SHALL prevent a different
participant from reserving or replacing another sender's identity. Participants
retain namespace assignments with the agreement; example short prefixes are
synthetic assignments, not a permission inferred from an arbitrary URI.

## Discovery

`GET /coin/v1/manifest` returns supported Base/binding/Profile versions, capabilities,
media/query/requirements representations, published limits, retention, and escalation
route. The [manifest example](../examples/manifest.json) shows the wire format.
The response SHALL be scoped to the authenticated caller as needed. Capability
advertising does not authorize use. Discovery itself creates no answer duty or
business transaction. Processing failure is an HTTP error, not an empty manifest.

## Message delivery

{{< requirement "coin-http-delivery" >}} `POST /coin/v1/messages` carries one immutable message. Before
acceptance, authenticate, check recipient/context/versions and required meaning,
and resolve same-message references. A rejection has no item effects. Acceptance
durably stores the message, included content, receipt, and pending processing
before acknowledgment. Item processing may complete later.

| HTTP result | Meaning and body |
| --- | --- |
| `202` | Accepted non-receipt message. Body contains `receipt` (a COIN receipt message) and `messages` (zero or more immediate outbound messages). |
| `200` | Accepted receipt-only message. `receipt` is null and `messages` may be empty. This binding wrapper's null does not occur inside the COIN message. |
| `400` | Invalid JSON or insufficient message identity; structured `error` without invented references. |
| `401`, `403` | Authentication/authorization failure; no protected context is disclosed. |
| `422` | Identifiable authorized message rejected for required meaning; `error` and a rejected receipt where safe. |
| `500`, `503` | Processing/availability failure. If acceptance was already durable, recovery remains owed and status cannot retroactively turn it into rejection. |

An error object contains `code` and `message`. Receipt and immediate responses are
full COIN messages; the caller SHALL process them through its normal receive path.
Non-receipt answers require receipts in turn. A returned receipt and answer need
not require separate HTTP round trips. The response schema defines these wrappers.

Exact retries return the retained decision and receipt. An accepted request does
not execute again. Changed content under the same ID receives a distinct rejected
attempt without changing the original acceptance. Retain each delivery attempt
separately from logical message identity. Lost replies trigger bounded retry and
authorized history recovery; transport errors do not establish nonresponse.

## Processing, recovery, and references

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

## Transport and recovery limits

{{< requirement "coin-http-security" >}} Use HTTPS with server validation and an agreed peer authentication
mechanism. Bind the authenticated principal to the claimed sender/actor, recipient,
conversation, and current scopes on every attempt, including retries and audit
continuations. A retained response SHALL NOT be replayed to a newly unauthorized
caller. Tokens and signed retrieval URLs do not appear in ordinary logs, error
bodies, or audit metadata. Responses containing protected conversation data SHALL
include `Cache-Control: no-store`; this is not a substitute for storage protection.
Local synthetic harness HTTP is explicitly outside this deployment requirement.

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

## Structured REQUEST operations

For a gate-required conversation, `Coin-Assurance-Action` carries the fixed URI
of an `assurance-action` obtained from the agreed referee. The receiver verifies
its authenticated origin, exact agreement, attempted digest, decision, and validity
using the configured lookup/proof mechanism before acceptance. This header is
outside the message digest. A locator without an authenticated matching action
is insufficient. Both directions and alternate delivery paths enforce the same
requirement; a local test-control lookup is not a production security mechanism.

The `operation` object contains `name` and `arguments`. This draft defines:

| Name | Arguments and answer |
| --- | --- |
| `requirements` | `profile` reference and `context`; returns scoped requirements or a partial/unavailable explanation. |
| `clarify` | Exact `requirements_ref` item reference and `target_id`; request text asks the question; answer identifies its authority, scope, and limits. |
| `check` | Exact `requirements_ref`, `target_id`, and an evidence artifact; returns a preliminary assessment, not an authorization. |

At most one of `operation`, `query`, and `audit` is present. Their structured
meaning SHALL agree with readable `text`. Required unsupported operations or
languages are rejected before acceptance. These operations create ordinary tracked
REQUESTs; they do not evade receipts, answer clocks, or correction duties.

Audits use `audit` with target/checkpoint and return `data.kind: audit-history`.
Checkpoints contain an immutable `id`, timezone-qualified `captured_at`, and
nonempty `positions` mapping custodian identifiers to stable log positions.
Historical `messages` retain their original representations and versions.
`attachment_records` link an exact attachment `reference` to `checked_at`,
`current` Content, and `explanation`; they supplement rather than edit the original
descriptor. The enclosing SUPPLY carries sources, coverage, and completeness.
Pages identify fixed target/checkpoint, sequence, last-page state, and continuation
information. Audit continuation uses a new REQUEST.audit with the identical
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

## Examples and scope of implementation

The [mixed exchange](../examples/mixed-exchange.json) contains a request, partial
answer and further question, receipts, and pending status. The conformance trace
format instruments actual attempts, acceptance, effects, handoffs, and external
events; it is a testing interface, not an additional production message type.

The former `/coin/v0/requirements/...` endpoints are legacy operations. Adapters
must assign stable logical requests, preserve actual original attempts and
authority/context, and make any missing acceptance/deadline guarantees explicit.
An HTTP 200 from the old API cannot be relabeled as a durable COIN receipt without
the corresponding implementation. This package specifies the binding and checks
recorded evidence; it does not yet implement a production endpoint.
