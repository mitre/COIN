---
title: Activity Records
weight: 70
category: Specification
---

# Activity Records

An Activity Record documents the work a participant performed for a COIN task.
It connects actions to the information used, the results produced, and the
limitations encountered. A reviewer can follow an assessment back to the records
retrieved, the transformations applied, and any questions or failures that
affected the result.

The conversation shows what participants exchanged. The Activity Record also
captures work between those exchanges, such as reading a source, calling a tool,
or preparing an assessment. Links to the actual messages and retained results
keep these views connected.

## Following the work

The [Evidence and Findings example](../evidence/index.md#from-requirements-to-findings)
uses a clinical note to assess the hypothetical requirements for examplitis
infusion therapy. The note supports a diagnosis of examplitis and a documented
reason that inhaler treatment is unsuitable. It leaves the outcome of previous
inhaler treatment unresolved.

The provider's Activity Record connects the two actions that produced that
assessment.

### Retrieve the note

An authorized read returns note 1, revision 1. The record preserves the source,
request and response, actor, time, and resulting evidence. Its description makes
the retrieved scope clear. This read returned one note; other treatment records
were not reviewed.

### Assess the criteria

The provider assesses the note against the selected Criteria revision and combines
the findings using its declared logic. The record links the exact requirements
and evidence used to the assessment produced, including the unresolved treatment
outcome. A reviewer can follow those references to inspect the information behind
the recorded result.

### Clarification and handoff

If the meaning of a criterion needs clarification, the record links the question
and answer to the exact requirements revision. An interpretation also identifies
its issuing authority and reliance scope. Recording that a question was sent
does not establish that it was answered.

When the provider offers the prepared result for review, the record preserves the
offered scope and any response. Responsibility transfers only when the receiving
participant accepts that scope under the protocol's
[handoff rules](../exchange-protocol/index.md#coin-handoff). Until then, the
provider's responsibility remains visible. Delivery of a message alone does not
establish acceptance of the review work.

The preparation record captures retrieval and assessment only. The
[exchange continuation](../evidence/index.md#exchanging-evidence-and-findings)
shows the provider sharing that assessment, answering the payer's request for
its supporting note, and receiving a preliminary finding. A later Activity Record
revision can link those exact messages and receipts while preserving the earlier
preparation record. The exchange does not transfer workflow responsibility or
record a submission or coverage decision.

## Recording limits and corrections

Failed and incomplete attempts are part of the work. If a record request times
out, the Activity Record preserves the attempt and its observed outcome. The
reviewer can distinguish that failure from a successful search that returned
no matching records. Neither result supports a broader claim than its actual
checked scope.

A transformation also needs a traceable basis. If a participant extracts a
statement from a document or maps it into another format, the record connects
the source and result, identifies the method, and preserves material limitations.
A summary of a note remains distinguishable from the note itself.

Later corrections preserve the earlier work. A revised assessment can refer to
new evidence while the earlier assessment remains linked to the inputs originally
used. Corrections to information already sent to another participant also follow
the [amendment rules](../exchange-protocol/index.md#coin-amend); updating a local
record alone does not notify that recipient or resolve affected work.

## Using a record for review

A reviewer can use the linked record to determine what was checked, which
requirements were used, where uncertainty remains, and what supports a claimed
handoff or external action. Concise explanations of actions and outcomes are
sufficient. Private model reasoning traces are not required.

Each participant retains its authorized operational record. The
[Profile](../profile/index.md) specifies retention and the evidence that must be
shared for review. A reference to a private source does not grant access to it.
Where evidence is withheld, unavailable, or sanitized, the review identifies
those limits.

An authorized [audit request](../exchange-protocol/index.md#audit-interaction)
can retrieve conversation history and supporting activity evidence for a stated
scope. The resulting view links the messages, receipts, and operational work;
it does not turn one participant's local record into proof of complete shared
history.

## Representing the example

The [connected JSON example](../examples/evidence-and-activity.json) includes an
`activity_record` alongside the Criteria set, evidence, and assessment. Each is
a separate artifact; the containing object groups them for reading.

The record identifies its maintaining participant and task context. Its two
activities have stable IDs, timestamps, actors, readable descriptions, and
references to their inputs and outputs. This entry records the assessment step:

```json
{
  "id": "assess-criteria",
  "at": "2026-11-19T14:01:00Z",
  "actor": "urn:example:agent:tutorial-provider",
  "action": "Assess the tutorial criteria using the retrieved note and apply the declared all and any operators.",
  "outcome": "Diagnosis and the unsuitable-treatment alternative are satisfied. Previous treatment outcome remains unresolved. The treatment and eligibility expressions are satisfied. Review and handoff are not recorded here.",
  "inputs": [
    "urn:example:criteria:tutorial-authorization:{{% param "specVersion" %}}",
    "urn:example:evidence:examplitis-infusion:1"
  ],
  "outputs": ["urn:example:assessment:examplitis-infusion:1"]
}
```

The revision-specific content URIs identify the example's retained Criteria,
evidence, and assessment. Their construction is illustrative. The full record's
retrieval entry also includes the actual synthetic HTTP request and response.
The example assumes authorized access and records only these two activities;
conversation setup and subsequent exchanges are outside its scope.

## Technical reference

The following sections define [record contents](#record-contents),
[exchange evidence and references](#exchanges-versions-and-references), and
[access and audit](#access-and-audit). The
[artifact schema](../schemas/artifact.schema.json) defines the JSON structure.

### Record contents

{{< requirement "coin-activity" >}} An `activity-record` artifact has the following
fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `kind` | Yes | `activity-record`. |
| `id` | Yes | Stable identifier of the record. |
| `version` | Yes | Immutable record revision. |
| `participant` | Yes | Participant maintaining the record. |
| `context` | Yes | Context of the work recorded. |
| `activities` | Yes | Activities and their retained evidence. |
| `profile` | No | Exact reference to a selected Profile. |

Each activity has the following fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | Yes | Stable activity identifier. |
| `at` | Yes | Recorded time. |
| `actor` | Yes | Actor performing the activity. |
| `action` | Yes | Readable description of the work performed or attempted. |
| `outcome` | Yes | Readable result, including failure or incompleteness. |
| `inputs` | Yes | Content references identifying the inputs. |
| `outputs` | Yes | Content references identifying the outputs. |
| `exchange` | No | When present, actual request and response or message content. |

An Activity Record preserves retrieval, tool calls, transformations, messages,
assessments, external transactions, review, and handoffs supporting the task.
Failed and incomplete attempts remain visible. Concise explanations are
sufficient; private model reasoning traces are not required.

| Evidence | Required distinction |
| --- | --- |
| Message or tool attempt | Attempted, delivered, accepted, rejected, or unresolved. |
| Retrieval | Actual source/version and returned scope; empty differs from unavailable or unfinished. |
| Transformation | Input, output, method, and material limitations. |
| External action | Actual transaction, authority, scope, acceptance, and outcome when established. |
| Assessment | Requirements revision, target, finding, basis, and uncertainty. |

### Exchanges, versions, and references

#### Retained exchange evidence

HTTP exchanges retain method, configured service identity, authorized route/body,
response status/body when available, and the observed attempt identity. MCP
exchanges retain request IDs, methods, and authorized parameters/results. Credentials
and unnecessary sensitive fields are excluded from ordinary operational logs.
Where exact originals are necessary and authorized, retain them in separately
protected custody and link a labeled sanitized derivative for ordinary review.
Redaction and omitted scope remain explicit; do not claim the derivative is the
complete original. Invalid or non-JSON bodies remain inspectable within authorized
scope as text or exact Content references. A timeout is not an
application finding; an unavailable response is omitted with a stated limitation.

#### Reference identity and revisions

Use exact COIN message/item references for inter-participant obligations. Activity
input/output references may be JSON Pointers within the immutable record revision
or absolute fixed-content URIs, following the [reference conventions](../conventions/index.md#content-and-metadata).
Array position is not a durable identity across
reordered or revised records. Stable activity IDs and versioned record references
preserve that relationship. Capture mutable inputs or reference fixed revisions;
an unversioned live URL alone does not preserve an earlier assessment basis.

Corrections append superseding evidence or create a new record revision while
retaining original inputs and findings. The conversation and activity views use
linked evidence; neither should become an independently rewritten account of
the same events. Recording order and actor timestamps are
not proof of shared acceptance order. A local log claiming delivery is not a
counterparty receipt. The binding identifies acceptance and recovery evidence.

### Access and audit

Each participant retains its authorized operational record. Profiles define
retention and which evidence must be shared for review. Private operations,
source permissions, and protected metadata are not automatically public.
The [audit interaction](../exchange-protocol/index.md#audit-interaction) returns conversation
history and explicitly scoped supporting activity evidence, identifying gaps and
restrictions. Embedded historical messages or tool requests SHALL NOT execute
again. An auditor or assurance intermediary reports what its evidence supports
and what remains unverified.
