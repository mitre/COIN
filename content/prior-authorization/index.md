---
title: Prior Authorization Specification
weight: 20
nav_top: true
---

# Prior Authorization Specification

**PA Profile: `https://coin.pages.mitre.org/prior-authorization/`, `profile-version: unified-draft-4`.** This specialization applies the [Base](../base/index.md) in full. It governs information preparation, submissions, findings, and reporting of recorded outcomes. It defines no clinical coverage criteria and grants no medical or administrative decision authority. Example patients and transactions are synthetic. Applicable processes and selected healthcare interfaces remain authoritative.

Labels such as [#coin-pa-scope](#coin-pa-scope) identify PA requirements and link directly to them. The common `#coin-...` requirements remain applicable through the Base. As in the Base, a test, audit, or referee finding cites the label and quotes the sentence it checks. Labels are not message types.

## Conventions

This specialization follows the Base conventions for requirement labels, normative keywords, italicized definitions, and informative examples. COIN fields use explicit names such as `base-spec-version`, `profile-version`, `conversation-agreement-version`, `policy-version`, `artifact-version`, and `priority-vocabulary-version`. The names identify different things: a policy document's `policy-version` is distinct from the `artifact-version` of an assessment that applies it. Selected healthcare interfaces retain their own native field names and meanings.

The JSON examples illustrate logical objects under the revised Base; schemas and bindings need corresponding serialization updates. Item and artifact examples omit their containing message unless stated otherwise. All example patient identifiers, service codes, policies, and transactions are fictional. No example defines a clinical coverage rule or a regulatory response interval.

## Roles and conformance scope

A _provider_ supplies or prepares information about a requested service. A _payer_ supplies applicable requirements and records or reports authorized coverage decisions. An authorized _review service_ accepts explicitly delegated review work. These are workflow roles assigned to actual participants through a confirmed conversation context; the labels alone confer no access or decision authority.

The conformance classes below describe functions an implementation supports, rather than naming the organizations in a conversation. A person, vendor service, or AI-assisted service can act for a participant as an authenticated actor. Requester and Supplier remain the Base roles for individual REQUEST items: either a provider or a payer can ask a question and become its requester.

| Class | Responsibilities |
| --- | --- |
| `pa.prepare` | Discover and interpret scoped requirements; gather authorized evidence; preserve sources, gaps, and findings; prepare the agreed output and accountable handoff. |
| `pa.decisions` | Record or relay actual authorized submissions/decisions and report deficiencies, responses, dispositions, and correction effects. |
| `pa.review` | Accept explicitly scoped delegated review, report work and outcomes, and preserve deadlines and original ownership until acceptance. |

{{< requirement "coin-pa-scope" >}} An implementation SHALL declare the roles/classes it supports and their prerequisites. Preparation completion is not filing, approval, accepted review, or completed review. An implementation claiming only `pa.prepare` SHALL NOT claim decision or review capability unless it separately implements and declares those classes. [Profile metadata](../examples/pa-profile.json) describes the roles and functions available for selection. The agreement and its confirmed contexts establish the selected responsibilities; deployment configuration supplies actual services, authentication, and authority. No universal clinical threshold or automated round count is imposed.

## Agreements and conversation contexts

A PA conversation uses the Base agreement and context objects. The reusable agreement defines provider, payer, and any review-service responsibilities. One agreement revision can cover many prior authorization exchanges, including exchanges between different organizations. Each conversation context names the actual organizations and the patient, coverage, and service scope for that exchange. It does not override the agreement or create a formal submission.

The participant initiating the exchange creates the proposed context, directly or through an authorized coordinator, and obtains its globally unique, resolvable context URI. Each named participant confirms the exact definition, including its assigned role. Confirmations are embedded in the context; a standing arrangement can authorize their automated creation for the covered roles and scope. Ordinary messages begin only after the confirmations have been verified as required by Base [#coin-context](../base/index.md#coin-context).

An agreement SHOULD establish the exchange's answer-clock, retention, and access policies, directly or by fixed reference. The context can inherit them. Omitting those entries from the agreement does not remove authentication checks, custodian disclosures, actual time commitments, or deadlines established by an external PA process. The Base rules for disclosed defaults and disagreements apply when an agreement does not supply a custom procedure.

**Example — A reusable PA agreement (informative).**

This agreement excerpt applies to a class of PA exchanges. It selects this Profile and states role responsibilities without naming a patient, provider organization, or payer organization. The referenced timing policy supplies exchange rules; it does not replace externally established decision deadlines.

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
  "base-spec-version": "unified-draft-4",
  "binding": {
    "id": "urn:coin:binding:http-json",
    "protocol-binding-version": "unified-draft-4"
  },
  "profiles": [
    {
      "id": "https://coin.pages.mitre.org/prior-authorization/",
      "profile-version": "unified-draft-4"
    }
  ],
  "acceptance": "A retained standing arrangement authorizes these roles and permitted case scopes.",
  "timing_policy": {"id": "urn:example:policy:pa-exchange-timing", "timing-policy-version": "1"},
  "reconciliation_procedure": "Escalate unresolved exchange disputes to designated contacts for both roles; pause dependent work and preserve external deadlines."
}
```

**Example — A proposed patient/service context (informative).**

For one exchange, the provider proposes the following context using a URI allocated by the payer's agreed setup service. The service code is fictional. Policy settings are inherited from the agreement, and the listed contacts fill its dispute and escalation responsibilities. The empty confirmation list means this context is still a proposal.

```json
{
  "id": "https://payer.example/coin/contexts/pa-17/revisions/1",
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
    "provider": "mailto:pa-team@provider.example",
    "payer": "mailto:pa-team@payer.example"
  },
  "confirmations": []
}
```

The provider and payer add their verified confirmations to this object before ordinary messages use it. Messages then identify `conversation_id` and reference its URI in `context`, alongside `base-spec-version`. They do not repeat the agreement reference or carry a bare context revision number. A policy-only inquiry instead uses a subject and purpose describing the policy question; it needs no invented patient or submission.

## Patient identity and policy sources

A confirmed provider or payer role identifies who is responsible for the exchange. The receiver still verifies the sending actor's credentials and authority to represent that organization, then checks permission to use the particular patient and service information. A context URI is a lookup reference, not proof of patient identity or permission to read a chart.

{{< requirement "coin-pa-context" >}} Before patient-specific disclosure or assessment, participants SHALL verify patient identity, relevant coverage, service-line identifiers, codes, quantity and dates, acting authority, and permitted purpose against authorized records. These details SHALL be consistent with the confirmed context. An unresolved chart/member match permits only authorized identity clarification, not release of other patient data or assessment based on an assumed match. Clarification SHALL use an appropriately scoped confirmed context and SHALL NOT represent an unverified match as established. General policy questions SHALL NOT require an invented patient or submission. Each service line SHALL remain independently identified. Context URIs SHOULD use opaque case identifiers rather than patient names or member identifiers.

Requirements identify the relevant `policy-version`, effective evaluation date, scope, interpretation authority, and known disclosure limitations. A requirements or interpretation artifact also identifies its own `artifact-version`; that is not the source policy's version. The latest published policy is not necessarily applicable. A questionnaire/checklist is not complete decision policy unless that attributed claim is explicit and supported. Private criteria remain private unless authorized; scope limitations remain visible.

## Preparation and assessment

A _preparer_ collects authorized evidence and explains what it supports and what remains unknown. An _assessment_ records findings against identified requirements. Preparing an assessment does not file a submission or decide coverage. An inaccessible source leaves an evidence gap; it does not show that a patient fails a requirement.

{{< requirement "coin-pa-evidence" >}} The preparer SHALL use authorized sources and preserve observed, reported, and inferred facts separately. Requirements may use native Criteria, CQL, FHIR Questionnaire, other fixed-revision artifacts, or scoped prose. The agreement and selected Profile identify the accepted representations and terminology. Formal queries use the Base `query` object with a declared language, any needed `query-language-version`, and a separate `query_context` identifying the authorized dataset; the message's `context` still identifies the conversation. Supporting documents and images use Base attachments, with their sources, content identity, and descriptive metadata. Findings use the common assessment model; PA findings SHALL report `applicability` separately from `state`. Applicability is `applies`, `does-not-apply`, or `unknown`; state is `satisfied`, `not-satisfied`, or `unresolved`. Unknown applicability SHALL leave state `unresolved`.

Evidence retains patient, episode, service, date, and source-version context. Alternative qualifying pathways remain alternatives. Satisfying one does not require satisfying the unused alternatives. A preferred form, terminology code, or parser limitation SHALL NOT require stronger substantive evidence without a source-based reason. Later delivery, treatment, or claim conditions SHALL NOT silently become approval prerequisites. Adequate new evidence or a repaired technical problem triggers reassessment of the actual blocker.

PA search coverage SHALL identify source locations with `searched`, `not-searched`, `unavailable`, or `unknown` state, `period`, `method`, `gaps`, `data_cutoff`, and `execution_records` referencing retained reads. An index search is not a full record review. A reference to a private chart is not disclosure of its contents. Evidence payloads may summarize or transform retained information into the selected healthcare format; preserve material transformations and their basis.

**Example — An unresolved assessment finding (informative).**

The preparer knows that a fictional signed-order requirement applies to line-1, but cannot retrieve the order. Its retained search coverage records the source as `unavailable` and the failed attempt in an execution record. This assessment is carried in a SUPPLY; it makes no finding that the order is unsigned.

```json
{
  "kind": "assessment",
  "id": "urn:example:assessment:pa-17",
  "artifact-version": "1",
  "requirements": {"id": "urn:example:requirements:demo-service", "artifact-version": "1"},
  "targets": ["signed-order"],
  "findings": [
    {
      "target_id": "signed-order",
      "applicability": "applies",
      "state": "unresolved",
      "explanation": "The order source could not be retrieved; signature status is unknown.",
      "basis": ["urn:example:activity:pa-17:failed-order-retrieval"]
    }
  ],
  "scope": "The fictional signed-order documentation requirement for line-1."
}
```

## Issues, responses, and dispositions

A _deficiency_ identifies a supported shortfall in the submitted material for a stated requirement. A _disposition_ explains what happened to that issue after a response was considered. Neither record substitutes for an actual coverage decision, and a statement of deficiency alone does not create a Base answer duty: the sender issues a linked REQUEST when it needs an answer.

{{< requirement "coin-pa-issues" >}} A deficiency is reported as a `pa-issue` artifact in a SUPPLY identifying the actual shortfall, service scope, policy/requirement basis, and evidence considered. The original item reference identifies the issue. An `about` link alone does not merge issues. When information is requested, include a separate linked REQUEST. An unsupported finding or software failure does not establish a clinical deficiency.

Each provider response substantively addressing an issue, including unsolicited evidence or disagreement, SHALL receive a `pa-disposition` referencing the issue, considered response, result (`resolved`, `maintained`, `withdrawn`, or `review-pending`), and explanation. Mere administrative reports do not by themselves address a clinical shortfall. A maintained issue explains the actual remaining gap after considering the response. New dispositions link predecessors; corrections use AMEND target/previous without requiring redundant contextual links. Review-pending requires accountable STATUS for that actual review.

**Example — A supported documentation issue (informative).**

Later, the order is successfully retrieved and checked. The payer sends this artifact in SUPPLY item `issue-1` of message `urn:example:payer:message:issue-17`. `considered` identifies the provider's submitted order. The requirement and policy are fictional.

```json
{
  "kind": "pa-issue",
  "id": "urn:example:pa-issue:17-order",
  "artifact-version": "1",
  "service_lines": ["line-1"],
  "policy": {"id": "urn:example:requirements:demo-service", "artifact-version": "1"},
  "considered": [{"message_id": "urn:example:provider:message:order-17", "item_id": "order"}],
  "explanation": "The readable submitted order has no signature. The fictional signed-order documentation requirement is not met."
}
```

**Example — Requesting the missing information (informative).**

The payer also sends this separate REQUEST item. Its `about` reference connects it to the reported issue; its accepted delivery creates the supplier's answer duty.

```json
{
  "item_id": "provide-signed-order",
  "type": "REQUEST",
  "about": [{"message_id": "urn:example:payer:message:issue-17", "item_id": "issue-1"}],
  "text": "For line-1, provide a signed order or explain why it cannot be supplied. The submitted unsigned order has already been considered."
}
```

**Example — Disposing of an issue after a response (informative).**

The provider supplies a signed replacement in item `signed-order` of message `urn:example:provider:message:signed-order-17`. After actually reading it, the payer reports the following disposition.

```json
{
  "kind": "pa-disposition",
  "id": "urn:example:pa-disposition:17-order",
  "artifact-version": "1",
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

## Reciprocal accountability

Both parties need to make progress on the same unresolved questions. A payer explains why more information is needed and considers the provider's response. A provider preserves relevant evidence and reports what it has actually submitted or corrected. Protocol assurance applies to both sides and is separate from clinical or administrative decision authority.

{{< requirement "coin-pa-reciprocity" >}} Requests for additional information SHALL identify the unresolved material issue, actual applicable requirement, evidence already considered, and why additional information is necessary. The payer SHALL NOT restart the same resolved issue without new material evidence or an identified error, demand every unused alternative pathway, or relabel a transport failure as provider nonresponse. The provider SHALL NOT conceal material conflicting evidence, fabricate provenance, or represent a pending submission or review as accepted. Both parties SHALL respond to material corrections and keep unresolved work and deadlines visible. A referee applies these duties symmetrically within its scope.

An issue challenge is a linked REQUEST or SUPPLY; a formal appeal follows its separately identified authorized route. An auditable explanation does not require publication of private model reasoning, unrelated patient records, or unrestricted policy logic. Evidence and an accountable basis are required within authorized scope.

## Recorded submissions and decisions

A _submission report_ records a transaction already made through an authorized business process. A _decision report_ relays an outcome already recorded by the authorized decision process. Creating a context, accepting a message, producing a finding, or sending one of these reports does not itself perform the external transaction.

{{< requirement "coin-pa-decisions" >}} Business actions SHALL occur only through their separately authorized processes. A `pa-submission` reports an actual transaction, evidence, and official submission time. Participants SHALL preserve the actual transaction reference and timestamp; neither a context confirmation nor a COIN receipt establishes a filing time. A `pa-decision` reports the actual decision transaction, deciding authority, per-service outcome and validity, the relied-upon `policy-version` values and evidence `artifact-version` or `source-version` values, and relevant issues. The common findings model replaces the earlier separate PA assessment wire format; findings are not decisions.

Approval requires recorded delegation when automated. When all applicable approval prerequisites and authority are established, the responsible process SHALL advance to record and communicate the supported approval within applicable deadlines. It SHALL NOT substitute indefinite clarification or discretionary review without an actual policy, authority, or operational blocker. When a different process or personal review must decide, report its actual accepted work or failed handoff. Supported adverse outcomes remain available under their required safeguards; unresolved or model-inferred adverse clinical conclusions SHALL NOT independently create denial.

Reported outcomes are `approved`, `denied`, or `partially-approved`. Preserve approved scope/quantity and unapproved portions separately. Decision validity is not the timestamp at which a decision became authoritative. Required human review SHALL be supported by an actual linked review event, not a name alone. An administrative missing-document outcome does not prove a clinical fact false. Sending a question or challenging an outcome does not file an appeal or reverse it.

**Example — Reporting a recorded submission (informative).**

After the selected business process records a formal submission, a SUPPLY carries this report. The date is an illustrative transaction timestamp; no filing clock is inferred from earlier messages.

```json
{
  "kind": "pa-submission",
  "id": "urn:example:pa-submission:17",
  "artifact-version": "1",
  "transaction_ref": "https://payer.example/submissions/demo-17",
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

**Example — Reporting an authoritative decision (informative).**

The authorized payer decision process has recorded an approval, including its scope and validity. The payer sends this artifact in item `decision-1` of message `urn:example:payer:message:decision-17`. The fictional outcome is relayed from that process, not inferred from the earlier disposition.

```json
{
  "kind": "pa-decision",
  "id": "urn:example:pa-decision:17",
  "artifact-version": "1",
  "transaction_ref": "https://payer.example/decisions/demo-17",
  "authority": {
    "participant": "urn:example:organization:payer",
    "record": "https://payer.example/authority/pa-decisions/revisions/1",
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
    {"id": "urn:example:requirements:demo-service", "artifact-version": "1"},
    {"id": "urn:example:assessment:pa-17-completed", "artifact-version": "1"}
  ],
  "issues": [{"message_id": "urn:example:payer:message:issue-17", "item_id": "issue-1"}]
}
```

The decision timestamp identifies when the outcome was recorded; the validity interval identifies when the approved scope applies. These times serve different purposes.

## Corrections and reconsideration

A _decision-effect report_ explains whether a correction changes reliance on an existing decision or requires further review. Correcting the conversation's report is distinct from changing the authoritative decision. The latter requires the authorized business process and its recorded result.

{{< requirement "coin-pa-corrections" >}} A sender discovering an error SHALL amend its affected report and notify affected recipients under Base [#coin-corrections](../base/index.md#coin-corrections). If the correction changes the patient, service scope, quantity, dates, or purpose recorded in the context, participants SHALL confirm a new context with a new URI before ordinary messages use the changed scope. An AMEND SHALL NOT edit the shared context or agreement in place. For each potentially affected decision, report a `pa-decision-effect`: `no-effect` with reasons, `review-pending` with accountable work, or `replaced` with an actual subsequent decision. Preserve the current authoritative outcome during review. A corrected fact or amended decision report does not itself revoke or grant authorization. Missing local supporting evidence may block new reliance without erasing an independently verifiable recorded fact.

Material corrections propagate through affected findings, issue dispositions, and recipients, including closed exchanges. Missing or competing revisions pause assessments and actions that rely on the disputed content while preserving deadlines, unaffected facts, and urgent routing; a conflict still unresolved at the agreed checkpoint goes to the agreed reconciliation procedure or the Base fallback ([#coin-context](../base/index.md#coin-context)). Reusing an expired interpretation for a new determination requires revalidation; expiry alone does not revoke an existing outcome.

**Example — A correction awaiting a decision-effect review (informative).**

The provider corrects its reported quantity in AMEND item `correct-quantity` of message `urn:example:provider:message:correction-17`. The parties confirm an updated service context before using the changed quantity. The payer sends this artifact as item `decision-effect-1` in message `urn:example:payer:message:effect-17` and reports the associated review work.

```json
{
  "kind": "pa-decision-effect",
  "id": "urn:example:pa-decision-effect:17",
  "artifact-version": "1",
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

## Deadlines, review, and handoff

Clinical urgency, a formal decision deadline, and a promised response time describe different obligations. The PA agreement can reference exchange timing policies, but those policies cannot replace or extend a deadline already established by an applicable external process. Preliminary policy questions and context setup do not create a filing date.

{{< requirement "coin-pa-review" >}} Participants SHALL distinguish clinical urgency, next clinical-action time, formal decision deadline, clarification-answer deadline, disposition deadline, decision-effect deadline, and review checkpoint. Where a clock applies, they SHALL retain its authoritative basis, starting event, calendar, interval, and supporting evidence. Exchange timing rules MAY be supplied by the confirmed context, its agreement, a selected Profile, or disclosed deployment defaults under Base [#coin-deadlines](../base/index.md#coin-deadlines). A selected PA domain vocabulary identifies its `priority-vocabulary-version`, any default, and its mapping to response, progress, and escalation rules; this Profile specifies no priority values. Base `priority` and `timing_policy` references do not require a due timestamp on every message. Without an applicable rule or explicit commitment, no clarification-answer deadline is implied; the answer duty and progress requirements remain. Clinical urgency, processing priority, and established clinical or business deadlines SHALL NOT be silently substituted for one another. Clarification, handoff, new issues, context changes, and budget exhaustion SHALL NOT reset existing deadlines.

A _review referral_ requests explicitly scoped work from an authorized review service. A referral SHALL state the material issues, evidence/access limits, required question or action, receiving service, scope, acceptance status, any applicable timing policy identified by `timing-policy-version`, established time constraints, and fallback. A generic request to review a case is not scoped acceptance. Responsibility for the delegated review work transfers only upon recorded acceptance of the actual scope. The review service SHALL be covered by a confirmed context before receiving ordinary messages or patient information. A separate review conversation MAY be used; a participant change within the original conversation requires a newly confirmed context. Delegating review does not change the Supplier of an earlier REQUEST; transfer of that answer duty follows the successor-request rule in Base [#coin-handoff](../base/index.md#coin-handoff). Related accepted review is reused when sufficient; extensions require separate acceptance. A receipt or queue acknowledgment does not supply a review result. Different owners or checkpoints remain separate work statuses.

Participants SHALL agree on a finite automated deficiency-response budget for the case, counted across issues, channels, and related context revisions or conversations, followed by accountable handoff or explicit inability to hand off. Starting a new context or conversation SHALL NOT silently reset that budget. Four rounds is a historical experimental choice, not a Base or universal PA constant. Urgent routing and independent deadlines continue during ordinary clarification limits. Software failure is reported as operational recovery, not invented clinical uncertainty or alleged provider nonresponse.

**Example — Tracking an accepted review (informative).**

In a separately confirmed review conversation, the service has explicitly accepted the payer's REQUEST `review-correction` in message `urn:example:payer:message:review-17`. It sends this STATUS. The time is an illustrative commitment for its next report, not a Profile default or an extension of an external deadline.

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

The payer still answers requests addressed to it in the original conversation. A receipt or this progress report alone does not supply the clinical review result or replace the decision.

## Audit and protocol assurance

An authorized PA audit uses the Base audit interaction in a separate confirmed conversation. Its history includes the applicable patient/service context definitions, embedded confirmations, agreement and policy references, evidence and findings, issues and dispositions, recorded submission and decision reports, corrections, and review work. Missing or restricted records remain visible as authorized coverage limitations; an audit does not create new chart access or disclose unrelated patient records.

A _protocol referee_ checks the exchange obligations delegated to it, such as whether an accepted request received an answer or whether a correction was communicated. It is distinct from a review service deciding a clinical or administrative question. Its appointment, access, and powers follow Base [#coin-assurance](../base/index.md#coin-assurance); monitoring does not make it a Supplier for copied requests or grant authority to approve or deny a service. Both provider and payer duties remain within scope, and absent timing evidence cannot establish lateness.

## Completion and verification

Conversation completion means that the agreed exchange work has been accounted for. It does not mean that the provider agrees with the payer, that a service was approved, or that care has occurred. A complete preparation answer can report unresolved findings or final inability; a promised review result still outstanding prevents completion of the exchange that owes it.

{{< requirement "coin-pa-completion" >}} A policy inquiry may finish without a submission. A preparation task may finish with unresolved findings explicitly handed off or explained. A decision-reporting exchange is complete only when required reports/corrections and deliveries are accounted for under the Base. One service's decided outcome does not finish another service's work. Pending results due back require waiting; stopped automation preserves unfinished duties. The provider need not agree with an adverse result for its reporting exchange to complete. Later corrections remain actionable.

Bindings identify each selected `healthcare-interface-version` and preserve that interface's native meanings. These selections are separate from `base-spec-version`, `profile-version`, and `protocol-binding-version`. CRD may discover requirements; DTR may collect documentation; CDex may exchange supporting information; PAS may record authorization transactions. Selection of this Profile does not establish an implemented mapping or pharmacy ePA capability.

Tests SHALL distinguish formats, actual accepted obligations, evidence support, authority, and externally recorded outcomes. Simulated PAS approval is not a correctness oracle. Source-grounded and appropriately qualified review is separate from schema/trace checks. Model review alone establishes neither clinical accuracy nor full conformance. Historical studies keep their original versions and grades.
