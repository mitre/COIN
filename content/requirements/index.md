---
title: Requirements Exchange
weight: 45
category: Specification
---

# Requirements Exchange

When a task involves evaluating information, participants need to establish which
requirements apply, what they mean, and what evidence would address them.
The requirements might describe eligibility for a service, conditions for a
clinical trial, or inclusion in a quality measure.

Requirements can be supplied upfront to guide the work, or obtained as questions
establish what needs to be evaluated. Participants can then clarify particular
requirements and check proposed evidence as the conversation develops. These are
ordinary COIN exchanges with the same responsibilities for answers, incomplete
work, and corrections.

## Finding and using requirements

Consider the provider preparing a request for infusion therapy to treat fictional
examplitis in the [Criteria tutorial](../criteria/index.md#tutorial). Before retrieving the clinical
note used in the [evidence example](../evidence/index.md#from-requirements-to-findings),
the provider needs to know what the payer requires for the requested service.

### Identify what applies

The provider asks which requirements apply to examplitis infusion therapy under
the relevant plan and evaluation date. The payer identifies the applicable
requirements and supplies their source, revision, scope, and issuing authority.

For the tutorial, those requirements call for examplitis and either unsuccessful
previous inhaler treatment or a documented reason that inhaler treatment is
unsuitable. The provider checks that the response addresses the intended task before using
it to guide collection. A response covering one service or part of a policy does
not establish that all requirements in the broader workflow have been disclosed.

### Clarify the meaning when needed

If a requirement is unclear, the provider can ask about that specific statement.
For example, it could ask what the cited requirement means by a documented reason
that inhaler treatment is unsuitable. The answer identifies the requirement revision
being explained, the authority issuing the interpretation, and the cases in
which it can be relied on.

The clarification can guide what the provider looks for and how it interprets
what it finds. It explains the identified requirements rather than silently
substituting a new policy. Where the meaning is already clear, work can proceed
without an additional clarification exchange.

### Gather evidence and check what it supports

The provider uses the requirements to select relevant authorized records and
prepare an assessment. In the examplitis example, a note supports the diagnosis
and the unsuitable-treatment alternative, while the outcome of previous inhaler
treatment remains unresolved.

The provider can also ask the payer to assess proposed evidence against a
particular requirement. That check returns a preliminary assessment with its
basis and limitations. The [evidence exchange walkthrough](../evidence/index.md#exchanging-evidence-and-findings)
shows the payer inspecting the note and reporting its own finding. The Profile
determines how such findings are used in subsequent review and decisions.

Identifying requirements, clarifying them, and checking evidence can occur as
needed throughout the task. They need not be repeated for every criterion when
the required information is already available and applicable.

## When requirements cannot yet be identified

A payer may need the plan or evaluation date before selecting requirements.
The provider supplies the missing information or explains why it cannot. If the
payer cannot find applicable requirements within the requested scope, it reports
that limitation so the workflow can determine the next step.

The requirements response distinguishes three outcomes:

| Outcome | What the recipient learns | What happens next |
| --- | --- | --- |
| `matched` | Requirements were identified for the stated scope. | Check the source, revision, and limits, then use them to guide the work. |
| `needs-context` | Additional information is needed to identify applicable requirements. | Supply the identified information or explain why it cannot be provided. |
| `not-found` | Applicable requirements could not be found within the checked scope. | Review the explanation and follow the workflow's recovery or review rules. |

A `matched` result says that requirements were found. Whether the patient's
evidence satisfies those requirements is a separate assessment. Similarly,
`not-found` does not establish that no requirements exist or that the requested
service is approved.

## Representing requirements

A [Profile](../profile/index.md) identifies the requirements representations its
workflow supports and requires. They can include [Criteria](../criteria/index.md),
existing Clinical Quality Language (CQL) or questionnaire artifacts, scoped prose,
or another agreed representation. The Exchange Protocol does not prescribe a
universal policy language or require disclosure of private decision logic.

Criteria combines readable statements with explicit logical relationships and
identifiers for individual requirements. Other representations retain their own
meaning and interpretation rules.

The scoped requirements response and the rules it supplies have related roles.
The response says which requirements were identified for this request and under
whose authority. The represented policy or Criteria set contains the requirements
themselves and retains its own identity and revision. The same Criteria set can
therefore be used in different scoped responses and many patient assessments.

An [assessment](../evidence/index.md#findings-and-assessments) then records what
the evidence supports in a particular case. Keeping these references distinct
lets a reviewer follow a finding back to the rules actually used.

## Technical reference

The following sections define [exchange rules](#exchange-rules), the
[requirements response](#requirements-response), and
[sources and revisions](#sources-and-revisions). The
[HTTP/JSON binding](../http-binding/index.md#structured-request-operations) defines
the operation arguments; the [artifact schema](../schemas/artifact.schema.json)
defines the response structures.

### Exchange rules

{{< requirement "coin-requirements" >}} Scope and limitations of disclosed
requirements SHALL be explicit; a matched result does not establish that every
requirement in a broader workflow was disclosed.

Use a [REQUEST] item with `operation.name` set to `requirements`, followed by an ordinary
linked [SUPPLY] item. Clarification and preliminary evidence checks use operations
`clarify` and `check`, an exact `requirements_ref`, and `target_id` where applicable.
The readable request text states the question. Each question is interpretable
with its explicit references; an implicit private chat history is not required.

| Operation | Purpose | Result |
| --- | --- | --- |
| `requirements` | Identify requirements for the selected Profile and request context. | A scoped requirements response or an explanation of missing context or unavailable requirements. |
| `clarify` | Explain the referenced requirements and target. | An attributed interpretation with its authority, scope, and limits, including unresolved questions. |
| `check` | Assess proposed evidence against the referenced requirements and target. | A preliminary assessment using the common findings format. |

For example, the following [REQUEST] item asks for the hypothetical requirements
for examplitis infusion therapy. Its enclosing message supplies the sender,
recipient, and confirmed conversation context:

```json
{
  "item_id": "examplitis-infusion-requirements",
  "type": "REQUEST",
  "text": "Which requirements apply to infusion therapy for fictional examplitis under the tutorial plan on 2026-11-19?",
  "operation": {
    "name": "requirements",
    "arguments": {
      "profile": {
        "id": "{{% param "specBaseURL" %}}prior-authorization/",
        "profile-version": "{{% param "specVersion" %}}"
      },
      "context": {
        "service": "examplitis-infusion",
        "plan": "tutorial-plan",
        "evaluation_date": "2026-11-19"
      }
    }
  }
}
```

The request's `operation.arguments.context` contains requirements-selection
information. Its fields depend on the use case. It is separate from the message's
`context`, which is the URI of the confirmed conversation context. Changes that
affect the conversation's subject, purpose, or authority follow the protocol's
[context rules](../exchange-protocol/index.md#use-changes-and-retention).

In this binding, `requirements_ref` in `clarify` and `check` is a message/item
reference identifying the supplied requirements. The requirements artifact and
its represented policy retain their own identifiers and revisions. The binding
specifies the required target and evidence arguments.

A clarification explains the identified revision, not an unannounced new policy.
Changed requirements receive a new version and trigger affected-work review.
An evidence check uses the [common assessment format](../evidence/index.md#findings-and-assessments),
and does not create an authorization or permanently disqualify other evidence.

### Requirements response

A `requirements` artifact has the common `kind`, `id`, and `version` fields and
the following contents:

| Field | Required | Meaning |
| --- | --- | --- |
| `scope` | Yes | The service, policy question, or other evaluation scope addressed by this response. |
| `authority` | Yes | The authority issuing the response. |
| `outcome` | Yes | `matched`, `needs-context`, or `not-found`. |
| `context` | Conditional | The request context used to identify requirements. |
| `request_ref` | Conditional | Exact reference to the request the artifact addresses. |
| `sources` | For `matched` | Sources of the identified requirements. |
| `representation` | For `matched`; omitted for other outcomes | The requirements supplied as [Content](../evidence/index.md#content-and-attachments). |
| `explanation` | For `needs-context` and `not-found` | The gap or limitation preventing a matched response. |
| `needed_context` | For `needs-context` only | Nonempty list of entries containing `field`, a JSON Pointer within the request's selection context, and `reason`. |
| `expires_at` | No | Expiry of this scoped response when specified. |

The artifact retains `context`, an exact `request_ref`, or both.
For example, `field: /plan` identifies a missing plan value within the selection
context. It does not point into the message's context URI.

A `needs-context` result is a partial answer explaining the gap and may include a
linked clarification [REQUEST] item. A `not-found` result is an unavailable answer
explaining the limitation, not a claim that there are no requirements. Processing
failures follow the Exchange Protocol's recovery rules.

The artifact's outcome describes the result of requirements selection. The
surrounding [SUPPLY] item's `completeness` describes fulfillment of the request. These
outcomes do not replace answer completeness or create permission to switch
policy. A partial answer leaves the original answer duty open; a final unavailable
answer can discharge that duty while leaving the information need unmet.

### Sources and revisions

Requirements representations preserve their source and distinguish policy
version, artifact revision, interpretation, and effective evaluation date.
Clarifications identify the issuing authority and reliance scope. Cached reliance
requires an explicit validity interval; expiration prevents new reliance without
retroactively changing an external decision. An interpretation that changes
meaning requires correction and affected-recipient notification.

The scoped requirements response, its represented policy or Criteria set, and a
later assessment can each have a distinct identity and revision. Exact references
let reviewers determine which requirements and interpretation supported the work.
The [shared artifact rules](../evidence/index.md#identity-and-provenance) define
those references and their provenance.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
