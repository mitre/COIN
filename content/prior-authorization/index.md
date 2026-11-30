---
title: Prior Authorization
weight: 75
category: Use case profiles
---

# Prior Authorization

The Prior Authorization Profile defines how participants use COIN to prepare information
for a prior authorization request, resolve questions about that information, and report
submissions, decisions, and review work. It gives providers, payers, and review services
shared expectations for their responsibilities and outputs.

The [Exchange Protocol](../exchange-protocol/index.md) supplies the common rules for
questions, answers, corrections, delivery, and unfinished work. This Profile applies
those rules to a healthcare workflow in which the patient, requested service, applicable
requirements, evidence, and decision authority must remain clear. Clinical coverage
requirements come from their identified policy sources; actual submissions and decisions
follow the selected authorized business process.

The walkthrough follows infusion therapy for fictional examplitis from the [Criteria
tutorial](../criteria/index.md#tutorial), connecting requirements and evidence to
review, submission, and decision reporting. The [technical
reference](#technical-reference) then defines the implementation requirements.

## What this Profile establishes

A provider prepares and supplies information about a requested service. A payer supplies
applicable requirements, considers evidence, and reports authorized outcomes. A review
service performs explicitly delegated work after accepting its scope. People, agents,
and other software can act for these participants under their authority.

The Profile defines how that work is accounted for:

| Part of the workflow | Shared expectation |
| --- | --- |
| Establish the task | Identify the participants, their roles, and the patient, coverage, and service scope relevant to the work. Verify authority and access before using patient information. |
| Prepare information | Identify applicable requirements, gather authorized evidence, and explain findings and remaining gaps. |
| Resolve questions | State the actual issue, consider the information already supplied, and explain what a response resolves or leaves outstanding. |
| Report transactions and decisions | Preserve evidence of the actual submission or decision, its authority, service scope, and relevant times. |
| Continue or hand off work | Keep an accountable owner, next action, and applicable deadline or checkpoint until work is completed or its transfer is accepted. |

Requirements can guide preparation upfront, or questions can establish what is needed as
the work develops. The approaches can combine within the same task. The Profile's
source, scope, and accountability requirements apply throughout.

Implementations declare the functions they support. A provider can implement preparation
without operating a decision or review service. The [conformance
classes](#roles-and-conformance-scope) distinguish these functions and their
prerequisites.

## A prior authorization workflow

Consider a provider preparing information for a patient who needs infusion therapy
for fictional examplitis. The provider and payer use this Profile for the exchange.
The following steps connect the common components to the responsibilities defined here.

### Establish the patient, service, and responsibilities

The participants select compatible versions and the functions each implementation
supports. They establish a conversation agreement and confirm the context naming the
actual organizations, their roles, the patient, relevant coverage, and the requested
service. Patient identity, permitted purpose, and access are verified against authorized
records.

The provider connects the required record sources. The payer makes the applicable
requirements available within the authorized scope. Each service line has its own
identifier so a question or decision about one service does not silently apply to
another.

### Identify requirements and prepare evidence

The provider obtains the requirements for the relevant plan, service, and evaluation
date, with their source, revision, and limitations. If a statement is unclear, the
provider asks for an attributed interpretation of that requirement. [Requirements
Exchange](../requirements/index.md) defines those interactions.

In the tutorial, the hypothetical coverage rule for infusion therapy requires
examplitis and either unsuccessful previous inhaler treatment or a documented
reason that inhaler treatment is unsuitable. The provider retrieves a note
documenting examplitis and explaining that the patient cannot use the required
inhaler. Previous inhaler treatment outcome remains unresolved because other
treatment records have not been reviewed.

The provider records findings against the exact Criteria revision. The documented
unsuitability satisfies one treatment alternative, so the combined expression can be
satisfied without establishing the other alternative. The evidence and assessment
preserve that limitation. The [Activity
Record](../activity-record/index.md#following-the-conversation) preserves the
messages in which those findings and evidence are exchanged, with justification
and delivery evidence.

### Exchange findings and address questions

The provider shares its prepared assessment. If the payer needs its supporting note, it
requests that evidence and the provider supplies it with its source and checked scope.
The payer can then report its own finding for the criterion it actually assessed. The
[evidence exchange walkthrough](../evidence/index.md#exchanging-evidence-and-findings)
shows these message mechanics; its limited teaching agreement is not a complete prior
authorization workflow.

If the payer identifies a shortfall, it explains the applicable requirement, evidence
considered, and actual remaining gap. A request for more information states what is
needed and why. After a substantive response, the payer reports whether that issue is
resolved, maintained, withdrawn, or awaiting review. The same resolved issue is not
reopened without new material evidence or an identified error, and an unused qualifying
alternative is not automatically another documentation demand.

### Complete preparation or arrange review

The prepared result brings together the applicable requirements, evidence, findings,
unresolved issues, and supporting activity references. A recipient can inspect what the
provider established and what still needs attention.

When further review is needed, the referral identifies the actual question, available
evidence and access limits, receiving service, timing constraints, and fallback. The
receiving service accepts the exact scope before responsibility for that delegated work
transfers. The existing owner remains responsible for unaccepted work. Any answer duty
from an earlier request is accounted for separately under the Exchange Protocol.

Preparation can finish with an agreed output, an accepted handoff, or an explicit
explanation of unresolved findings and inability to continue, as applicable to the task.
Promised results still due back remain outstanding. Preparing a packet or delivering it
in a COIN message does not establish a formal filing.

### Report the actual submission and decision

When the selected authorized process records a submission, a submission report
identifies its transaction reference, service lines, evidence, and official time. The
payer's authorized decision process considers the applicable prerequisites, authority,
and any required review. The tutorial's satisfied Criteria expression does not by itself
establish that all prerequisites for a real approval are met.

Once that process records an outcome, a decision report identifies the deciding
authority, policy and evidence basis, outcome for each service, and validity. An
approval's scope and quantity remain explicit. If a review or decision is still pending,
the participants report that work and its owner rather than presenting it as a completed
outcome.

The reporting exchange completes when its required reports, corrections, and deliveries
have been accounted for. That completion can accompany an approval, an adverse outcome,
or an explicitly limited result. It does not establish that care has occurred or remove
later correction duties.

## When work is incomplete or information changes

The ordinary workflow also provides the basis for handling exceptions.

### A source is unavailable

If the provider cannot retrieve the note, the failed attempt remains visible. The
relevant finding may remain unresolved, and the participant reports the missing scope
and the next action or explicit inability to continue. A retrieval failure does not
establish that the patient fails the clinical requirement. The [preparation
rules](#preparation-and-assessment) require actual search coverage and preserve the
distinction between missing evidence and negative evidence.

### A documentation issue remains unresolved

The parties account for responses and remaining gaps instead of repeating the same
requests indefinitely. This Profile requires a finite agreed budget for automated
deficiency-response work, followed by an accountable handoff or an explicit inability to
hand off. It sets no universal round count. Clinical urgency and independently
established deadlines continue to apply.

The [issue examples](#issues-responses-and-dispositions) use a separate fictional
signed-order requirement. They show an unavailable order, a later verified documentation
shortfall, and a response that resolves that issue. That additional requirement is not
part of the examplitis Criteria tutorial.

### Information used in a decision is corrected

A participant corrects its erroneous report and notifies affected recipients. If the
correction changes the established patient or service scope, the participants confirm a
new context before using that changed scope. They retain the earlier context, reports,
and evidence.

For a potentially affected decision, the responsible reporting process explains whether
the correction has no effect, requires review, or has resulted in a replacement
decision. The existing authoritative decision remains identified during review. A
changed fact or amended COIN report does not itself change that external decision. The
[correction rules](#corrections-and-reconsideration) define the required reports and
follow-up.

## Technical reference

This page is the Profile's normative workflow document. Its [published
metadata](../examples/pa-profile.json) identifies the same revision, supported roles, Capabilities, and
protocol binding. The Profile applies the Exchange Protocol in full and adds the
following workflow requirements.

The [Exchange Protocol conventions](../exchange-protocol/index.md#conventions)
and [Data Conventions](../conventions/index.md) apply.

Labels such as [#coin-pa-scope](#coin-pa-scope) identify the requirements for testing,
audit, and review. Conformance findings cite the requirement identifier. Common
`#coin-...` requirements remain applicable.

| Profile property | Published value |
| --- | --- |
| Identifier and workflow document | `{{% param "specBaseURL" %}}prior-authorization/` |
| Profile revision | `{{% param "specVersion" %}}` |
| Exchange Protocol revision | `{{% param "specVersion" %}}` |
| Binding | `urn:coin:binding:http-json`, revision `{{% param "specVersion" %}}` |
| Metadata | [Profile metadata](../examples/pa-profile.json) |

The metadata and this document share the same `profile-version`. Actual participant
assignments, source policies, and deployment addresses are selected for the task without
changing the reusable Profile definition.

| Subject | Reference |
| --- | --- |
| Participants and implementation scope | [Roles and conformance scope](#roles-and-conformance-scope) |
| Required information and setup | [Agreements and conversation contexts](#agreements-and-conversation-contexts), [patient identity and policy sources](#patient-identity-and-policy-sources) |
| Representations and interfaces | [Interfaces and deployment selections](#interfaces-and-deployment-selections) |
| Preparation and outputs | [Preparation and assessment](#preparation-and-assessment), [workflow outputs](#workflow-outputs) |
| Questions and decisions | [Issues and dispositions](#issues-responses-and-dispositions), [recorded submissions and decisions](#recorded-submissions-and-decisions) |
| Continuing and correcting work | [Corrections](#corrections-and-reconsideration), [deadlines, review, and handoff](#deadlines-review-and-handoff) |
| Records and completion | [Audit and protocol assurance](#audit-and-protocol-assurance), [completion and verification](#completion-and-verification) |

### Roles and conformance scope

A _provider_ supplies or prepares information about a requested service. A _payer_
supplies applicable requirements and records or reports authorized coverage decisions.
An authorized _review service_ accepts explicitly delegated review work. These are
workflow roles assigned to actual participants through a confirmed conversation context;
the labels alone confer no access or decision authority.

The conformance classes below describe functions an implementation supports, rather than
naming the organizations in a conversation. A person, agent, or other service can act
for a participant as an authenticated actor. Requester and Supplier remain the exchange
protocol roles for individual [REQUEST] items: either a provider or a payer can ask a
question and become its requester.

| Class | Responsibilities | Prerequisites for the supported work |
| --- | --- | --- |
| `pa.prepare` | Discover and interpret scoped requirements; gather authorized evidence; preserve sources, gaps, and findings; prepare the agreed output and accountable handoff. | Access to applicable requirements and authorized source information, support for the selected representations, and the ability to preserve findings, coverage, and unfinished work. |
| `pa.decisions` | Record or relay actual authorized submissions and decisions; report deficiencies, responses, dispositions, and correction effects. | Access to the authoritative transaction or decision records and their evidence, the relevant reporting authority, and the ability to account for required review and delivery. |
| `pa.review` | Accept explicitly scoped delegated review, report work and outcomes, and preserve deadlines and original ownership until acceptance. | Authority and access for the accepted review scope, a confirmed context covering the review service, and an accountable owner, checkpoint, and reporting route. |

{{< requirement "coin-pa-scope" >}} An implementation SHALL declare the roles/classes it
supports and their prerequisites.

Preparation completion is not filing, approval, accepted review, or completed review.

An implementation claiming only `pa.prepare` SHALL NOT claim decision or review
capability unless it separately implements and declares those classes. [Profile
metadata](../examples/pa-profile.json) describes the roles and functions available for selection. The
agreement and its confirmed contexts establish the selected responsibilities; deployment
configuration supplies actual services, authentication, and authority. No universal
clinical threshold or automated round count is imposed.

The published metadata associates preparation with the provider role, transaction and
decision reporting with the payer role, and delegated review with the review-service
role. These associations describe supported functions. Actual organizations, actors, and
authority are established for each conversation. All classes apply the Exchange Protocol
and the shared artifact, access, and recording requirements relevant to their work.

### Interfaces and deployment selections

This revision publishes the [HTTP/JSON binding](../http-binding/index.md),
`urn:coin:binding:http-json`, at revision `{{% param "specVersion" %}}` in its
[metadata](../examples/pa-profile.json). The conversation agreement selects compatible protocol,
Profile, and binding versions before dependent work.

The following selections apply the reusable Profile to an actual workflow:

| Selection | Where its meaning is established |
| --- | --- |
| Organizations, role assignments, patient, and service scope | The verified conversation context and its governing agreement. |
| Clinical requirements, representations, and terminology | Identified source policy revisions and the representations selected for the task. Criteria, CQL, FHIR Questionnaire, other fixed-revision artifacts, or scoped prose may be used. |
| Healthcare interfaces | The selected authorized business process and its exact interface versions. |
| Source connections and delegated access | Deployment configuration and verified authority for the particular task. |
| Timing, priorities, and retention | The governing agreement, context, or disclosed defaults under the common rules, alongside independently applicable deadlines. |

Bindings identify each selected `healthcare-interface-version` and preserve that
interface's native meanings. These selections are separate from
`exchange-protocol-version`, `profile-version`, and `protocol-binding-version`. CRD may
discover requirements; DTR may collect documentation; CDex may exchange supporting
information; PAS may record authorization transactions. Selection of this Profile does
not establish an implemented mapping or pharmacy ePA capability.

### Workflow outputs

The output identifies what was actually established at that stage of work. The following
table connects the output conditions to their representations and detailed rules:

| Output | When it is produced | Representation and rules |
| --- | --- | --- |
| Applicable requirements or a selection limitation | A participant answers a scoped requirements request. | The common [requirements response](../requirements/index.md#requirements-response), with sources, authority, and scope. |
| Prepared evidence and findings | Authorized information has been gathered or its limitations established, and the assigned requirements have been assessed to the reported extent. | Common `evidence` and `assessment` artifacts, with [PA applicability and coverage rules](#preparation-and-assessment). |
| A supported deficiency | The payer identifies an actual shortfall against a stated requirement. | `pa-issue`; a separate linked [REQUEST] item creates any answer duty. |
| An issue disposition | A substantive provider response has been considered. | `pa-disposition`, identifying the issue, considered response, result, and explanation. |
| A submission report | The selected authorized process has recorded an actual submission. | `pa-submission`, retaining the transaction, official time, evidence, and service lines. |
| A decision report | The authorized decision process has recorded an outcome. | `pa-decision`, retaining authority, basis, service outcomes, and validity. |
| A correction's effect on a decision | A correction may affect reliance on a recorded decision. | `pa-decision-effect`, identifying no effect, pending review, or an actual replacement. |
| Review progress or an unmet handoff | Review work has been accepted, is outstanding, or cannot be handed off as intended. | Accountable [STATUS] items and supporting acceptance or failure evidence under the [review rules](#deadlines-review-and-handoff). |

These outputs retain exact references to their inputs and earlier reports. An [Activity
Record](../activity-record/index.md) preserves the messages reporting those outputs
and limitations, not internal preparation operations. A report's delivery and
the underlying business event remain separately evidenced.

### Agreements and conversation contexts

A PA conversation follows the Exchange Protocol's
[agreement and context rules](../exchange-protocol/index.md#coin-context), including its
[context creation and confirmation process](../exchange-protocol/index.md#creation-distribution-and-role-assignment).
The agreement defines provider, payer, and any review-service responsibilities. Each
conversation context identifies the actual organizations and the patient, coverage,
and service scope relevant to the exchange. Establishing the context does not create
a formal submission.

The context requirements below apply to the scope of the conversation. Field names
follow the patient/service example; details retain the meaning of the selected
healthcare representations.

| Context field or information | Requirement in this Profile |
| --- | --- |
| `participants` and `role_assignments` | Name the actual organizations and assign their provider, payer, or review-service responsibilities. |
| `subject.patient` | Identify the verified patient for patient-specific work. Omit an invented patient from a general policy inquiry. |
| `subject.coverage` | Identify the relevant verified coverage for patient-specific work where it determines the applicable requirements. |
| `subject.service_lines` | Identify the requested services for patient/service work. Each line retains its own `line_id`, service identification and codes, quantity, and relevant dates. |
| `purpose` | State the authorized purpose, such as requirements inquiry, preparation, reporting, or delegated review. |
| Episode and other case details | Include the additional scope needed to interpret the task and its evidence. Policy-only questions retain their policy scope without invented case identifiers. |
| `contacts` | Identify the people or services filling the agreement's escalation and reconciliation responsibilities. |
| Policy selections | Optional `timing_policy`, `retention_policy`, and `access_policy` entries can identify applicable rules directly; permitted inheritance and disclosed defaults follow the Exchange Protocol. |
| `confirmations` | Retain verified confirmations from every required participant before ordinary messages use the context. An empty list is a proposal. |

#### A reusable PA agreement

This agreement excerpt applies to a class of PA exchanges. It selects this Profile and
states role responsibilities without naming a patient, provider organization, or payer
organization. The referenced timing policy supplies exchange rules; it does not replace
externally established decision deadlines.

```json
{
  "id": "urn:example:agreement:pa-information-exchange",
  "conversation-agreement-version": "1",
  "authority": "urn:example:authority:pa-exchange-program",
  "scope": "Policy inquiries, preparation, and reporting of prior authorization transactions.",
  "roles": {
    "provider": "Prepare scoped evidence and answer requests.",
    "payer": "Explain requirements, consider evidence, and report authorized outcomes."
  },
  "exchange-protocol-version": "{{% param "specVersion" %}}",
  "binding": {
    "id": "urn:coin:binding:http-json",
    "protocol-binding-version": "{{% param "specVersion" %}}"
  },
  "profiles": [
    {
      "id": "{{% param "specBaseURL" %}}prior-authorization/",
      "profile-version": "{{% param "specVersion" %}}"
    }
  ],
  "acceptance": "A retained standing arrangement authorizes these roles and permitted case scopes.",
  "timing_policy": {"id": "urn:example:policy:pa-exchange-timing", "timing-policy-version": "1"},
  "reconciliation_procedure": "Escalate unresolved exchange disputes to designated contacts for both roles; pause dependent work and preserve external deadlines."
}
```

#### A proposed patient/service context

For one exchange, the provider proposes the following context using a URI allocated by
the payer's agreed setup service. The service code is fictional. Policy settings are
inherited from the agreement, and the listed contacts fill its dispute and escalation
responsibilities. The empty confirmation list means this context is still a proposal.

```json
{
  "id": "https://example.org/payer/coin/contexts/pa-17/revisions/1",
  "conversation_id": "urn:example:conversation:pa-17",
  "agreement": {
    "id": "urn:example:agreement:pa-information-exchange",
    "conversation-agreement-version": "1"
  },
  "participants": ["urn:example:organization:provider", "urn:example:organization:payer"],
  "role_assignments": {
    "provider": ["urn:example:organization:provider"],
    "payer": ["urn:example:organization:payer"]
  },
  "subject": {
    "patient": "urn:example:patient:demo-17",
    "coverage": "urn:example:coverage:demo-17",
    "service_lines": [
      {
        "line_id": "line-1",
        "service_code": "DEMO-SERVICE",
        "code_system": "https://example.org/codes/demo-services",
        "quantity": 1,
        "requested_date": "2026-12-01"
      }
    ]
  },
  "purpose": "Prepare and report prior authorization for the identified service.",
  "contacts": {
    "provider": "mailto:provider-pa-team@example.org",
    "payer": "mailto:payer-pa-team@example.org"
  },
  "confirmations": []
}
```

The provider and payer add their verified confirmations to this object before ordinary
messages use it. Messages then identify `conversation_id` and reference its URI in
`context`, alongside `exchange-protocol-version`. An optional agreement reference must
match the referenced context; a bare context revision number does not replace its URI. A
policy-only inquiry instead uses a subject and purpose describing the policy question;
it needs no invented patient or submission.

### Patient identity and policy sources

A confirmed provider or payer role identifies who is responsible for the exchange. The
receiver still verifies the sending actor's credentials and authority to represent that
organization, then checks permission to use the particular patient and service
information. A context URI is a lookup reference, not proof of patient identity or
permission to read a chart.

{{< requirement "coin-pa-context" >}} Before patient-specific disclosure or assessment,
participants SHALL verify patient identity, relevant coverage, service-line identifiers,
codes, quantity and dates, acting authority, and permitted purpose against authorized
records. These details SHALL be consistent with the confirmed context.

An unresolved chart/member match permits only authorized identity clarification, not
release of other patient data or assessment based on an assumed match. Clarification
SHALL use an appropriately scoped confirmed context and SHALL NOT represent an
unverified match as established.

General policy questions SHALL NOT require an invented patient or submission. Each
service line SHALL remain independently identified. Context URIs SHOULD use opaque case
identifiers rather than patient names or member identifiers.

Requirements identify the relevant source policy revision, effective evaluation date,
scope, interpretation authority, and known disclosure limitations. A requirements or
interpretation artifact identifies its own revision in `version`, separately from the
source policy revision. The latest published policy is not necessarily applicable. A
questionnaire/checklist is not complete decision policy unless that attributed claim is
explicit and supported. Private criteria remain private unless authorized; scope
limitations remain visible.

### Preparation and assessment

A _preparer_ collects authorized evidence and explains what it supports and what remains
unknown. An _assessment_ records findings against identified requirements. Preparing an
assessment does not file a submission or decide coverage. An inaccessible source leaves
an evidence gap; it does not show that a patient fails a requirement.

{{< requirement "coin-pa-evidence" >}} The preparer SHALL use authorized sources and
preserve observed, reported, and inferred facts separately.

Requirements may use native Criteria, CQL, FHIR Questionnaire, other fixed-revision
artifacts, or scoped prose. The agreement and selected Profile identify the accepted
representations and terminology.

Formal queries use the Exchange Protocol's `query` object with a declared language, any
needed `query-language-version`, and a separate `query_context` identifying the
authorized dataset; the message's `context` still identifies the conversation.

Supporting documents and images use attachments defined by the Exchange Protocol, with
their sources, content identity, and descriptive metadata.

Findings use the common assessment model; PA findings SHALL report `applicability`
separately from `state`. Applicability is `applies`, `does-not-apply`, or `unknown`;
state is `satisfied`, `not-satisfied`, or `unresolved`. Unknown applicability SHALL
leave state `unresolved`.

Evidence retains patient, episode, service, date, and source-version context.
Alternative qualifying pathways remain alternatives. Satisfying one does not require
satisfying the unused alternatives. A preferred form, terminology code, or parser
limitation SHALL NOT require stronger substantive evidence without a source-based
reason. Later delivery, treatment, or claim conditions SHALL NOT silently become
approval prerequisites. Adequate new evidence or a repaired technical problem triggers
reassessment of the actual blocker.

PA search coverage SHALL identify source locations with `searched`, `not-searched`,
`unavailable`, or `unknown` state, `period`, `method`, `gaps`, `data_cutoff`, and
`execution_records` referencing retained reads. An index search is not a full record
review. A reference to a private chart is not disclosure of its contents. Evidence
payloads may summarize or transform retained information into the selected healthcare
format; preserve material transformations and their basis.

#### An unresolved assessment finding

The preparer knows that a fictional signed-order requirement applies to line-1, but
cannot retrieve the order. Its retained search coverage records the source as
`unavailable` and retains evidence of the failed retrieval. The illustrative
`basis` reference identifies that evidence; its format is implementation-defined.
This assessment is carried in a [SUPPLY] item; it makes no finding that the order
is unsigned.

```json
{
  "kind": "assessment",
  "id": "urn:example:assessment:pa-17",
  "version": "1",
  "requirements": {"id": "urn:example:requirements:demo-service", "version": "1"},
  "targets": ["signed-order"],
  "findings": [
    {
      "target_id": "signed-order",
      "applicability": "applies",
      "state": "unresolved",
      "explanation": "The order source could not be retrieved; signature status is unknown.",
      "basis": ["https://example.org/evidence/pa-17/order-retrieval-attempt-1"]
    }
  ],
  "scope": "The fictional signed-order documentation requirement for line-1."
}
```

### Issues, responses, and dispositions

A _deficiency_ identifies a supported shortfall in the submitted material for a stated
requirement. A _disposition_ explains what happened to that issue after a response was
considered. Neither record substitutes for an actual coverage decision, and a statement
of deficiency alone does not create an answer duty under the Exchange Protocol: the
sender issues a linked [REQUEST] item when it needs an answer.

{{< requirement "coin-pa-issues" >}} A deficiency is reported as a `pa-issue` artifact
in a [SUPPLY] item identifying the actual shortfall, service scope, policy/requirement basis,
and evidence considered. The original item reference identifies the issue. An `about`
link alone does not merge issues. When information is requested, include a separate
linked [REQUEST] item. An unsupported finding or software failure does not establish a clinical
deficiency.

Each provider response substantively addressing an issue, including unsolicited evidence
or disagreement, SHALL receive a `pa-disposition` referencing the issue, considered
response, result (`resolved`, `maintained`, `withdrawn`, or `review-pending`), and
explanation. Mere administrative reports do not by themselves address a clinical
shortfall. A maintained issue explains the actual remaining gap after considering the
response.

New dispositions link predecessors; corrections use the `target` and `previous` fields
of [AMEND] items without requiring redundant contextual links. Review-pending requires
an accountable [STATUS] item for that actual review.

#### A supported documentation issue

Later, the order is successfully retrieved and checked. The payer sends this artifact in
[SUPPLY] item `issue-1` of message `urn:example:payer:message:issue-17`. `considered`
identifies the provider's submitted order. The requirement and policy are fictional.

```json
{
  "kind": "pa-issue",
  "id": "urn:example:pa-issue:17-order",
  "version": "1",
  "service_lines": ["line-1"],
  "policy": {"id": "urn:example:requirements:demo-service", "version": "1"},
  "considered": [{"message_id": "urn:example:provider:message:order-17", "item_id": "order"}],
  "explanation": "The readable submitted order has no signature. The fictional signed-order documentation requirement is not met."
}
```

#### Requesting the missing information

The payer also sends this separate [REQUEST] item. Its `about` reference connects it to
the reported issue; its accepted delivery creates the supplier's answer duty.

```json
{
  "item_id": "provide-signed-order",
  "type": "REQUEST",
  "about": [{"message_id": "urn:example:payer:message:issue-17", "item_id": "issue-1"}],
  "text": "For line-1, provide a signed order or explain why it cannot be supplied. The submitted unsigned order has already been considered."
}
```

#### Disposing of an issue after a response

The provider supplies a signed replacement in item `signed-order` of message
`urn:example:provider:message:signed-order-17`. After actually reading it, the payer
reports the following disposition.

```json
{
  "kind": "pa-disposition",
  "id": "urn:example:pa-disposition:17-order",
  "version": "1",
  "issue": {"message_id": "urn:example:payer:message:issue-17", "item_id": "issue-1"},
  "considered": [
    {
      "message_id": "urn:example:provider:message:signed-order-17",
      "item_id": "signed-order"
    }
  ],
  "result": "resolved",
  "explanation": "The replacement order contains the required signature. This resolves the documentation issue, not the overall PA determination."
}
```

### Reciprocal accountability

Both parties need to make progress on the same unresolved questions. A payer explains
why more information is needed and considers the provider's response. A provider
preserves relevant evidence and reports what it has actually submitted or corrected.
Protocol assurance applies to both sides and is separate from clinical or administrative
decision authority.

{{< requirement "coin-pa-reciprocity" >}} Requests for additional information SHALL
identify the unresolved material issue, actual applicable requirement, evidence already
considered, and why additional information is necessary.

The payer SHALL NOT restart the same resolved issue without new material evidence or an
identified error, demand every unused alternative pathway, or relabel a transport
failure as provider nonresponse.

The provider SHALL NOT conceal material conflicting evidence, fabricate provenance, or
represent a pending submission or review as accepted.

Both parties SHALL respond to material corrections and keep unresolved work and
deadlines visible. A referee applies these duties symmetrically within its scope.

An issue challenge is a linked [REQUEST] or [SUPPLY] item; a formal appeal follows its separately
identified authorized route. An auditable explanation does not require publication of
private model reasoning, unrelated patient records, or unrestricted policy logic.
Evidence and an accountable basis are required within authorized scope.

### Recorded submissions and decisions

A _submission report_ records a transaction already made through an authorized business
process. A _decision report_ relays an outcome already recorded by the authorized
decision process. Creating a context, accepting a message, producing a finding, or
sending one of these reports does not itself perform the external transaction.

{{< requirement "coin-pa-decisions" >}} Business actions SHALL occur only through their
separately authorized processes. A `pa-submission` reports an actual transaction,
evidence, and official submission time. Participants SHALL preserve the actual
transaction reference and timestamp; neither a context confirmation nor a COIN receipt
establishes a filing time.

A `pa-decision` reports the actual decision transaction, deciding authority, per-service
outcome and validity, the relied-upon policy revisions and exact evidence artifact or
source revisions, and relevant issues. Findings use the common assessment model and
remain distinct from decisions.

Approval requires recorded delegation when automated.

When all applicable approval prerequisites and authority are established, the
responsible process SHALL advance to record and communicate the supported approval
within applicable deadlines. It SHALL NOT substitute indefinite clarification or
discretionary review without an actual policy, authority, or operational blocker.

When a different process or personal review must decide, report its actual accepted work
or failed handoff. Supported adverse outcomes remain available under their required
safeguards; unresolved or model-inferred adverse clinical conclusions SHALL NOT
independently create denial.

Reported outcomes are `approved`, `denied`, or `partially-approved`. Preserve approved
scope/quantity and unapproved portions separately. Decision validity is not the
timestamp at which a decision became authoritative.

Required human review SHALL be supported by an actual linked review event, not a name
alone. An administrative missing-document outcome does not prove a clinical fact false.
Sending a question or challenging an outcome does not file an appeal or reverse it.

#### Reporting a recorded submission

After the selected business process records a formal submission, a [SUPPLY] item carries this
report. The date is an illustrative transaction timestamp; no filing clock is inferred
from earlier messages.

```json
{
  "kind": "pa-submission",
  "id": "urn:example:pa-submission:17",
  "version": "1",
  "transaction_ref": "https://example.org/payer/submissions/demo-17",
  "evidence": [
    {
      "message_id": "urn:example:provider:message:signed-order-17",
      "item_id": "signed-order"
    }
  ],
  "submitted_at": "2026-11-16T15:10:00Z",
  "service_lines": ["line-1"]
}
```

#### Reporting an authoritative decision

The authorized payer decision process has recorded an approval, including its scope and
validity. The payer sends this artifact in item `decision-1` of message
`urn:example:payer:message:decision-17`. The fictional outcome is relayed from that
process, not inferred from the earlier disposition.

```json
{
  "kind": "pa-decision",
  "id": "urn:example:pa-decision:17",
  "version": "1",
  "transaction_ref": "https://example.org/payer/decisions/demo-17",
  "authority": {
    "participant": "urn:example:organization:payer",
    "record": "https://example.org/payer/authority/pa-decisions/revisions/1",
    "decided_at": "2026-11-16T15:20:00Z"
  },
  "outcomes": [
    {
      "service_line": "line-1",
      "result": "approved",
      "validity": {"from": "2026-12-01T00:00:00Z", "through": "2026-12-31T23:59:59Z"},
      "approved_scope": "One instance of the fictional DEMO-SERVICE.",
      "quantity": {"value": 1, "unit": "service"}
    }
  ],
  "basis": [
    {"id": "urn:example:requirements:demo-service", "version": "1"},
    {"id": "urn:example:assessment:pa-17-completed", "version": "1"}
  ],
  "issues": [{"message_id": "urn:example:payer:message:issue-17", "item_id": "issue-1"}]
}
```

The decision timestamp identifies when the outcome was recorded; the validity interval
identifies when the approved scope applies. These times serve different purposes.

### Corrections and reconsideration

A _decision-effect report_ explains whether a correction changes reliance on an existing
decision or requires further review. Correcting the conversation's report is distinct
from changing the authoritative decision. The latter requires the authorized business
process and its recorded result.

{{< requirement "coin-pa-corrections" >}} A sender discovering an error SHALL amend its
affected report and notify affected recipients under
[#coin-corrections](../exchange-protocol/index.md#coin-corrections). If the correction
changes the patient, service scope, quantity, dates, or purpose recorded in the context,
participants SHALL confirm a new context with a new URI before ordinary messages use the
changed scope. An [AMEND] item SHALL NOT edit the shared context or agreement in place.

For each potentially affected decision, report a `pa-decision-effect`: `no-effect` with
reasons, `review-pending` with accountable work, or `replaced` with an actual subsequent
decision. Preserve the current authoritative outcome during review. A corrected fact or
amended decision report does not itself revoke or grant authorization. Missing local
supporting evidence may block new reliance without erasing an independently verifiable
recorded fact.

Material corrections propagate through affected findings, issue dispositions, and
recipients, including closed exchanges. Missing or competing revisions pause assessments
and actions that rely on the disputed content while preserving deadlines, unaffected
facts, and urgent routing; a conflict still unresolved at the agreed checkpoint goes to
the agreed reconciliation procedure or the Exchange Protocol's fallback
([#coin-context](../exchange-protocol/index.md#coin-context)). Reusing an expired
interpretation for a new determination requires revalidation; expiry alone does not
revoke an existing outcome.

#### A correction awaiting a decision-effect review

The provider corrects its reported quantity in [AMEND] item `correct-quantity` of message
`urn:example:provider:message:correction-17`. The parties confirm an updated service
context before using the changed quantity. The payer sends this artifact as item
`decision-effect-1` in message `urn:example:payer:message:effect-17` and reports the
associated review work.

```json
{
  "kind": "pa-decision-effect",
  "id": "urn:example:pa-decision-effect:17",
  "version": "1",
  "decision": {
    "message_id": "urn:example:payer:message:decision-17",
    "item_id": "decision-1"
  },
  "amendments": [
    {
      "message_id": "urn:example:provider:message:correction-17",
      "item_id": "correct-quantity"
    }
  ],
  "effect": "review-pending",
  "current_decision": {
    "message_id": "urn:example:payer:message:decision-17",
    "item_id": "decision-1"
  },
  "explanation": "A corrected service quantity requires authorized review. The recorded one-service approval remains the current outcome until that process records a replacement."
}
```

### Deadlines, review, and handoff

Clinical urgency, a formal decision deadline, and a promised response time describe
different obligations. The PA agreement can reference exchange timing policies, but
those policies cannot replace or extend a deadline already established by an applicable
external process. Preliminary policy questions and context setup do not create a filing
date.

{{< requirement "coin-pa-review" >}} Participants SHALL distinguish clinical urgency,
next clinical-action time, formal decision deadline, clarification-answer deadline,
disposition deadline, decision-effect deadline, and review checkpoint. Where a clock
applies, they SHALL retain its authoritative basis, starting event, calendar, interval,
and supporting evidence.

Exchange timing and priority follow the Exchange Protocol's
[deadline rules](../exchange-protocol/index.md#coin-deadlines) and
[priority rules](../exchange-protocol/index.md#coin-priority). This Profile defines
no priority codes or default response interval.

Clinical urgency, processing priority, and established clinical or business deadlines
SHALL NOT be silently substituted for one another. Clarification, handoff, new issues,
context changes, and budget exhaustion SHALL NOT reset existing deadlines.

#### Delegated review

A _review referral_ requests explicitly scoped work from an authorized review service. A
referral SHALL state the material issues, evidence/access limits, required question or
action, receiving service, scope, acceptance status, any applicable timing policy
identified by `timing-policy-version`, established time constraints, and fallback. A
generic request to review a case is not scoped acceptance. Responsibility for the
delegated review work transfers only upon recorded acceptance of the actual scope.

The review service SHALL be covered by a confirmed context before receiving ordinary
messages or patient information. A separate review conversation MAY be used; a
participant change within the original conversation requires a newly confirmed context.

Delegating review does not change the Supplier of an earlier [REQUEST] item; transfer of that
answer duty follows the successor-request rule in
[#coin-handoff](../exchange-protocol/index.md#coin-handoff).

Related accepted review is reused when sufficient; extensions require separate
acceptance. A receipt or queue acknowledgment does not supply a review result. Different
owners or checkpoints remain separate work statuses.

#### Limits on automated follow-up

Participants SHALL agree on a finite automated deficiency-response budget for the case,
counted across issues, channels, and related context revisions or conversations,
followed by accountable handoff or explicit inability to hand off. Starting a new
context or conversation SHALL NOT silently reset that budget.

Urgent routing and independent deadlines continue during ordinary clarification limits.
Software failure is reported as operational recovery, not invented clinical uncertainty
or alleged provider nonresponse.

#### Tracking an accepted review

In a separately confirmed review conversation, the service has explicitly accepted the
payer's [REQUEST] item `review-correction` in message `urn:example:payer:message:review-17`. It
sends this [STATUS] item. The time is an illustrative commitment for its next report, not a
Profile default or an extension of an external deadline.

```json
{
  "item_id": "review-progress",
  "type": "STATUS",
  "scope": "work",
  "state": "in-progress",
  "for_items": [
    {
      "message_id": "urn:example:payer:message:review-17",
      "item_id": "review-correction"
    }
  ],
  "owner": "urn:example:organization:review-service",
  "next_step": "Review the quantity correction and report its effect through the authorized decision process.",
  "due_at": "2026-11-16T15:45:00Z",
  "text": "The review service has explicitly accepted review of line-1. The current approval is unchanged."
}
```

The payer still answers requests addressed to it in the original conversation. A receipt
or this progress report alone does not supply the clinical review result or replace the
decision.

### Audit and protocol assurance

Disclosure is limited by the verified patient or policy scope, permitted purpose, source
permissions, and the recipient's authority. The [Security and Privacy
requirements](../security/index.md) apply to the information collected, exchanged,
retained, and exported.

Retention follows [#coin-retention](../exchange-protocol/index.md#coin-retention). The
agreement should establish periods, permitted uses, deletion and hold arrangements, and
delivery and idempotency guarantee limits. Where it does not, each custodian discloses
its applicable terms before context confirmation. This Profile sets no universal
retention duration. Authorized expiry or deletion is reported as a history limitation,
and audit access does not override current source permissions.

An authorized PA audit uses the Exchange Protocol's audit interaction in a separate
confirmed conversation. Its history includes the applicable patient/service context
definitions, embedded confirmations, agreement and policy references, evidence and
findings, issues and dispositions, recorded submission and decision reports,
corrections, and review work. Missing or restricted records remain visible as authorized
coverage limitations; an audit does not create new chart access or disclose unrelated
patient records.

A _protocol referee_ checks the exchange obligations delegated to it, such as whether an
accepted request received an answer or whether a correction was communicated. It is
distinct from a review service deciding a clinical or administrative question. Its
appointment, access, and powers follow
[#coin-assurance](../exchange-protocol/index.md#coin-assurance); monitoring does not
make it a Supplier for copied requests or grant authority to approve or deny a service.
Both provider and payer duties remain within scope, and absent timing evidence cannot
establish lateness.

### Completion and verification

Conversation completion means that the agreed exchange work has been accounted for. It
does not mean that the provider agrees with the payer, that a service was approved, or
that care has occurred. A complete preparation answer can report unresolved findings or
final inability; a promised review result still outstanding prevents completion of the
exchange that owes it.

{{< requirement "coin-pa-completion" >}} A policy inquiry may finish without a
submission. A preparation task may finish with unresolved findings explicitly handed off
or explained. A decision-reporting exchange is complete only when required
reports/corrections and deliveries are accounted for under the Exchange Protocol. One
service's decided outcome does not finish another service's work. Pending results due
back require waiting; stopped automation preserves unfinished duties. The provider need
not agree with an adverse result for its reporting exchange to complete. Later
corrections remain actionable.

Tests SHALL distinguish formats, actual accepted obligations, evidence support,
authority, and externally recorded outcomes. Simulated PAS approval is not a correctness
oracle. Source-grounded and appropriately qualified review is separate from schema/trace
checks. Model review alone establishes neither clinical accuracy nor full conformance.
Historical studies keep their original versions and grades.

### Examples

The JSON examples use the [HTTP/JSON binding](../http-binding/index.md) and shared
artifact representation. Item and artifact examples omit their containing message
unless stated otherwise. The JSON report examples use the separate fictional
DEMO-SERVICE signed-order case. Its signed-order requirement is not part of the
examplitis Criteria tutorial. All example patient identifiers, service codes, policies,
and transactions are fictional. No example defines a clinical coverage rule or a
regulatory response interval.

The [artifact schemas](../schemas/artifact.schema.json) define the JSON shapes of the
shared and PA reports; their validity does not establish the reported business events.

[REQUEST]: ../exchange-protocol/index.md#item-type-request
[SUPPLY]: ../exchange-protocol/index.md#item-type-supply
[AMEND]: ../exchange-protocol/index.md#item-type-amend
[STATUS]: ../exchange-protocol/index.md#item-type-status
