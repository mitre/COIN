---
title: Profiles
weight: 20
category: Specification
---

# Profiles

A Profile is a reusable specification for using COIN in a particular workflow.
It describes who participates, what each participant does, which information is
needed, and how the work proceeds through review, handoff, and completion.

The [Exchange Protocol](../exchange-protocol/index.md) supplies common rules for
asking questions, supplying information, handling corrections, and accounting for
unfinished work. A Profile builds on those rules to establish the expectations
for a use case while preserving the protocol's meanings. The [Prior Authorization](../prior-authorization/index.md) Profile,
for example, applies them to preparing evidence and reporting authorization
transactions and decisions.

Different use cases can share the exchange protocol while defining their own
workflow rules. Organizations using the same Profile can implement its roles
with different systems and data connections while following common expectations
for their exchanges and outputs.

## What a Profile defines

A Profile connects the purpose of a workflow to the responsibilities of its
participants. It explains how exchanges contribute to the task, what work occurs
between exchanges, and how participants determine what should happen next.

| Workflow question | What the Profile defines |
| --- | --- |
| Who does the work? | Participant roles, their responsibilities, and the actions each role may perform. |
| What information is needed? | The task's context, required abilities and data access, and supported information formats and interfaces. |
| How does the work proceed? | Exchanges, outputs, timing expectations, and conditions for continuing, stopping, or handing off work. |
| Who reviews or decides? | Review conditions, authorized decisions, and the evidence of submission or acceptance when the workflow includes them. |
| What remains visible? | Sources, findings, incomplete work, and records needed to inspect the work under the applicable access and retention rules. |

The Profile can require applicable evaluation requirements to be supplied upfront,
allow questions to guide information gathering, or combine those approaches.
Participants can also supply relevant information without waiting for a request.
The workflow determines when those exchanges are useful and how their results
are used.

People use the Profile to implement and operate the workflow. Agents can use the
same published directions, together with their assigned role and task context,
to guide their work. An implementation supplies the tools, data connections, and
controls needed to carry out those directions.

## Reuse across organizations and tasks

A Profile describes the shared workflow. Each participating organization supplies
an implementation of the roles it supports. Each conversation then establishes
the actual participants and the subject and purpose of their work.

For example, a Profile may require access to authorized clinical records without
naming a particular organization's record server. Its [Capabilities](../capability/index.md)
describe the required ability and its scope. The implementation provides the
connection and permissions. A conversation about a particular patient establishes
which information is relevant and authorized for that task.

The [conversation agreement](../exchange-protocol/index.md#conversation-agreement)
selects the Profile and other rules governing a type of exchange. The confirmed
[conversation context](../exchange-protocol/index.md#conversation-context) names
the organizations filling its roles and identifies the particular subject and
purpose. These choices apply the reusable workflow to the task at hand.

The same Profile can support many conversations. Different patients, participating
organizations, or service addresses do not by themselves require different
workflow rules. Applicable evaluation requirements can also differ when the
Profile supports that variation. The work retains the exact requirements and
versions used for each assessment.

## A Profile in use

Consider a provider preparing information for prior authorization of a requested
service. The provider and payer use the Prior Authorization Profile to establish
their responsibilities. The following sequence illustrates how a Profile connects
the common components to that work.

### Establish the task and roles

The participants select compatible versions, verify the required capabilities
and authority, and confirm the conversation context. For this task, the context
identifies the provider, payer, patient, coverage, and requested service. The
implementation connects the provider's authorized record sources and the payer's
requirements service.

### Obtain requirements and clarify their meaning

The provider asks which requirements apply. The payer supplies them with their
source, revision, and scope. The Profile identifies the representations that the
workflow supports, such as [Criteria](../criteria/index.md), and the
[Requirements Exchange](../requirements/index.md) rules govern selection and
clarification.

In the Criteria tutorial, one alternative requires a documented reason that a
treatment is unsuitable. If the meaning of that condition is unclear,
the provider can ask about the specific criterion before gathering more evidence.
The provider and payer retain their workflow roles even when the payer asks a
follow-up question and becomes the requester for that particular exchange.

### Prepare evidence and record findings

The provider retrieves authorized information and records what it supports against
the applicable requirements. [Evidence and Findings](../evidence/index.md)
connects those assessments to their sources. An [Activity Record](../activity-record/index.md)
preserves the messages actually exchanged, including clarification and reported
gaps, with justification and delivery evidence.

When information is missing or conflicting, the Profile's rules determine whether
work continues with partial results, seeks further information, or returns for
review. An unavailable source remains an evidence gap. It does not establish that
the patient fails a requirement.

### Review and hand off the result

The Profile specifies the required output, review conditions, and what counts as
an accepted handoff or formal submission. Completing evidence preparation does
not by itself submit an authorization request or establish a coverage decision.
Those actions require the appropriate authority and their own evidence of what
occurred.

This distinction also guides implementation. A service can support preparation
without implementing the separate decision-reporting or review functions. Its
declared conformance identifies the work it actually supports.

## Defining and implementing a Profile

Defining a Profile starts with the task's purpose, roles, and intended outputs.
The workflow description connects each participant's responsibilities to the
exchanges, review points, and conditions for completion. It also explains what
happens when an input is unavailable, a question remains unanswered, or information
changes after someone has relied on it.

Technical choices make those directions implementable. The Profile identifies
the protocol version, supported bindings, required Capabilities, context fields,
and output representations. It defines which actions need particular authority
and how implementations account for timing, access, retention, and review.

The published workflow document and its JSON metadata serve related purposes.
The document specifies the behavior to implement. The metadata identifies its
version, roles, capabilities, and supported bindings so implementations can
establish compatibility. An implementation then provides the services and data
connections for its supported roles and verifies their behavior against the
Profile's requirements.

## Technical reference

The following sections define the required [workflow description](#required-definition),
[metadata](#metadata), [selection and change rules](#selection-and-change), and
[conformance classes](#conformance-classes).

### Required definition

{{< requirement "coin-profile" >}} Each Profile SHALL publish a normative workflow
document and the required [metadata](#metadata). The document and metadata share
an immutable `profile-version`.

The workflow document SHALL define the following:

| Subject | Required definition |
| --- | --- |
| Roles | Participant roles and assignments. Assignments to actual participants are recorded in the confirmed conversation context. |
| Context | Required and optional context fields identifying the subject, episode or population, service or task, and relevant dates as applicable. Unrelated workflows SHALL NOT invent patient or submission identifiers. |
| Capabilities and interfaces | Required Capabilities and supported protocol bindings. |
| Outputs and decisions | Conditions for producing each output, authorized decisions, review conditions, and what counts as a formal external submission or acceptance when applicable. |
| Incomplete work | How incomplete work is handled. |
| Disclosure and records | Permitted disclosure, retention, and evidence of relevant events. |
| Timing and priority | Applicable clocks, timing-policy definitions and change authority, and any supported priority vocabulary and version, including code meanings, ordering, and defaults. |

Priority codes and their meanings are defined by the applicable domain. The
selected timing policy states response, progress, and escalation expectations,
how indefinite deferral is prevented, and the rule for permitted omission of
priority.

### Metadata

Profile metadata follows the [Profile schema](../schemas/profile.schema.json).
Required fields SHALL be present with the meanings below. The `document` field
identifies the normative workflow description for that Profile revision.

| Field | Required | Contents |
| --- | --- | --- |
| `id` | Yes | Stable URI identifying the Profile. |
| `profile-version` | Yes | Immutable revision shared by the metadata and workflow document. |
| `title` | Yes | Readable title of the Profile. |
| `exchange-protocol-version` | Yes | Compatible exchange protocol revision. |
| `roles` | Yes | Nonempty list of workflow role identifiers. |
| `capabilities` | Yes | List of Capability definitions; may be empty. |
| `bindings` | Yes | Nonempty list of exact binding references, each identifying `id` and `protocol-binding-version`. |
| `document` | Yes | URI of the normative workflow description. |
| `priority_systems` | No | Fixed domain vocabulary references. The domain specifications define their values. |
| `timing_policies` | No | Fixed timing-policy references. The conversation agreement selects the applicable policy and omission or default behavior. |

The [Prior Authorization Profile metadata](../examples/pa-profile.json) shows
these fields together, including definitions of preparation, decision-reporting,
and review capabilities. Its linked workflow document supplies the associated
behavioral requirements.

### Selection and change

Before dependent work, participants SHALL select compatible versions and establish
required capabilities and authorization. The selection is retained as connection
or conversation configuration; it need not be repeated in every item.

Address or organization changes do not by themselves change a Profile. Authority
and available access must be reevaluated, and changes to actual conversation
participants follow the protocol's [context confirmation rules](../exchange-protocol/index.md#use-changes-and-retention).
A changed Profile requires explicit agreement and review of affected work. It
does not silently replace prior obligations or clocks.

### Conformance classes

A Profile may define separable role or capability classes with explicit
prerequisites. A class identifies the functions an implementation supports so
its conformance claim can be evaluated for that scope.

For example, the [Prior Authorization Profile](../prior-authorization/index.md#roles-and-conformance-scope)
defines separate preparation, decision-reporting, and review classes, each with
its own responsibilities and prerequisites.
