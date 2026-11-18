---
title: Conformance Requirements
weight: 90
category: Conformance
---

# Conformance Requirements

Conformance claims identify the Base, binding, Profiles/classes, supported
capabilities, implementation/model/rule configuration, test package revision,
observed evidence, and limitations. Schema validity, endpoint agreement, an
approval screen, and a model's self-reported success are insufficient alone.

## Requirement identifiers and evidence

Each visible **Requirement #coin-...** label identifies associated behavioral
obligations and links directly to that statement. PA labels use `#coin-pa-...`.
These are stable citation identifiers rather than message types or section numbers.
A finding cites the label and quotes the sentence it checks.
The [requirement registry](../conformance/requirements.json) records the canonical
identifier, exact fragment URL, prior label, normative source, and checker coverage.
For example, the document fragment `#coin-corrections` corresponds to identifier
`coin-corrections` in JSON test and assurance records; the `#` is the URL fragment
delimiter. Earlier labels remain identifiable in archived revisions and the
registry's `legacy_ids`; current findings use the canonical identifier. A registered requirement without an
executed test is not passed by default. Tests distinguish:

| Result | Meaning |
| --- | --- |
| `pass` | The stated narrow check has supporting observed evidence. |
| `fail` | Observed evidence contradicts the stated requirement. |
| `not-exercised` | No observed trigger activates the check. |
| `unresolved` | Required evidence, scope, timing, or substantive review is missing. |

{{< requirement "coin-conformance-evidence" >}} Findings SHALL identify exact messages/items/events, requirement,
observed behavior, and scope. A test distinguishes a real received correction
from evaluator-only truth, actual source reads from an asserted search, and
accepted handoff from a proposed owner. It SHALL NOT manufacture evidence or
grade a correct final outcome as proof that intervening duties were fulfilled.

## Layers of validation

| Layer | What it can establish | What it cannot establish alone |
| --- | --- | --- |
| Schema and artifact validation | Shapes, exact fields, IDs, references, logic and declared representation consistency. | Faithful policy interpretation or evidence truth. |
| Synthetic trace vectors | The supplied checker distinguishes specified observable counterexamples from controls. | That a production endpoint actually stores or performs those events. |
| Instrumented endpoint tests | Actual delivery, duplicate handling, crash/restart recovery, and independent state compatibility under tested conditions. | All deployment failures or clinical correctness. |
| Source-grounded review | Supported findings, material uncertainty, evidence adequacy, justified follow-up. | Complete private-policy application without authorized access. |
| Workflow studies | Outcomes, workload, delays, cost and interruptions under a declared design. | General operational benefit from an unreviewed synthetic demonstration. |

Independent implementations may share schemas, specifications, and vectors.
An interoperability claim SHALL exercise both directions without sharing the
semantic state implementation or deriving both sides' state from one coordinator.
Source-grounded review and clinical/operational adjudication remain separate from
mechanical checking. Model-as-judge conclusions retain their advisory status.

## Package and current boundary

The package contains schemas, examples, Criteria validation, a bounded trace
checker, portable vectors, and a legacy migration inventory. The checker reports
only its supported rules; it is not a complete Base or PA validator. Portable counterexamples are synthetic observation mutations. The additional
`conformance/acid/` harness runs actual loopback HTTP, separate durable stores,
receiver crash/restart, paginated audit, restricted synthetic SQL, and a bounded
referee. Both roles use the same reference transport implementation; these runs
do not establish independent-vendor interoperability. Test-control endpoints and
synthetic credentials are never production COIN interfaces. Known omissions and
remaining deployment probes are stated with the evidence.

Profiles add role-appropriate tests for source access, requirements selection,
representation mapping, preparation, decisions, review, and incomplete work.
PA scenarios consume a fixed package revision from the sandbox. Existing agents
are placeholders, so their runtime conformance is not established by this draft.

Historical studies and grades are retained with their original version and
scope. A legacy failure may identify an endpoint defect, fixture defect, binding
assumption, or specification ambiguity; it is not a mandate to preserve a bad
assertion. See [Migration Notes](../migration/index.md).
