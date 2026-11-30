---
title: Evidence and Findings
weight: 60
category: Specification
---

# Evidence and Findings

An answer is more useful when the recipient can see what supports it. COIN keeps
that connection visible by identifying the information used, where it came from,
what it addresses, and what remains uncertain. Evidence can support an ordinary
answer or an assessment against stated requirements.

For an evaluation, the requirements describe what needs to be established. The
evidence supplies relevant information about a particular case. A finding records
what that information supports about one requirement, with an explanation and
references to its basis. An assessment collects those findings against an exact
requirements revision.

This separation lets people review a conclusion and its supporting information
without confusing either with the requirements themselves. The
[Profile](../profile/index.md) defines how the assessment is used, who reviews it,
and who may make a subsequent decision.

## From requirements to findings

The [Criteria tutorial](../criteria/index.md#tutorial) describes a request for
infusion therapy to treat examplitis, a fictional condition. Its hypothetical
coverage rule requires that diagnosis and at least one of two alternatives.
Previous inhaler treatment was unsuccessful, or there is a documented reason
that inhaler treatment is unsuitable.

Consider a provider preparing evidence for that service. For this example, the
applicable Criteria set and the patient and service have already been established.

### Collect information and preserve its scope

The provider retrieves an authorized clinical note. It documents examplitis and
explains that inhaler treatment is unsuitable because this patient cannot use
the required inhaler. The note does not establish the outcome of previous inhaler
treatment. Other treatment records have not been reviewed.

The provider preserves the note's source and revision, the patient and service it
concerns, and the information actually retrieved. These details let a reviewer
check whether the evidence concerns the right case and supports the proposed
finding. The clinical facts and requirements in this example are fictional.

### Assess the individual requirements

The provider connects the evidence to the criteria it addresses and explains each
finding. A statement that a requirement is satisfied is accompanied by its basis;
an unresolved finding explains the gap.

| Requirement | Finding | Basis and limitation |
| --- | --- | --- |
| Examplitis | Satisfied | The note documents the diagnosis for this patient. |
| Previous inhaler treatment was unsuccessful | Unresolved | The reviewed note does not establish the outcome. Other treatment records have not been reviewed. |
| Inhaler treatment is unsuitable, with a documented reason | Satisfied | The note explains that this patient cannot use the required inhaler. |

The treatment-outcome finding remains unresolved. Nothing in this review
establishes that treatment succeeded, failed, or never occurred.

### Combine findings using the stated logic

The Criteria set requires either treatment alternative. Because the unsuitable
treatment criterion is satisfied, the treatment requirement is satisfied even
though the other alternative remains unresolved. Examplitis is also established,
so the combined eligibility expression is satisfied.

The assessment retains references from each expression finding to its operand
findings. A reviewer can follow the result back through the logic to the note.
The [Criteria operator rules](../criteria/index.md#operator-meaning) define these
combinations; an implementation does not choose a different interpretation of
`all` or `any` for this case.

### Prepare the result for review

The provider can now present the assessment with its supporting evidence and
the stated limits of the review. The unresolved treatment outcome remains visible
even though it does not prevent this expression from being satisfied.

A satisfied eligibility expression is a finding against these fictional
requirements. Submission, review, and an authorized coverage decision remain
separate workflow events. The [Activity Record](../activity-record/index.md)
preserves the messages in which evidence and findings are actually exchanged.

## Exchanging evidence and findings

The provider can share its prepared assessment with the payer in a [SUPPLY] item.
The assessment identifies its requirements and supporting evidence, so the payer
can inspect the basis, request missing information, and report its own findings.
The [exchange example](../examples/evidence-exchange.json) continues the examplitis
case through that interaction.

The participants first establish an authorized conversation about the same patient
and service. Both already have the tutorial Criteria set. The provider has the
note and its assessment; the payer has not yet received the note.

```mermaid
sequenceDiagram
    accTitle: Inspecting the evidence behind a finding
    accDescr: The provider shares its prepared assessment. The payer requests the supporting note, the provider supplies it with its source, and the payer reports a preliminary finding for the unsuitable-treatment criterion.
    participant P as Provider
    participant E as Payer
    P->>E: Share assessment
    E->>P: Request note
    P->>E: Supply evidence
    E->>P: Preliminary finding
```

1. The provider shares its assessment. The [SUPPLY] item carries the provider's
   `assessment` artifact in `data`, together with a readable explanation and
   source information. This is unsolicited information, so the item has no
   `answers` or `completeness` fields. The findings remain attributable to the
   provider.
2. The payer requests the supporting note. The payer can read the assessment but
   cannot yet inspect the evidence referenced by its findings. It sends a
   [REQUEST] item identifying the evidence revision it needs, with `about` pointing
   to the provider's assessment item. Reliance on that evidence waits until the
   reference is resolved. The request asks for the existing note, without
   requiring a new search of the patient's treatment history.
3. The provider supplies the evidence. Its answering [SUPPLY] item identifies the
   request in `answers` and carries the `evidence` artifact in `data`. The note
   is included as text in the artifact's `representation.content`, with its
   source and the limits of the original review. The answer is `complete`
   because it supplies the requested evidence. The unresolved treatment-outcome
   finding remains unchanged.
4. The payer reports its own finding. After inspecting the note against the
   identified criterion, it sends a new `assessment` artifact in a [SUPPLY] item.
   This preliminary assessment addresses only `treatment-unsuitable`. It finds
   the documented-reason criterion satisfied and cites the supplied evidence.
   The payer does not adopt the provider's other findings or report a coverage
   decision. The two assessments have different identifiers and remain
   separately inspectable.

Each message also receives a [RECEIPT] item, included in the downloadable example.
A receipt establishes durable acceptance of the message; agreement with a
finding requires its own substantive response. At the end of this exchange,
the evidence request has been answered and the payer's preliminary finding has
been delivered. There is no outstanding answer duty, formal submission, transfer
of workflow responsibility, or declared conversation stop in this example.

A participant can also ask for an assessment directly using the
[`check` operation](../http-binding/index.md#structured-request-operations),
identifying the requirements, target, and proposed evidence. The Profile defines
who performs that check and how the result is used. Ordinary factual answers can
still use readable text or agreed domain data with supporting sources; they need
not become formal assessments.

## Missing, conflicting, and changed information

An unavailable source and a negative finding mean different things. If the note
could not be retrieved, the provider would report that retrieval limitation. The
failure would not establish that the patient does not have examplitis or that
inhaler treatment is suitable.

Missing documentation can matter directly when a criterion requires a document.
Even then, a claim that the document is absent needs evidence of what was actually
searched. A failed request or an incomplete search cannot establish exhaustive
absence. The [Criteria guidance on missing evidence](../criteria/index.md#interpreting-missing-evidence)
explains how the requirement's wording affects the finding.

Conflicting information remains part of the assessment's basis. If a second note
contradicts the first, the assessment explains the conflict and any resulting
uncertainty. If the requirement itself is unclear, a
[clarification request](../requirements/index.md#exchange-rules) identifies the
requirement and revision being interpreted.

Later evidence may support a new assessment. The earlier revision and its basis
remain inspectable, so a reviewer can understand why the finding changed.
Correcting an erroneous report follows the protocol's
[amendment and affected-work rules](../exchange-protocol/index.md#coin-amend).
Publishing a new artifact revision alone does not correct an earlier message or
account for decisions that relied on it.

## Representing the example

An artifact is an identified, versioned package of information. The
[connected JSON example](../examples/evidence-and-activity.json) contains the
tutorial Criteria set, an evidence artifact holding the note, an assessment with
all five criterion and expression findings, and one Activity referencing the
first shared assessment message in the complete exchange below.
Its containing object groups the examples for reading; it is not a protocol message.

The evidence artifact keeps the retrieved information and its provenance. The
assessment names the Criteria set and revision, identifies its assessment targets,
and records each finding. For example, this entry in its `findings` array records
the unsuitable-treatment finding:

```json
{
  "target_id": "treatment-unsuitable",
  "state": "satisfied",
  "applicability": "applies",
  "explanation": "The synthetic note documents a patient-specific reason that inhaler treatment is unsuitable.",
  "basis": ["urn:example:evidence:examplitis-infusion:1"]
}
```

Here `target_id` resolves within the identified Criteria set. The `basis` URI
identifies the retained evidence revision. Expression findings in the complete
example instead refer to operand findings within the exact assessment revision.
These illustrative content URIs identify fixed revisions; their construction is
not a protocol requirement.

The preparation artifacts describe the provider's evidence and findings. The
Activity Record snapshot references their initial communication, without copying
the assessment into a second embedded message. It contains no formal submission, accepted
review handoff, or coverage decision. The
[exchange continuation](../examples/evidence-exchange.json) places the prepared
assessment and evidence inside complete messages and adds the payer's own
assessment. It includes the governing agreement, confirmed context, illustrative
setup records, and receipts.

In that continuation, `retained_artifacts` contains the Criteria set both
participants already hold. The `content_references` map locates the exact example
content within the bundle for inspection; it is not a message field or a public
retrieval service. Each entry in `messages` is a complete message sent through
the [HTTP/JSON binding](../http-binding/index.md#message-delivery).

## Technical reference

The following sections define [identity and provenance](#identity-and-provenance),
[evidence](#evidence), [assessments](#findings-and-assessments),
[content and attachments](#content-and-attachments), and
[interpretation and assurance reports](#interpretations-and-assurance-reports).
The [artifact schema](../schemas/artifact.schema.json) and
[common structures schema](../schemas/common.schema.json) define their JSON shapes.

Artifacts organize information without changing the enclosing item's type. A
[SUPPLY] item may contain an artifact in `data`; [REQUEST] items identify the exact
information need or artifact operation. Ordinary facts and answers need no artifact label.
Arbitrary domain data remains permitted under the agreed binding.

### Identity and provenance

{{< requirement "coin-artifact" >}} Artifacts have a `kind`, stable `id`, and immutable `version`.
An artifact reference identifies `id` and `version`, with optional `kind` and
retrieval `location`. Source policy versions and effective dates remain separate.
Changed content receives a new artifact revision. Reissuing a representation
does not silently amend a previously sent message or settle its consequences.

The artifact types defined here are `criteria`, `requirements`,
`evidence`, `assessment`, `interpretation`, `activity-record`, `assurance-report`,
`audit-history`, and the PA report kinds. A Profile may define additional types
without weakening the exchange protocol. Required unknown meaning is rejected; arbitrary
data in a [SUPPLY] item is not silently interpreted as a known artifact merely because
it contains similarly named fields.

Sources retain `origin` and known `version`, `date`, `location`, and `access`.
Use firsthand attribution when appropriate. Reporting, extraction, mapping, and
inference remain distinct. These fields do not establish truth by themselves.

### Evidence

An `evidence` artifact has the common identity fields and the following contents:

| Field | Required | Meaning |
| --- | --- | --- |
| `scope` | Yes | The patient or subject, service, episode, population, and time relationships needed to interpret the evidence. |
| `sources` | Yes | Provenance of the supplied information, including known source versions and access limitations. |
| `representation` | Yes | The evidence represented as [Content](#content-and-attachments). |
| `requirements` | No | Exact reference to the requirements the evidence addresses. |
| `targets` | No | Identifiers of the particular requirements or expressions it addresses. |

Sources can be restricted; a reference grants no access. Claims of absence or
exhaustive evidence need actual retrieval coverage. The [Capability's data-access
rules](../capability/index.md#data-access) distinguish an empty result from an
unavailable or unfinished retrieval.

### Findings and assessments

{{< requirement "coin-findings" >}} An `assessment` artifact identifies the exact
`requirements` artifact reference, unique assigned `targets`, and `findings`,
alongside its common identity fields. It may include `scope` describing the
assessment's coverage. Each finding has the following fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `target_id` | Yes | The requirement or expression being assessed within the referenced requirements. |
| `state` | Yes | `satisfied`, `not-satisfied`, or `unresolved`. |
| `explanation` | Yes | What the evidence supports and the material limitations of the finding. |
| `basis` | Yes | Content references identifying the basis, including supporting and conflicting evidence. |
| `applicability` | Profile-dependent | When reported, `applies`, `does-not-apply`, or `unknown`. Unknown applicability requires an unresolved finding. |

A target without a finding is unassessed. Its state is not inferred as unresolved
or negative. Applicability is distinct from whether the requirement is satisfied;
the [Prior Authorization Profile](../prior-authorization/index.md#coin-pa-evidence)
requires it to be reported separately.

Findings preserve supporting and conflicting evidence and actual checked scope;
absence claims refer to the completed retrieval evidence.

Separate revisions retain earlier findings and their basis. An expression finding
identifies operand findings, and its result SHALL agree with the Criteria rules.
A satisfied finding is not an authorization. A not-satisfied finding about one
item does not exclude another qualifying item or settle a whole policy.

### Content and attachments

{{< requirement "coin-content" >}} Content contains `media_type`, `access`, and
exactly one of inline `content` or absolute retrieval `location` when actual
content is offered. The following rules apply:

| Field | Meaning |
| --- | --- |
| `media_type` | Describes the decoded content, not its transport. Unsupported required types follow the binding's rejection and recovery rules. |
| `access` | `available`, `restricted`, `unavailable`, or `unknown`. `available` requires content or a usable authorized location. Declared availability is not permission. |
| `content` | Inline JSON object or text. Binary content uses standard padded RFC 4648 base64 with no line breaks. |
| `location` | Absolute retrieval location when content is offered by reference. Known expiry and retrieval arrangements remain explicit. |
| `encoding` | `base64` for encoded binary content; absent for unencoded JSON or text. |

An attachment descriptor has `attachment_id`, `description`, `body` (Content),
optional `filename`, `created_at`, source `version`, and namespaced `metadata`.
Its body includes `size_bytes` and `digest` whenever file bytes are included or
offered for retrieval. A digest contains `algorithm` and `value`; the HTTP/JSON binding
supports `sha-256` with 64 lowercase hexadecimal digits. It covers exact decoded
file bytes, not base64 characters or an unspecified reserialization of JSON.
Structured inline evidence need not pretend to be a serialized file.

Unavailable descriptors may omit unknown bytes, size, and digest with a stated
limitation. The receiver SHALL verify offered file identity before dependent use
and report integrity, access, decoding, or interpretation failure against the exact
attachment reference. A digest establishes byte identity, not authorship or meaning.

Attachment IDs are unique within an item, including any amendment replacement.
A replacement attachment is referenced through the amendment's message/item IDs.
Changed bytes require a new content identity and new message or amendment.
Renewing a location for unchanged bytes may use a new linked [SUPPLY] item identifying
the original attachment and digest. Expiry alone does not falsify an accurate
earlier availability declaration. Retained older versions remain inspectable.

### Interpretations and assurance reports

An `interpretation` artifact identifies the exact requirements/targets, explanation,
issuing authority, scope, and any validity interval. It distinguishes a supported
interpretation from unresolved questions. The issued interpretation can be relied
on only within its authority, scope, and validity; required downstream effect and
review rules belong in the Profile.

An `assurance-report` identifies its history checkpoint and findings. Each finding
names the requirement, exact subjects/evidence, `pass`, `fail`, `pending`, or
`indeterminate`, and limitations. It records which versions and scope were checked.
It does not grant decision authority or prove fairness, factual accuracy, or
coverage of unobserved work.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[RECEIPT]: ../exchange-protocol/index.md#item-type-receipt
