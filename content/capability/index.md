---
title: Capabilities
weight: 40
category: Specification
---

# Capabilities

A Capability describes an ability an implementation provides for a participant's
role. Examples include retrieving clinical records, finding applicable
requirements, or submitting information through a designated service. Its
definition identifies what the ability covers and the conditions for using it.

A [Profile](../profile/index.md) specifies the Capabilities its workflow needs.
Implementers use those definitions to supply the required tools, services, and
data connections. Participants use declarations of support to establish whether
their implementations can perform the proposed work.

## From a Profile to a working connection

In the [examplitis example](../evidence/index.md#from-requirements-to-findings), the
provider needs to retrieve a clinical note before assessing what it supports.
A Profile can express that need as a clinical-record reading Capability, including
the sources, patient scope, and information formats the implementation must handle.

Different organizations can provide the same ability through different record
systems. The Profile establishes the shared expectation; each deployment supplies
its server addresses, credentials, and authorized connections. Capabilities remain
technology-neutral unless the Profile selects a particular interface or format.

The definition also gives the ability an identifier. An implementation can
advertise that identifier through the binding's
[discovery interface](../http-binding/index.md#discovery), while the selected
Profile supplies the definition against which its support is understood.

## Using a capability for a task

Before relying on a declared capability, participants need to establish what is
actually available for the task. Four questions help distinguish the relevant
facts:

| Question | In the clinical-note example |
| --- | --- |
| Does the implementation support this ability? | It implements the record-reading behavior and formats required by the Profile. |
| Is the source connected? | This deployment has a configured connection to the record service containing the note. |
| Is this use authorized? | The acting participant has permission to retrieve the relevant patient's information for the task's purpose. |
| What did the operation return? | The read returned the identified note and revision, with its source and scope. |

An implementation can establish these facts through configuration, authorization
checks, and the results of actual operations. Advertising record-reading support
does not establish permission to read every patient's chart, and a successful
connection does not establish that a particular note was retrieved.

Once retrieved, the note becomes evidence for the assessment. Its source, revision,
and checked scope remain attached to the result. The
[Activity Record](../activity-record/index.md#retrieve-the-note) records the read
and its outcome so a reviewer can inspect what actually happened.

## When information cannot be retrieved

The workflow needs to know why information is missing before choosing its next
step. These outcomes have different meanings:

| Observed result | What it establishes |
| --- | --- |
| A completed search returns no matches. | No matching records were returned within that search's actual scope and limits. |
| Access is denied or the service fails. | The attempted retrieval did not provide the information. The records may still exist. |
| Only part of the requested scope was retrieved. | The available result covers that part; the remaining scope is still unverified. |

If the note in the examplitis example cannot be retrieved, the participant reports
the access or retrieval problem. That failure cannot establish that the patient
does not have examplitis or that inhaler treatment is suitable. The Profile
determines whether to retry, use another authorized source, continue with partial
results, stop, or seek review.

The same care applies to successful operations. Reading an index of documents
does not establish that their contents were reviewed. A search covering one
record system or time period does not establish that no relevant information
exists elsewhere.

## Example

This definition describes a clinical-record reading Capability for the provider
role. It could be included in a Profile's `capabilities` list:

```json
{
  "id": "clinical-record-read",
  "description": "Read authorized clinical records and source documents.",
  "scope": "The established patient and episode under this Profile.",
  "roles": ["provider"],
  "requirements": [
    "Use the selected FHIR R4 and document interfaces.",
    "Retain source versions and distinguish unavailable from empty results."
  ]
}
```

The interface selection belongs to this example. Another Profile can specify a
different interface while using the same principles for source identity, scope,
authorization, and incomplete results. The definition contains no deployment
address or credential.

## Technical reference

The following sections define [capability definitions and availability](#definitions-and-availability),
[data access](#data-access), and [verification](#verification). The
[common structures schema](../schemas/common.schema.json) defines the JSON shape
used within [Profile metadata](../profile/index.md#metadata).

### Definitions and availability

{{< requirement "coin-capability" >}} A Capability definition SHALL contain the
following required fields. Its optional `requirements` field states additional
constraints. The enclosing Profile fixes its version.

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | Yes | Identifier of the Capability within the Profile. |
| `description` | Yes | Readable description of the ability provided. |
| `scope` | Yes | The work or data access covered by the definition. |
| `roles` | Yes | Roles for which the ability is required. |
| `requirements` | No | Additional constraints on providing or using the ability. |

Requirements SHALL identify relevant representations, versions, sources,
authorization conditions, expected results, and failure or partial-result
behavior. Capabilities are technology-neutral unless a Profile explicitly selects
an interface. Deployment configuration supplies addresses, credentials, and
delegated scopes; these are not portable Profile definitions.

Implementations SHALL publish supported capabilities through the binding and
establish actual availability and authorization for the task before dependent
processing. Distinguish support in principle, configured access, permitted scope,
and successful use. A declaration is not proof of access or a permission grant.
An unavailable required capability triggers the Profile's partial-result,
recovery, stopping, or review rules; it does not create a negative domain finding.

The [conversation agreement](../exchange-protocol/index.md#coin-context) can also
select additional Capabilities separately from a Profile. The binding identifies
those selections with `capability-version` references.

### Data access

A data-access guarantee identifies sources, subjects or populations, period,
query limits, and retention or retrieval boundaries. Returned information SHALL
retain source identity, versions, actual coverage, and access limitations. A
successful empty search differs from restricted, failed, or unfinished retrieval.
Access to an index is not review of every underlying record. A counterpart's
citation does not grant access to its private sources.

### Verification

Tests SHALL exercise actual access, limits, failures, and expected results.
Relevant actions are recorded in the [Activity Record](../activity-record/index.md).
Verification includes whether the implementation reports the observed outcome
and scope accurately, so downstream work can distinguish unavailable information
from a substantive finding.
