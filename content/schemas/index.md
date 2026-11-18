---
title: Schemas and Examples
weight: 110
category: Conformance
---

# Schemas and Examples

These JSON Schemas use Draft 2020-12. They constrain the `unified-draft-4`
HTTP/JSON binding and common artifacts. Validators SHALL also apply the semantic
rules for references, authority, versions, source fidelity, and obligations.

## Schemas

- [Messages and item functions](../schemas/message.schema.json)
- [Common references, sources, Content, attachments, and queries](../schemas/common.schema.json)
- [Criteria](../schemas/criteria.schema.json)
- [Findings, evidence, requirements, and workflow artifacts](../schemas/artifact.schema.json)
- [Profile metadata](../schemas/profile.schema.json)
- [Discovery and delivery wrappers](../schemas/http.schema.json)
- [Instrumented observations for conformance](../schemas/trace.schema.json)

## Exchange and content examples

- [Mixed request, partial answer, question, receipts, and waiting status](../examples/mixed-exchange.json)
- [Formal query with typed parameters](../examples/formal-query.json)
- [Synthetic domain priority and inherited timing without per-message due dates](../examples/domain-priority.json)
- [Base64 file and descriptive metadata](../examples/attachment.json)
- [Authorized audit with a fixed checkpoint, retained bytes, and explicit history gaps](../examples/audit-exchange.json)
- [Scoped assurance report with evidence and limitations](../examples/assurance-report.json)
- [Referee agreement with explicit powers, versions, access, and fallback](../examples/assurance-agreement.json)
- [Requirements, evidence, and an assessment](../examples/artifacts.json)
- [Activity Record](../examples/activity-record.json)
- [PA Profile](../examples/pa-profile.json)
- [Discovery manifest](../examples/manifest.json)

## Requirements examples

These are representation migrations of the earlier published teaching examples.
Their unchanged statements, expressions, and terminology restrictions are checked
against the pinned source copies. They are not verified clinical policies.

- [Bariatric surgery](../criteria/examples/bariatric-surgery.json)
- [Clinical trial matching](../criteria/examples/clinical-trial-matching.json)
- [Home monitor training](../criteria/examples/home-monitor-training.json)
- [Multiple myeloma](../criteria/examples/multiple-myeloma.json)
- [Specialist referral](../criteria/examples/specialist-referral.json)

## Machine-readable conformance material

- [Requirement registry and coverage](../conformance/requirements.json)
- [Portable vectors](../conformance/vectors.json)
- [Legacy test migration inventory](../conformance/legacy-tests.json)

The repository's `conformance/` directory contains the checker, test dependencies,
and tests of the checker. A passing self-test describes the supplied package,
not conformance of a separately implemented endpoint.
