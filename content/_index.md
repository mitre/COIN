---
title: Introduction
weight: 0
nav_top: true
---

# Introduction

COIN enables accountable information exchange between people, organizations, and
software. Participants can disclose requirements, ask questions, volunteer
evidence, evaluate information, and coordinate unfinished work while keeping
authority, sources, limitations, and responsibility explicit.

**Unified working draft: `unified-draft-4`, 15 November 2026.** This revision
consolidates the published COIN draft with Baseline v0.80 and PA v0.73. It is a
proposal for review, not a published implementation-conformance claim.

The [Implementer Guide](implementer-guide/index.md) supplies terminology and a
minimal implementation sequence. [Specification Status](status/index.md) states
the remaining standardization gates; [Security and Privacy](security/index.md)
and [Assurance and Referees](assurance/index.md) address trust boundaries.

## Start here

- [Base Specification](base/index.md): the domain-neutral exchange contract.
- [Prior Authorization Specification](prior-authorization/index.md): PA preparation,
  submission, decision reporting, and review responsibilities.
- [HTTP/JSON Binding](http-binding/index.md): concrete message delivery and discovery.
- [Test Scenarios and Vectors](test-scenarios/index.md): portable positive and negative
  cases, their scope, and the distinction between checker tests and endpoint tests.

## One exchange model

The same five item functions support upfront requirements disclosure, evolving
questions, unsolicited information, corrections, progress, and acknowledgments.
Disclosure and Inquiry are exchange patterns that can be combined within one
workflow. A Profile does not select an exclusive protocol mode.

An ordinary exchange can use only the Base and an agreed binding. A Profile adds
workflow-specific duties and required capabilities. Requirements representations,
evidence, and assessments are artifacts carried or referenced by messages; they
are not additional message functions.

```mermaid
flowchart TD
  B[Base: exchange meanings and obligations] --> H[Bindings: concrete interfaces]
  B --> P[Profiles: workflow and role requirements]
  B --> A[Shared artifacts and content]
  P --> PA[Prior authorization]
  H --> E[Independent endpoints]
  A --> E
  PA --> E
  E --> R[Authorized conversation and activity evidence]
  R --> C[Conformance review and optional assurance]
```

## Read the contract in layers

| Layer | Responsibility |
| --- | --- |
| Base | Authority, item meanings, delivery, obligations, corrections, lifecycle, and audit. |
| Shared components | Profiles, Capabilities, requirements, findings, content, and activity records. Their requirements apply when the component is used. |
| Profile | Specific tasks, role assignments, sources, clocks, permitted actions, and output/review requirements. |
| Binding | Exact formats, transport, reference resolution, retries, retention, and evidence of acceptance. |

Capabilities describe supported and usable behavior; they do not grant permission.
An accepted receipt does not prove that an answer is correct. A satisfied
criterion does not itself create a business decision. An accurate audit record
supports review without certifying fairness or the absence of unrecorded conduct.

## Status and provenance

The [migration notes](migration/index.md) explain the consolidation decisions,
source revisions, legacy-test dispositions, and implementation limits. Historical
acid tests and outcomes remain in the research repository under their original
versions. The PA sandbox supplies integration systems and consumes a fixed copy
of the new test package; its existing agents remain implementation placeholders.

The current package includes schemas, examples, semantic artifact checks, and
synthetic trace vectors. Passing those checks does not demonstrate physical
restart durability, authorized access, clinical accuracy, or operational benefit.
See [Conformance Requirements](conformance/index.md).

## Copyright and trademarks

©2026 The MITRE Corporation. ALL RIGHTS RESERVED. Approved for Public Release; Distribution Unlimited. Public Release Case Number 26-2020

Third-party standards and terminology are subject to their respective copyright
and licensing terms. [HL7® and FHIR®](https://hl7.org/fhir/R5/license.html) are
registered trademarks of Health Level Seven International.
[SNOMED CT®](https://www.snomed.org/get-snomed) is copyright SNOMED International.
References do not imply endorsement.
