---
title: Conformance
weight: 120
category: Implementation
---

# Conformance

Conformance means following the COIN requirements that apply to an
implementation's supported functions and selected versions. Assessing conformance
means checking observable behavior against those requirements and retaining the
evidence for each conclusion.

The [Requirements Index](../requirements-index/index.md) collects the base
specification's labeled requirements, with summaries,
applicability, and links to their full definitions. Use it to identify the rules
relevant to a conformance claim.

These are requirements for how an exchange works. Clinical or other criteria
used to evaluate a case are described separately through
[Requirements Exchange](../requirements/index.md) and [Criteria](../criteria/index.md).
For example, a provider can correctly report that evidence is unavailable while
leaving a clinical criterion unresolved.

## What a conformance claim covers

A useful claim says what was implemented, under which specification and Profile
versions, how it was checked, and what the evidence supports. That scope lets a
decision maker understand the result and an implementer reproduce the check.

For the [examplitis exchange](../implementer-guide/index.md#build-the-first-exchange),
different checks answer different questions:

| Question | Evidence needed |
| --- | --- |
| Are the messages represented correctly? | Validation against the selected schemas, plus reference and artifact checks. |
| Did the provider accept the request and answer it? | Retained acceptance and processing events, the linked answer, and delivery evidence. |
| Does the note support the reported finding? | Authorized access to the note, the exact criterion, the assessment, and an appropriate review of their relationship. |
| Did the exchange produce a formal authorization decision? | A recorded transaction from the authorized decision process and evidence of the required review and reporting. |

The teaching exchange supplies example messages for the first checks. It records
no formal authorization decision. A production claim also needs observations
from the implementation being assessed, including relevant failure and recovery
behavior.

## Checking an answer

In the example, the payer asks for the existing note supporting
`treatment-unsuitable`. The provider accepts the request, supplies the note with
its source and reviewed scope, and receives a receipt from the payer.

The rule in [#coin-answers](../exchange-protocol/index.md#coin-answers)
identifies two ways to end the duty:

> Acceptance creates the supplier's answer duty. That duty ends only when the supplier
> delivers a linked `complete` or `unavailable` [SUPPLY] item to the requester, or
> accepts the requester's retraction of that [REQUEST] item.

This example exercises the answer path.

### Identify the exact request and answer

Start with the accepted supporting-note [REQUEST] item. Check that the answer's
`answers` reference identifies that request item, that the provider is the
request's Supplier, and that the payer is its Requester in the same conversation.
Then check the evidence of delivery, including the receipt's message identity
and digest.

The [downloadable exchange](../examples/evidence-exchange.json) makes these
relationships inspectable. The request is at `#/messages/2/items/0`, its answer
at `#/messages/4/items/0`, and the answer's receipt at `#/messages/5/items/0`.
These are locations within the example bundle. The actual item references use
the full message and item identifiers.

### State what the check establishes

A checker can verify those relationships in the fixture. Its result concerns
the supplied example's representation and references. To establish that an
endpoint performed the behavior, exercise the endpoint and retain the actual
acceptance, processing, and delivery records.

The check also has a substantive boundary. A structurally linked answer does not
prove that it contains the requested information. Review the answer against the
request's scope. In this case, supplying the existing note can complete the
request even though previous treatment outcome remains unresolved. The request
did not ask for a new treatment-history search.

### Record a narrow conclusion

A conformance finding identifies the requirement, exact evidence, observed behavior,
and limitations. A successful check of the answer's references
does not establish clinical accuracy, the outcome of another request, or the
correctness of a later business decision. The
[validation layers](#layers-of-validation) distinguish the additional evidence
needed for those claims.

## When the evidence is incomplete

Missing evidence changes what an evaluator can conclude. It does not justify
filling in unobserved events.

| Situation | Appropriate conclusion |
| --- | --- |
| A test observes an accepted request, its sufficient linked answer, and confirmed delivery. | The evidence can support that scoped check of the answer duty. |
| Only the request and its receipt are available. | The answer's delivery remains unresolved unless further authorized evidence establishes it. |
| The supplier accepts the requester's [AMEND] retraction of the request. | The answer duty ends through withdrawal. This does not establish that an answer was delivered or end other commitments. |
| A test never triggers a correction. | The correction behavior was not exercised by that test. |
| A test records a retrieval failure followed by a claim that no records exist. | The evidence can support a failure of the rule against treating failed retrieval as an empty result. |
| A final inability answer identifies the missing scope and leaves no promised follow-up. | The answer duty can be discharged while the information need remains unmet. |

The [unavailable-evidence variation](../implementer-guide/index.md#the-supporting-evidence-cannot-be-retrieved)
illustrates the last distinction. Its clinical information gap is not, by itself,
a protocol failure. The example that corrects the source date illustrates a
different check. Each sender corrects its own affected reports and accounts for delivery
and reconsideration. An evaluator's knowledge of the correct date alone cannot
establish that either participant received or acted on that correction.

An optional [referee](../assurance/index.md) can report checks within its
authorized observation scope. Its findings are subject to the same need for
evidence and limitations. Its authority to take an action is a separate question.

## Technical reference

The following sections define the scope of claims, requirement citations,
assessment results, validation layers, and Profile-specific checks.

### Scope of a claim

Conformance claims identify the Exchange Protocol and binding revisions, selected
Profiles/classes, supported capabilities, implementation and any model or rule
configuration, evaluation methods, observed evidence, and limitations.
Schema validity, endpoint agreement, an
approval screen, and a model's self-reported success are insufficient alone.

### Requirement identifiers and evidence

Each visible `Requirement #coin-...` label links to the start of its associated
behavioral obligations. A label can cover several paragraphs, lists, or tables,
as described in the [Exchange Protocol conventions](../exchange-protocol/index.md#conventions).
These are stable citation identifiers rather than item types or section numbers.

Profiles assign identifiers to their own requirements. For example, the
[Prior Authorization Profile](../prior-authorization/index.md) uses labels such
as [#coin-pa-scope](../prior-authorization/index.md#coin-pa-scope).

A finding cites the relevant requirement identifier.
For example, the document fragment `#coin-corrections` corresponds to identifier
`coin-corrections` in JSON test and assurance records; the `#` is the URL fragment
delimiter. A requirement without an executed test is not passed by default.
Tests distinguish:

| Result | Meaning |
| --- | --- |
| `pass` | The stated narrow check has supporting observed evidence. |
| `fail` | Observed evidence contradicts the stated requirement. |
| `not-exercised` | No observed trigger activates the check. |
| `unresolved` | Required evidence, scope, timing, or substantive review is missing. |

These labels describe test results. An [assurance report](../assurance/index.md#findings-and-actions)
uses its own result vocabulary, including `pending` for an observation period
still running and `indeterminate` for insufficient evidence or meaning. A
report uses the labels defined for its representation.

{{< requirement "coin-conformance-evidence" >}} Findings SHALL identify exact messages/items/events, requirement,
observed behavior, and scope.

A test distinguishes a real received correction
from evaluator-only truth, actual source reads from an asserted search, and
accepted handoff from a proposed owner. It SHALL NOT manufacture evidence or
grade a correct final outcome as proof that intervening duties were fulfilled.

### Layers of validation

Schema validation establishes structural constraints. Reference resolution,
artifact logic, source review, and observed endpoint behavior require their own
checks. The layers below identify what each kind of evidence can support.

| Layer | What it can establish | What it cannot establish alone |
| --- | --- | --- |
| Schema and artifact validation | Shapes, exact fields, IDs, references, logic and declared representation consistency. | Faithful policy interpretation or evidence truth. |
| Synthetic traces | A checker distinguishes specified observable counterexamples from controls. | That a production endpoint actually stores or performs those events. |
| Instrumented endpoint tests | Actual delivery, duplicate handling, crash/restart recovery, and independent state compatibility under tested conditions. | All deployment failures or clinical correctness. |
| Source-grounded review | Supported findings, material uncertainty, evidence adequacy, justified follow-up. | Complete private-policy application without authorized access. |
| Workflow studies | Outcomes, workload, delays, cost and interruptions under a declared design. | General operational benefit from an unreviewed synthetic demonstration. |

Independent implementations may share schemas, specifications, and vectors.
An interoperability claim SHALL exercise both directions without sharing the
semantic state implementation or deriving both sides' state from one coordinator.
Source-grounded review and clinical/operational adjudication remain separate from
mechanical checking. Review by a large language model remains advisory.

### Profile-specific assessment

Profiles add role-appropriate tests for source access, requirements selection,
representation mapping, preparation, decisions, review, and incomplete work.

For example, the [Prior Authorization classes](../prior-authorization/index.md#roles-and-conformance-scope)
have different responsibilities:

| Supported class | Examples of behavior to exercise |
| --- | --- |
| `pa.prepare` | Scoped requirements selection, authorized source reads, findings and gaps, agreed output, and accountable handoff or inability. |
| `pa.decisions` | Reports tied to actual authorized transactions, issue dispositions, correction effects, required review, and delivery. |
| `pa.review` | Explicit acceptance of delegated scope, current access and authority, ownership, checkpoints, results, and limitations. |

A claim identifies the classes exercised and the relevant common requirements.
Successful preparation does not establish decision-service or review-service
conformance. The [Implementer Guide](../implementer-guide/index.md#verify-the-supported-scope)
connects a first exchange to these broader verification needs.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[AMEND]: ../exchange-protocol/index.md#item-type-amend
