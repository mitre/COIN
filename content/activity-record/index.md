---
title: Activity Records
weight: 70
category: Shared Components
---

# Activity Records

An Activity Record preserves work supporting a COIN task, including retrieval,
tool calls, transformations, messages, assessments, external transactions, review,
and handoffs. The conversation and activity views use linked evidence; neither
should become an independently rewritten account of the same events.

## Record contents

{{< requirement "coin-activity" >}} An `activity-record` artifact identifies `id`, `version`, the
maintaining `participant`, `context`, `activities`, and an optional selected
`profile`. Each activity has stable `id`, recorded `at`, `actor`, readable `action`
and `outcome`, and `inputs`/`outputs` content references. `exchange`, when present,
retains actual request/response or message content. Failed and incomplete attempts
remain visible. Concise explanations are sufficient; private model reasoning
traces are not required.

| Evidence | Required distinction |
| --- | --- |
| Message or tool attempt | Attempted, delivered, accepted, rejected, or unresolved. |
| Retrieval | Actual source/version and returned scope; empty differs from unavailable or unfinished. |
| Transformation | Input, output, method, and material limitations. |
| External action | Actual transaction, authority, scope, acceptance, and outcome when established. |
| Assessment | Requirements revision, target, finding, basis, and uncertainty. |

## Exchanges, versions, and references

HTTP exchanges retain method, configured service identity, authorized route/body,
response status/body when available, and the observed attempt identity. MCP
exchanges retain request IDs, methods, and authorized parameters/results. Credentials
and unnecessary sensitive fields are excluded from ordinary operational logs.
Where exact originals are necessary and authorized, retain them in separately
protected custody and link a labeled sanitized derivative for ordinary review.
Redaction and omitted scope remain explicit; do not claim the derivative is the
complete original. Invalid or non-JSON bodies remain inspectable within authorized
scope as text or exact Content references. A timeout is not an
application finding; an unavailable response is omitted with a stated limitation.

Use exact COIN message/item references for inter-participant obligations. Activity
input/output references may be JSON Pointers within the immutable record revision
or absolute fixed-content URIs. Array position is not a durable identity across
reordered or revised records. Stable activity IDs and versioned record references
preserve that relationship. Capture mutable inputs or reference fixed revisions;
an unversioned live URL alone does not preserve an earlier assessment basis.

Corrections append superseding evidence or create a new record revision while
retaining original inputs and findings. Recording order and actor timestamps are
not proof of shared acceptance order. A local log claiming delivery is not a
counterparty receipt. The binding identifies acceptance and recovery evidence.

## Access and audit

Each participant retains its authorized operational record. Profiles define
retention and which evidence must be shared for review. Private operations,
source permissions, and protected metadata are not automatically public.
The [audit interaction](../base/index.md#audit-interaction) returns conversation
history and explicitly scoped supporting activity evidence, identifying gaps and
restrictions. Embedded historical messages or tool requests SHALL NOT execute
again. An auditor or assurance intermediary reports what its evidence supports
and what remains unverified.
