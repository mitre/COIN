---
title: Profiles
weight: 30
category: Shared Components
---

# Profiles

A Profile is a versioned workflow contract using the [Base](../base/index.md).
It names tasks, participant roles, context, required capabilities, permitted
actions, outputs, review, clocks, handoffs, and completion conditions. A Profile
preserves Base meanings. It may combine upfront requirements, questions,
unsolicited information, and other exchange patterns.

## Required definition

{{< requirement "coin-profile" >}} Each Profile SHALL publish a stable URI `id`, immutable `version`,
`title`, compatible `base_version`, role assignments, required and optional
context fields, required [Capabilities](../capability/index.md), supported
bindings, and its normative workflow document. Context identifies the subject,
episode/population, service or task, and relevant dates as applicable; unrelated
workflows SHALL NOT invent patient or submission identifiers.

The document SHALL identify authorized decisions, review conditions, incomplete
work handling, permitted disclosure, retention, event evidence, applicable clocks,
any supported priority vocabulary/version, code meanings/order/defaults, timing-policy
definitions and change authority, and the conditions for producing each output.
Domain-defined priorities are not Base-wide constants. The selected timing policy
states response, progress, escalation, and non-starvation expectations, including
the policy for permitted omission of priority. It SHALL state what counts as a
formal external submission or acceptance when that matters. Profile metadata and
the normative document share an immutable version.

## Metadata

| Field | Requirement |
| --- | --- |
| `id`, `version`, `title`, `base_version` | Required identity and compatibility. |
| `roles` | Required nonempty list of workflow role identifiers. |
| `capabilities` | Required list of Capability definitions; may be empty. |
| `bindings` | Required nonempty list of exact binding references. |
| `document` | Required URI for the normative workflow description. |
| `priority_systems` | Optional fixed domain vocabulary references; values are defined by those domain specifications. |
| `timing_policies` | Optional fixed policy references; the conversation agreement selects the applicable policy and omission/default behavior. |

The [PA Profile metadata](../examples/pa-profile.json) is a concrete example.
Schemas are available on [Schemas and Examples](../schemas/index.md).

## Selection and change

Before dependent work, participants SHALL select compatible versions and establish
required capabilities and authorization. The selection is retained as connection
or conversation configuration; it need not be repeated in every item. Address or
organization changes do not change a Profile, but authority and available access
must be reevaluated. A changed Profile requires explicit agreement and review of
affected work; it does not silently replace prior obligations or clocks.

## Conformance classes

A Profile may define separable role/capability classes with explicit prerequisites.
A preparation-only implementation SHALL NOT claim decision-service or review-service
conformance. Criteria satisfied, a packet prepared, a request filed, a decision
recorded, and a decision delivered are separate completion claims.
The [PA specialization](../prior-authorization/index.md) makes these distinctions.
