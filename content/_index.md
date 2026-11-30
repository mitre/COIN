---
title: Introduction
weight: 0
---

# Conversational Interoperability (COIN)

Conversational Interoperability (COIN) is an approach to healthcare
interoperability that helps people and organizations exchange and interpret
information and coordinate workflows. Agents can act on their behalf to
clarify information needs, retrieve relevant records, explain requirements, and
prepare information for use in a task.

A participant is the accountable person or organization taking part in an
exchange. An agent is software that carries out tasks on behalf of a participant
under that participant's authority. Agents commonly combine large language
models for interpreting information and selecting next steps with tools for
retrieving data and carrying out actions. Participants can also use other
software and human staff. The exchange rules apply regardless of how the work
is performed.

Participants use conversations to establish what information is needed, resolve
differences in how it is represented or understood, and exchange it in a form
the recipient can use. A conversation can combine natural-language questions
and explanations with structured data, formal queries, and documents.

This approach aims to reduce repeated manual work and the effort needed to build
and maintain custom integrations, helping organizations adapt more readily as
systems, requirements, and workflows change.

The proposed specification builds on existing standards, APIs, and data sources.
It defines shared expectations for interactions, behavior, and outputs. It aims
to support flexible conversations with the predictability, transparency, and
accountability needed for safe and reliable healthcare interoperability.

## How a conversation develops

Participants establish who is involved, the subject and purpose of the work,
and the authority under which they act. They agree on the rules for the
exchange, including their responsibilities and how to handle unresolved work.

A conversation can begin with a question about available information, a request
to explain a discrepancy, or information that a participant offers because it
is relevant to the task. Either participant can ask questions, supply supported
answers, or seek clarification. What they learn guides what to retrieve,
explain, or ask next.

For example, a primary care practice receives a patient's hospital discharge
records. A medication on the practice's existing list is missing from the
discharge list. The practice's agent asks the hospital's agent to explain the
difference.

```mermaid
sequenceDiagram
    accTitle: Clarifying a medication change after a hospital stay
    accDescr: A primary care practice's agent asks whether a medication was stopped during a patient's hospital stay. The hospital's agent confirms that it was and supplies the note documenting the change. The practice then asks whether a replacement was prescribed. The hospital confirms that it was and supplies the prescription details and discharge instructions.
    participant P as Practice's agent
    participant H as Hospital's agent
    P->>H: Was this medication stopped during the hospital stay?
    H-->>P: Yes. Here is the note documenting the change.
    P->>H: Was a replacement prescribed?
    H-->>P: Yes. Here are the prescription details and discharge instructions.
```

The explanation and its sources support the practice's review of the medication
list. Each answer can resolve one question and reveal another, while keeping the
information tied to the record from which it came.

Other tasks begin with evaluation requirements. For example, a provider can
obtain the applicable requirements before preparing information for prior
authorization, then ask questions about their meaning or the evidence needed.
Requirements supplied upfront and questions that develop during the work can
combine in the same conversation.

## What participants can rely on

The specification establishes responsibilities for information exchange and for
the work that remains unfinished:

| Responsibility | What it provides |
| --- | --- |
| Answer accepted requests | The recipient supplies the requested information or explains why it cannot. A partial answer leaves the remaining work visible. |
| Identify support and limitations | Answers retain their sources and checked scope. Missing information and uncertainty remain explicit. |
| Account for delivery and continuing work | Participants acknowledge accepted messages and identify who owns outstanding work and what happens next. |
| Correct consequential errors | Earlier content remains inspectable, and affected recipients are notified so they can reconsider their use of it. |

These responsibilities make the exchange and its limitations reviewable. A
delivered answer can still need interpretation or further review. The surrounding
workflow determines how results are used and who may take action. Preparing
evidence, reviewing it, and recording an authorized decision are separate steps.

## Specification

The specification connects common exchange rules to reusable workflow directions
and supporting information. This developing revision uses the version identifier
`{{% param "specVersion" %}}`.

### Exchange Protocol

The [Exchange Protocol](exchange-protocol/index.md) defines how participants ask
questions, supply information, correct earlier content, report progress, and
acknowledge delivery. It supports readable questions and explanations alongside
structured data, formal queries, and documents. These common responsibilities
apply across workflows and are broadly applicable to information exchange.

A conversation agreement records the rules participants will follow. A confirmed
conversation context identifies the actual participants, their roles, the subject
and purpose, and the agreement that applies. Messages carry the exchange under
those shared rules.

### Profiles

A [Profile](profile/index.md) builds on the Exchange Protocol to establish the
rules for a particular use case. It defines participant responsibilities,
required information and Capabilities, the use of data sources and interfaces,
outputs, and the conditions for review, decisions, handoff, and completion.
These directions connect individual exchanges to the work they support.

For example, the [Prior Authorization](prior-authorization/index.md) Profile
applies the common protocol to preparing evidence, resolving documentation
questions, reporting submissions and decisions, and coordinating review.
Organizations using that Profile can follow the same workflow expectations
while providing their own systems, services, and authorized data connections.

Different use cases can define their own Profiles while sharing the underlying
Exchange Protocol. Implementers can reuse the common exchange support and add
the workflow rules and integrations each Profile requires. A Profile preserves
the protocol's responsibilities as it adds these more specific requirements.

### Capabilities

A [Capability](capability/index.md) describes an ability an implementation
provides for a role, such as retrieving authorized clinical records or submitting
information through a designated service. A Profile identifies the Capabilities
its workflow needs. Each deployment supplies the actual connections and verifies
access for the task.

### Requirements, evidence, and findings

[Requirements Exchange](requirements/index.md) describes how participants obtain
applicable evaluation requirements and clarify their meaning. A Profile can
select [Criteria](criteria/index.md) or another agreed representation. Criteria
combines readable statements with explicit logical relationships, so evidence
and questions can refer to the particular requirement being assessed.

[Evidence and Findings](evidence/index.md) connects the available information to
its sources and to assessments of what it supports. Findings identify their
basis and limitations, including supporting and conflicting information. The
shared examplitis tutorial follows requirements through evidence preparation,
questions, and a recipient's own assessment.

### Activity Records

An [Activity Record](activity-record/index.md) documents the exchanges a participant
takes part in, including sent and received messages and their delivery attempts.
It links the information exchanged to explanations, supporting references, and
limitations encountered. Together with the evidence itself, these records let
authorized reviewers inspect what was communicated and the basis for it.

## Reading the specification

Each topic begins with explanation and examples before its technical reference.
The pages connect the same concepts at different levels of detail:

| Reading goal | Where to continue |
| --- | --- |
| Understand an exchange and its responsibilities | The [Exchange Protocol](exchange-protocol/index.md) continues the hospital discharge conversation; [Profiles](profile/index.md) explains how workflow rules build on it. |
| Find the base specification's requirements | The [Requirements Index](requirements-index/index.md) lists labeled requirements by topic, with summaries, applicability, and links to the full definitions. |
| Follow a healthcare workflow | [Prior Authorization](prior-authorization/index.md#a-prior-authorization-workflow) connects requirements, evidence, questions, review, and authorized submission or decision reporting. |
| Implement a first exchange | The [Implementer Guide](implementer-guide/index.md) follows setup, an answer, and verification; the [HTTP/JSON Binding](http-binding/index.md) shows how the same messages travel between services. |
| Use the exact representations | [Data Conventions](conventions/index.md) defines identifiers, revisions, time, and content rules; [Schemas and Examples](schemas/index.md) supplies schemas and downloadable worked exchanges. |
| Assess behavior, access, and oversight | [Conformance](conformance/index.md) explains conformance evidence, [Security and Privacy](security/index.md) defines information boundaries, and [Assurance and Referees](assurance/index.md) describes optional observation and explicitly authorized enforcement. |

## Copyright and trademarks

©2026 The MITRE Corporation. ALL RIGHTS RESERVED. Approved for Public Release; Distribution Unlimited. Public Release Case Number 26-2020

Third-party standards and terminology are subject to their respective copyright
and licensing terms. [HL7® and FHIR®](https://hl7.org/fhir/R5/license.html) are
registered trademarks of Health Level Seven International.
[SNOMED CT®](https://www.snomed.org/get-snomed) is copyright SNOMED International.
References do not imply endorsement.
