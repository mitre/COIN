---
title: Capabilities
weight: 40
category: Shared Components
---

# Capabilities

A Capability specifies an ability or scoped data access that an implementation
must provide for a role. It may concern a FHIR API, document collection, query
mechanism, submission service, audit access, or another operation. Capabilities
are technology-neutral unless a Profile explicitly selects an interface.

## Definitions and availability

{{< requirement "coin-capability" >}} A definition SHALL contain `id`, `description`, `scope`, and
`roles`; optional `requirements` states additional constraints. The enclosing
Profile fixes its version. Requirements SHALL identify relevant representations,
versions, sources, authorization conditions, expected results, and failure or
partial-result behavior. A declaration is not proof of access or a permission grant.

Implementations SHALL publish supported capabilities through the binding and
establish actual availability and authorization for the task before dependent
processing. Distinguish support in principle, configured access, permitted scope,
and successful use. An unavailable required capability triggers the Profile's
partial-result, recovery, stopping, or review rules; it does not create a negative
domain finding.

## Data access

A data-access guarantee identifies sources, subjects/populations, period, query
limits, and retention or retrieval boundaries. Returned information SHALL retain
source identity, versions, actual coverage, and access limitations. A successful
empty search differs from restricted, failed, or unfinished retrieval. Access to
an index is not review of every underlying record. A counterpart's citation does
not grant access to its private sources.

## Example

```json
{"id":"clinical-record-read","description":"Read authorized clinical records and source documents.","scope":"The established patient and episode under this Profile.","roles":["provider"],"requirements":["Use the selected FHIR R4 and document interfaces.","Retain source versions and distinguish unavailable from empty results."]}
```

The complete [PA metadata](../examples/pa-profile.json) uses this same format.
Deployment configuration supplies addresses, credentials, and delegated scopes;
these are not portable Profile definitions. Tests SHALL exercise actual access,
limits, failures, and expected results. Relevant actions are recorded in the
[Activity Record](../activity-record/index.md).
