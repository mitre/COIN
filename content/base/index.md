---
title: Base Specification
weight: 10
nav_top: true
---

# Base Specification

**Base specification version (`base-spec-version`): `unified-draft-4`.** This page defines the common contract that every COIN binding and Profile builds on.

## Conventions

Version fields name what they describe: for example, `base-spec-version`, `conversation-agreement-version`, `protocol-binding-version`, and `timing-policy-version`. There is no generic `version` field. Each context revision is identified by its own resolvable URI rather than by a separate revision number.

A term is italicized where it is defined, including in the Terms table. Later uses need not be italicized. Field names and literal values use code formatting.

Uppercase [BCP 14](../status/index.md#normative-references) keywords state normative obligations, recommendations, and permissions. A requirement label can apply to several paragraphs, lists, or tables. All associated obligations apply, including those in later paragraphs or tables. The definitions in [Terms](#terms) and tables incorporated by a requirement are also normative. Explanatory prose is informative. Examples and diagrams are always informative, even when they quote requirement words. Each binding defines how to represent this logical model. Changes to its logical fields require corresponding updates to the [HTTP/JSON binding](../http-binding/index.md) and its schemas.

JSON examples illustrate the logical objects. Examples identify when they show a complete message, a proposed context, an item, or a field excerpt. The surrounding requirements apply to omitted enclosing fields. An implementation also verifies the evidence references illustrated in the examples.

Labels such as [#coin-amend](#coin-amend) are stable, descriptive identifiers. A test, audit, or referee finding cites the label and quotes the sentence it checks. Labels are not message types or message fields. Common requirements use `#coin-...`. Each Profile assigns identifiers to its own requirements.

## Terms

| Term | Definition |
| --- | --- |
| _Participant_ | An accountable party in whose name messages are sent and received. |
| _Actor_ | A person or service acting for a participant under that participant's authority. |
| _Sender_ / _Recipient_ | The participant sending a message and the participant to whom that message is addressed. These roles apply to the whole message. |
| _Requester_ / _Supplier_ | For a particular REQUEST item, the participant that asked the question and the recipient obligated to answer it. The original Supplier retains its answer duty when it delegates work. Transferring that duty requires a successor REQUEST under [#coin-handoff](#coin-handoff). Either participant can ask a question and become the Requester for that item. |
| _Workflow role_ | A continuing responsibility defined by an agreement or Profile, such as reviewing records. The conversation context records which participant fills each role. A workflow role does not change the obligations attached to individual message items. |
| _Conversation agreement_ | Reusable rules defining participant roles and their obligations. |
| _Conversation context_ | A versioned object shared by a conversation's participants that identifies the governing agreement revision, assigns participants to its roles, and specifies the conversation's subject and purpose. |
| _Required meaning_ | An interpretation that this Base, the agreed binding, or a Profile or capability version selected in the conversation agreement makes mandatory. A sender cannot make meaning required by adding a field, key, or flag on its own. |
| _Acceptance_ | A recipient's durable storage of a whole message and its included file bytes, with assumption of processing responsibility, reported by an `accepted` RECEIPT. |
| _Answer duty_ | The supplier's obligation, created by acceptance of a REQUEST, to deliver a linked SUPPLY to the requester. |
| _Effective deadline_ | A due time established by an applicable agreed timing policy or an explicit time commitment. No effective deadline is implied when neither establishes one. |
| _Checkpoint_ | A _history checkpoint_ identifies exactly which retained records are covered. A _work checkpoint_ identifies the time or event at which a stated follow-up is due. |
| _Material_ | Capable of changing a reasonable recipient's interpretation, an obligation or deadline, a finding, or a business action. |
| _Consequential_ | Describes a material error that has been, or is likely to be, relied on, forwarded, or used in a finding or business action. |
| _Accountable recovery_ | Recovery that meets [#coin-pending](#coin-pending): an owner, next action, checkpoint, and escalation. |

## Scope and composition

COIN supports natural language, formal queries, structured values, and files. It governs accountable information exchange. A _Profile_ defines any business process, domain-specific decision, filing, or other external action, and can assign workflow roles such as Preparer or Evaluator. Baseline exchange requires no domain Profile, Criteria representation, or AI implementation.

{{< requirement "coin-spec-alignment" >}} Before processing, participants SHALL agree on the `base-spec-version`, protocol binding and its `protocol-binding-version`, and any Profiles and required capabilities. A recipient SHALL reject, before acceptance, a message whose required meaning it does not support. A Profile MAY add duties, narrower formats, and required capabilities, but SHALL NOT weaken a Base meaning. Every implementation SHALL support the five item functions, authorized history recovery, and the audit interaction. Support for individual file formats, query languages, and requirements representations is determined by the selected binding, Profiles, and required capabilities.

## Conversation agreement

A _conversation agreement_ defines rules for a type of conversational exchange in terms of participant roles. The same agreement revision can govern many conversations involving the same or different participants. A _conversation context_ is the record that binds a conversation to an agreement revision and assigns participants to its roles. It also records the subject and purpose of that conversation. It is distinct from the _protocol binding_, such as HTTP/JSON, which defines how messages are encoded and delivered.

Participants can accept an agreement through a standing arrangement covering many conversations. They do not need to negotiate or copy the agreement for each new conversation. Its roles describe continuing responsibilities in the exchange. The [Terms](#terms) explain the separate roles attached to messages and items.

A _reconciliation procedure_, when agreed, is the process for handling disagreements that the participants cannot resolve themselves. It specifies which roles review those disagreements, when escalation occurs, and whether affected work waits or stops while resolution is pending. The conversation context identifies the people or services filling those responsibilities. The requirement below provides a fallback when no such procedure is agreed. See the [implementer checklist](../implementer-guide/index.md).

The agreement needs enough information for participants to apply the same rules. It can refer to rules already defined in a selected Profile, binding, or retained policy instead of repeating them. Descriptive metadata and procedures tailored to a particular exchange are useful, but need not all be present in every agreement.

{{< requirement "coin-context" >}} A conversation agreement SHALL define the participant roles to which its obligations apply and record its identifier, fixed `conversation-agreement-version`, selected `base-spec-version`, and selected protocol binding and `protocol-binding-version`. If Profiles or additional capabilities are selected, the agreement SHALL identify each with its `profile-version` or `capability-version`, respectively. An agreement SHALL identify its publisher or maintaining authority and describe the subjects and purposes for which it is intended.

A conversation agreement SHOULD establish the applicable answer-clock rules and retention and access policies, either directly or through references to fixed revisions of retained rules.

An agreement SHOULD define a reconciliation procedure for unresolved disagreements. It SHOULD identify the lifecycle declaration authority and human escalation route, directly or by reference. If the agreement omits the latter two, participants SHALL use the declaration authority and human escalation route established through the binding's deployment configuration. If no reconciliation procedure has been agreed, participants SHALL record the unresolved disagreement, pause work that relies on resolving it, and escalate through that human route. Existing duties and deadlines remain in force throughout escalation. Escalation leaves each participant's established decision-making authority unchanged.

A referee MAY be required or appointed. If one is used, the agreement SHALL identify the required powers and limits, directly or through a fixed reference, and the conversation context SHALL identify the actual appointment. Advertising capabilities alone does not establish agreement.

**Example — Reusable agreement (informative).**

This inventory-exchange agreement defines obligations by role and can govern many conversations. The JSON representation and policy values illustrate choices made for this agreement. Participants select the serialization and timing rules appropriate to their exchange.

```json
{
  "id": "urn:example:agreement:inventory-exchange",
  "conversation-agreement-version": "1",
  "authority": "urn:example:authority:inventory-exchange-policy",
  "scope": "Exchange warehouse inventory records and explain stock-count discrepancies.",
  "roles": {
    "record-holder": "Supply inventory records and explain discrepancies.",
    "record-reviewer": "Review records and identify discrepancies needing explanation."
  },
  "acceptance": "Authorized representatives accept this revision for their roles and scope through a retained standing arrangement.",
  "base-spec-version": "unified-draft-4",
  "binding": {
    "id": "https://coin.pages.mitre.org/http-binding/",
    "protocol-binding-version": "unified-draft-4"
  },
  "profiles": [],
  "required_additional_capabilities": [],
  "timing_policy": {
    "id": "urn:example:timing-policy:inventory-exchange",
    "receipt": "Return required receipts within 60 seconds of authorized delivery.",

    "answer": "Deliver an answer or final explicit inability within 2 hours of REQUEST acceptance.",
    "retry": "Without a receipt, retry at 60 and 120 seconds after delivery, then escalate.",
    "missed_checkpoint": "Notify the designated human contacts immediately and keep outstanding duties and deadlines in force.",
    "priority": "The same timing rules apply to all requests. No priority vocabulary is selected."
  },
  "access": "Limit access to assigned participants and their authorized actors for the stated purpose. Verify attachment, metadata, and audit permissions separately.",
  "retention": {
    "period": "Retain messages, receipts, included bytes, agreement revisions, context, and idempotency records for 30 days after completion or stopping.",
    "permitted_use": "The exchange purpose and authorized audit.",
    "expiry": "Delete at expiry unless an authorized hold applies. Delivery, idempotency, and complete-history guarantees end at expiry. Retain limitation records where permitted."
  },
  "declaration_authority": "Either role may declare lifecycle state, subject to Base checkpoint and receipt requirements.",
  "reconciliation_procedure": {
    "trigger": "A disagreement remains unresolved 15 minutes after it is recorded.",
    "reviewers": "Escalate to the dispute lead designated for each role in the conversation context.",
    "while_pending": "Continue unaffected work while pausing work that relies on the disputed content. Existing deadlines remain in force.",
    "resolution": "Record the agreed resolution and notify affected recipients of any correction.",
    "unresolved": "After 1 hour of review without resolution, report affected work as stopped, identify unmet obligations and recovery options, and notify both human contacts. Obligations remain outstanding."
  },
  "human_escalation_route": "Each role designates a dispute lead and a human operations contact in the conversation context. Use the operations contacts for missed checkpoints and failed delivery.",
  "referee": "None designated."
}
```

For each conversation, the retained context identifies the organizations filling the roles, their designated contacts, the particular warehouse and purpose, and evidence of acceptance. Those assignments can change between conversations without changing this agreement.

### Conversation context

The _conversation context_ is an explicit data object applying the rules of a conversation agreement to one conversation. It contains the participants, role assignments, subject, purpose, and a `confirmations` list showing their acceptance. The _context definition_ consists of all its fields except `confirmations`. Each revision has its own globally unique, resolvable URI in `id`, identifying that exact context definition. The agreement reference records the selected `conversation-agreement-version` alongside the agreement identifier. A changed context definition receives a new revision and a new `id`. Further confirmations of the existing definition accumulate under its existing identifier.

The _initiator_ is the participant starting the conversation. It creates the initial context by selecting an agreement revision, assigning a conversation identifier and a resolvable context identifier, naming the proposed participants and roles, and filling in the conversation's subject, purpose, and required contacts. A person or service acting for the initiator can prepare it, as can an explicitly authorized coordinator. The initial `confirmations` list is empty until acceptance is recorded. Creating the proposal does not authorize the initiator to accept assignments for other participants.

The context `id` SHALL be sufficient for an authorized participant to retrieve that exact revision through a mechanism defined by the binding. Lookup SHALL NOT require a separate conversation identifier or revision number. Retrieval SHALL return an object whose `id` matches the requested URI and whose context definition remains fixed. It MAY include additional valid confirmations collected since an earlier retrieval. The URI SHALL NOT silently select a newer context definition. Authentication and access restrictions still apply, and authorized expiry or deletion is handled under the retention rules below.

The initiator sends the proposed context to the named participants using the binding's authenticated setup mechanism. Confirmations are collected inside that object, and the completed context is distributed to all participants. Each retains a copy containing the same definition and the confirmations needed to verify its acceptance. A shared service can perform this distribution, but no central database is required. Private access policies, credentials, and internal notes remain separate.

For example, a context for warehouse 17 names Alpha and Beta, assigns Alpha to `record-holder` and Beta to `record-reviewer`, and references revision `1` of the inventory agreement. Those assignments start as a proposal. They become effective only when all named participants have confirmed that exact context revision. Putting Beta's name beside a role does not by itself assign Beta any obligations.

#### Properties

The agreement can cover a class of exchanges, while the context identifies the particular exchange. For example, the inventory agreement covers warehouse stock records and discrepancy review. A context selects warehouse 17 and the stock counts being reconciled. These are selections within the agreement's scope, not overrides. If the agreement already fixes the exact subject or purpose, the context can inherit that value instead of repeating it.

The following table distinguishes required, recommended, and conditional context fields. A binding SHALL define their encoding, including how references identify fixed revisions. A recommended field can be omitted without weakening the required checks or confirmation process. Policy entries can be supplied by the referenced agreement rather than repeated in each context.

| Field | Requirement | Contents |
| --- | --- | --- |
| `id` | SHALL include | A globally unique absolute URI identifying and locating this exact context revision through the binding's authenticated retrieval mechanism. A different context definition requires a new URI. |
| `conversation_id` | SHALL include | The identifier of the one conversation governed by this context. |
| `agreement` | SHALL include | The identifier and fixed `conversation-agreement-version` of the reusable conversation agreement. |
| `participants` | SHALL include | The identities of all participants whose confirmation is required. |
| `role_assignments` | SHALL include | Each agreement role and the participant identifiers assigned to it. Every assignee is listed in `participants`, and the assignments satisfy the agreement's role requirements. |
| `subject` | SHALL identify | The particular subject within the agreement's scope. Inherit it through the agreement reference when that agreement fixes the exact value. Otherwise record it in the context. |
| `purpose` | SHALL identify | The purpose selected for this conversation within the agreement's permitted purposes. Inherit it through the agreement reference when that agreement fixes the exact value. Otherwise record it in the context. |
| `timing_policy` | SHOULD identify | The applicable answer-clock rules, directly or through a policy identifier |
| `retention_policy` | SHOULD identify | The applicable retention rules, supplied directly, by a policy identifier with `retention-policy-version`, or through inheritance from the referenced agreement. |
| `access_policy` | SHOULD identify | The applicable access rules, supplied directly, by a policy identifier with `access-policy-version`, or through inheritance from the referenced agreement. |
| `contacts` | SHALL include when specific contacts are required | The people or services designated for required review and escalation responsibilities. A fixed reference to retained standing arrangements or binding-defined deployment configuration can supply these details. |
| `referee` | SHALL include when one is appointed | The appointed referee and the fixed reference defining its authority. Omit this field when none is appointed. |
| `previous` | SHALL include for a change | The URI identifying the preceding context revision. Omit this field for the initial revision. |
| `confirmations` | SHALL include | A list of the participants' verifiable acceptances of this exact context definition and revision. The list starts empty and contains all required valid acceptances before the context takes effect. |

The context's subject and purpose SHALL remain within the restrictions of the referenced agreement and selected Profiles. A context MAY inherit either value through its fixed agreement reference only when that agreement specifies the value unambiguously. In all other cases, the context SHALL record it explicitly. Confirming a context SHALL NOT override an agreement restriction or grant additional access permissions.

**Example — Proposed conversation context (informative).**

Beta starts a conversation under the inventory agreement, obtains a context URI from Alpha's agreed setup service, and prepares this proposal. Policy settings are inherited from the agreement. The empty `confirmations` list means ordinary messages cannot yet use it. Identifiers and contact addresses are illustrative.

```json
{
  "id": "https://alpha.example/coin/contexts/inventory-17/revisions/1",
  "conversation_id": "urn:example:conversation:inventory-17",
  "agreement": {
    "id": "urn:example:agreement:inventory-exchange",
    "conversation-agreement-version": "1"
  },
  "participants": ["urn:example:organization:alpha", "urn:example:organization:beta"],
  "role_assignments": {
    "record-holder": ["urn:example:organization:alpha"],
    "record-reviewer": ["urn:example:organization:beta"]
  },
  "subject": "Warehouse 17 stock counts.",
  "purpose": "Reconcile stock-count discrepancies.",
  "contacts": {
    "record-holder": {
      "review": "mailto:review@alpha.example",
      "escalation": "mailto:operations@alpha.example"
    },
    "record-reviewer": {
      "review": "mailto:review@beta.example",
      "escalation": "mailto:operations@beta.example"
    }
  },
  "confirmations": []
}
```

#### Confirmations within the context

A _confirmation_ is an entry in `confirmations` recording a participant's acceptance of the context definition, including its role assignment and the referenced agreement. It is not merely a receipt for the proposal. Acceptance can be explicit or supplied automatically under a standing arrangement that authorizes this participant assignment and scope. No separate manual negotiation is needed when that authority already exists, but the context still contains evidence of it.

Each confirmation SHALL contain the following fields:

| Field | Contents |
| --- | --- |
| `participant` | The participant whose acceptance is being recorded. |
| `actor` | The person or service authorized to confirm on that participant's behalf. |
| `confirmed_at` | When the confirmation was issued. |
| `basis` | Whether acceptance is explicit or authorized by a standing arrangement. For the latter, identify the arrangement and its fixed `standing-arrangement-version`. |
| `evidence` | Verifiable evidence, defined by the binding, authenticating the participant and actor and binding their acceptance to this conversation identifier, context `id`, and exact context definition. The evidence also protects the other confirmation fields against alteration. It can contain a signed acceptance or refer to a retained authenticated setup record. Credentials and secrets remain outside this evidence. |

The binding SHALL define how confirmation evidence is produced and verified. A confirmation SHALL cover the context definition with the entire `confirmations` list excluded. This lets participants accept the same definition without depending on the order in which confirmations arrive or on confirmations that do not yet exist. Adding confirmations SHALL NOT change that definition or its `id`. Existing confirmations SHALL NOT be changed or discarded to conceal disagreement or prior acceptance.

**Example — One embedded confirmation (informative).**

Alpha adds the following entry to the context's `confirmations` list. The binding verifies the referenced authenticated setup record to establish that Alpha accepted the context URI and exact definition above.

```json
{
  "participant": "urn:example:organization:alpha",
  "actor": "urn:example:alpha:service:inventory",
  "confirmed_at": "2026-11-16T14:55:00Z",
  "basis": "explicit",
  "evidence": {
    "authenticated_setup_record": "https://alpha.example/setup/acceptances/inventory-17"
  }
}
```

Beta also supplies its own verified confirmation. Only after both entries have been collected and verified can the participants use this context for ordinary messages. Neither entry changes the context URI.

#### Creation, distribution, and role assignment

The initiator prepares and sends the proposal. As each participant accepts its assignment, its confirmation is added. The initiator or authorized coordinator assembles and distributes the completed context. This setup happens before ordinary messages are accepted in the conversation. The steps are:

1. The initiator SHALL create the initial context, allocate its conversation identifier and globally unique context `id` (or obtain them from the binding's setup service), make the context retrievable by that URI, and send the same proposed definition to every named participant through authenticated setup. It MAY include its own valid confirmation before sending the proposal.
2. Each named participant SHALL check the proposed agreement, participants, role assignments, subject, purpose, and required contacts before confirming. Its acceptance SHALL be recorded in the context's `confirmations` list by an authorized actor. The initiator or coordinator MAY add an entry for another participant only when it holds verifiable acceptance or explicit delegated authority covering that assignment and scope. Merely naming a participant grants no authority to accept for it.
3. The initiator or authorized coordinator SHALL collect the confirmations without changing the definition and distribute the context containing the complete confirmation list to every participant. A rejected, unanswered, or conflicting proposal SHALL NOT be treated as accepted. A transport receipt alone does not confirm a role assignment.
4. Role assignments become effective only when every named participant has a valid confirmation in the context for the same definition and revision. Before accepting the first ordinary message, each recipient SHALL verify and retain that completed context and the referenced agreement. A standing arrangement MAY authorize automated confirmations for assignments within its defined roles and scope. Each assignment still needs a valid confirmation of its particular context.

A binding SHALL provide at least one authenticated way to send proposed contexts, return confirmations for inclusion in them, distribute completed contexts, and retrieve retained revisions. This MAY use configuration, a provisioning interface, or a setup interaction defined by the binding. These operations do not introduce a sixth COIN item type. A deployment SHALL specify where its participants send setup requests, how the initiator or coordinator is authorized, and where established contexts can be retrieved.

#### Use, changes, and retention

Every message SHALL identify `conversation_id` and carry a `context` reference containing the URI from the governing context's `id` field. The recipient uses that URI to retrieve the exact context revision and its agreement reference. The URI supplies the complete lookup reference. Before acceptance, the recipient SHALL retrieve that context or use a verified retained copy, verify its confirmations and referenced agreement, and check that its `id` matches the reference, that the message's `base-spec-version` is the one selected by that agreement, and that its conversation identifier, participant assignments, subject, and purpose match the message. If the context cannot be verified, the message SHALL be rejected before any item takes effect. A reference does not establish confirmation or grant access. The arrival of a message SHALL NOT create or confirm a context implicitly.

Changing the context definition, including participants, role assignments, subject, purpose, or agreement revision, SHALL create a new context revision with a new globally unique, resolvable `id`. All participants in the preceding revision and the proposed revision SHALL confirm the change. Their confirmations SHALL identify the revision being replaced and establish the transition: which new messages may use the new revision and how outstanding work and messages under the old revision will be handled. A rejected or incomplete change leaves the existing revision in force. The participants SHALL explicitly confirm the chosen revision when proposals compete. Arrival order and timestamps SHALL NOT establish which proposal governs.

Messages keep their original context references. A new context revision SHALL NOT rewrite earlier assignments, discharge earlier obligations, or silently reset clocks or expand permissions. Any transfer of an existing REQUEST's answer duty follows [#coin-handoff](#coin-handoff), independently of the role assignment. Participants SHALL retain complete context revisions, including their embedded confirmations, and transition records with the conversation history under the applicable disclosed retention and access rules ([#coin-retention](#coin-retention)), and provide them in authorized audits. Authorized expiry or deletion SHALL be reported as a history gap, not as proof that no context or assignment existed.

### Example — Referencing the context in a message (informative)

The following message excerpt references the URI identifying one confirmed context revision. Retrieving that URI provides the context definition, embedded confirmations, and governing agreement reference. Other required message fields are omitted.

```json
{
  "base-spec-version": "unified-draft-4",
  "conversation_id": "urn:example:conversation:inventory-17",
  "context": "https://alpha.example/coin/contexts/inventory-17/revisions/1"
}
```

## Authentication and authorization

An agreed role assignment records a participant's responsibilities, but the receiver still needs to verify who actually sent a message and what that party may do. _Authentication_ verifies the identity of the person or service communicating. _Authorization_ determines whether it may represent the named participant and perform a particular operation on particular information.

The conversation context supplies the agreed participant assignments and scope. The deployment uses the binding's credential checks together with trusted delegation records and access policies. The checks below connect the authenticated person or service to the participant named in the message and to its permissions for this conversation. A role assignment alone grants no access.

{{< requirement "coin-auth" >}} Before accepting a message, the recipient SHALL perform the identity, representation, and conversation checks in the table below. Before retrieving, using, or disclosing information, the participant performing that operation SHALL also perform the permission check.

| Check | What is verified | Source used for verification |
| --- | --- | --- |
| Identity | The sending service or person is who it claims to be. | Credentials verified using the binding's authentication mechanism. A message identifier or `sender` field alone is not proof. |
| Representation | The authenticated service or person is authorized to act for the named sending participant. Any declared `actor` is consistent with that identity. | Trusted delegation or registration records identifying whom the actor represents. |
| Conversation | The context URI identifies the confirmed definition for this conversation. The message uses its selected `base-spec-version`, participants, subject, and purpose, and the assignments satisfy the agreement's roles. | The exact context definition, its embedded confirmations, and the referenced agreement. |
| Permission | The actor is allowed to perform this operation on this information for this purpose. | The applicable access policy, evaluated for the authenticated actor, represented participant, operation, information, and conversation purpose. |

A binding SHALL specify how credentials are verified and mapped to identities. A deployment SHALL configure the trusted credential sources, delegation or registration records, and access policies used for these checks. The recipient SHALL reject a message whose identity, representation, or conversation check fails, using the binding's rejection or error response without disclosing protected information. Before accepting a message, it SHALL also verify that the sender is permitted to send that message for the conversation.

A participant SHALL NOT perform an operation when the permission check fails or cannot be completed. Permission to ask for information does not establish permission to receive it. If an accepted request cannot be fulfilled because access is withheld, the supplier SHALL explain the access limitation in its answer. It SHALL NOT retroactively revoke acceptance or report the information as absent. Access to an item's text does not establish access to its attachments or metadata.

When an actor, represented participant, conversation scope, or relevant authorization changes, the participant SHALL repeat the affected checks before further operations. While verification is unresolved, only authorized clarification MAY proceed. A binding SHALL define how a deployment publishes its limits, retention defaults, and human escalation route. The applicable timing and retention rules are determined under [#coin-deadlines](#coin-deadlines) and [#coin-retention](#coin-retention).

## Messages and references

A _conversation_ groups related messages. A _message_ contains individually identified items, in any combination of the five functions.

| Item type | Meaning |
| --- | --- |
| `REQUEST` | Ask for one tracked information need. |
| `SUPPLY` | Provide requested or unsolicited information. |
| `AMEND` | Correct, replace, or retract the sender's earlier content. |
| `STATUS` | Report work progress or conversation lifecycle. |
| `RECEIPT` | Report durable acceptance or pre-processing rejection of a message. |

Logical message fields are `base-spec-version`, `message_id`, `conversation_id`, `context` (the URI identifying the governing context revision), `sender`, `recipient`, optional `actor`, `sent_at`, `subject`, `purpose`, and `items`. Shared item fields are `item_id`, `type`, optional contextual `about`, and optional `attachments`. The binding defines their exact types and identity namespaces. The message repeats the `subject` and `purpose` values established by its referenced context unchanged. An item's `about` can identify a narrower topic within the established scope. A different subject or purpose outside that scope requires a newly confirmed context before ordinary messages use it.

**Example — A message containing a REQUEST (informative).**

After both participants confirm the context, Beta sends this message to Alpha. The envelope identifies the conversation and participants. Within it, the item identifies the particular question. Other item examples below omit the enclosing message fields.

```json
{
  "base-spec-version": "unified-draft-4",
  "message_id": "urn:example:beta:message:stock-question-17",
  "conversation_id": "urn:example:conversation:inventory-17",
  "context": "https://alpha.example/coin/contexts/inventory-17/revisions/1",
  "sender": "urn:example:organization:beta",
  "recipient": "urn:example:organization:alpha",
  "sent_at": "2026-11-16T15:00:00Z",
  "subject": "Warehouse 17 stock counts.",
  "purpose": "Reconcile stock-count discrepancies.",
  "items": [
    {
      "item_id": "stock-question",
      "type": "REQUEST",
      "text": "How many units of ITEM-42 are recorded for warehouse 17?"
    }
  ]
}
```

{{< requirement "coin-identity" >}} A message SHALL contain one or more items whose identifiers are unique within the message. A message identifier SHALL name its assigning authority and identify immutable content: an exact retry keeps the identifier and `sent_at`, and any changed content, including a repair after rejection, SHALL use a new identifier. An item reference SHALL identify `message_id` and `item_id`, and SHALL also identify `attachment_id` for an attachment, the amendment for amended content, and a fixed `artifact-version` for an artifact reference. A reference grants no access.

{{< requirement "coin-references" >}} Participants SHALL preserve references exactly and keep their role distinct: context, evidence, an answered request, or an issue. Participants SHALL resolve the items in one message together, using the references between them to determine dependencies. The order of items in the list has no effect on those dependencies. A reference that cannot be resolved SHALL be recorded as unresolved and handled by authorized retrieval or accountable recovery. Dependent reliance SHALL wait, and a reference still unresolved at its recovery checkpoint SHALL follow the agreed reconciliation procedure or the fallback in [#coin-context](#coin-context). References of known contradictory types are unsupported required meaning.

A participant may receive a copy for monitoring or historical review without being asked to act on the items it contains. The copy provides evidence for inspecting the original exchange. Its requests and duties remain attached to the original delivery.

{{< requirement "coin-observation" >}} Monitoring copies and historical exports SHALL be marked as evidence, not as newly delivered actionable items. They create no supplier duty or item effects for an observer. A message actually addressed to an intermediary has its ordinary effects.

## REQUEST and SUPPLY

A request creates an obligation to answer when its message is accepted. The answer can provide the information, provide only part of it with follow-up, or explain that it cannot be supplied. Acceptance of the request does not guarantee that the requested information exists or can be disclosed.

A REQUEST asks for one information need in readable `text`. It can carry a `priority` ([#coin-priority](#coin-priority)), a `timing_policy` reference, a requested `due_at` time, and at most one structured `query`, `audit`, or `operation`. A policy reference identifies the policy and its `timing-policy-version`. A selected Profile or capability defines the name, arguments, and expected report for an `operation`. The effective policy is selected through the confirmed context and its agreement, or through deployment defaults disclosed under [#coin-deadlines](#coin-deadlines). A request identifies the applicable policy. Replacing it requires an agreed policy change.

A SUPPLY that answers carries `answers` (exact request references) and `completeness`: `complete`, `partial`, or `unavailable`. For unsolicited information, omit both fields. `text` is present when there is no `data`, for `partial` or `unavailable` answers, and whenever qualifications are needed. A `complete` answer claims that the need is answered. Certainty and requester satisfaction require separate evaluation. Optional `gap_reasons` codes the causes of a gap. _Answer completeness_ describes how much of the request was answered. A _finding_ describes what the evidence supports. An _issue disposition_ records how a concern was handled. A _business outcome_ records an external result. A complete answer can report an unfavorable finding or outcome. Requirements, evidence, and findings use the [shared artifact rules](../evidence/index.md).

{{< requirement "coin-answers" >}} Each REQUEST SHALL state the need and its boundaries in readable `text`, and any structured form SHALL express the same need. Needs with separate suppliers, deadlines, or tracking SHALL be separate REQUEST items. Acceptance creates the supplier's answer duty, which is discharged only by a linked SUPPLY delivered to the requester. The duty remains open during clarification and progress reporting. A `partial` answer leaves the duty open, and the supplier SHALL report the remaining work and its checkpoint or later supply an explicit inability. An `unavailable` answer discharges the duty while identifying an unmet information need. Any committed follow-up remains outstanding. One SUPPLY SHALL answer together only requests with the same completeness. The requester SHALL provide necessary context and answer clarification or explain why it cannot. A requester's retraction ends the duty when the AMEND is accepted, without supplier consent, but does not withdraw others' evidence or commitments. A supplier's duty is discharged only by its own answer, for the referenced request in this conversation. An answer to an earlier request revision remains valid historical information. It discharges a materially changed request only when its sufficiency for that request is established explicitly.

{{< requirement "coin-provenance" >}} A factual SUPPLY SHALL identify its supporting sources, with `origin` and, when known, `source-version` or source date, location, and access, or SHALL attribute its statements as firsthand. Omitted metadata implies no verification. Where material, a SUPPLY SHALL distinguish source information, extraction, calculation, and inference. An item's text and structured content SHALL agree, and a material conflict SHALL be clarified before dependent use. File names and code matches alone do not establish facts.

{{< requirement "coin-coverage" >}} Search-dependent answers and claims of absence or completeness SHALL identify the checked locations, period, method, and known gaps. A `partial` or `unavailable` answer SHALL explain the missing scope and whether the information is unknown, withheld, or technically unavailable, and SHOULD code those causes in `gap_reasons` as `unknown`, `withheld`, or `unavailable`. Failed or unfinished retrieval SHALL NOT be reported as an empty result, and a missing fact is not false unless the governing predicate says so. An absence finding about a specified set of records MAY be made only when a completed check of the whole stated scope establishes it, under the stated predicate and source rules. See [Requirements and Criteria](../criteria/index.md).

**Example — A linked answer (informative).**

Alpha sends this item in message `urn:example:alpha:message:stock-answer-17`, under the same context. The `answers` reference connects the information to Beta's exact REQUEST item. The source is Alpha's attributed ledger record.

```json
{
  "item_id": "stock-answer",
  "type": "SUPPLY",
  "answers": [
    {
      "message_id": "urn:example:beta:message:stock-question-17",
      "item_id": "stock-question"
    }
  ],
  "completeness": "complete",
  "text": "Alpha's stock ledger records 120 units of ITEM-42 in warehouse 17.",
  "data": {"sku": "ITEM-42", "units": 120},
  "sources": [
    {
      "origin": "https://alpha.example/stock-ledger/warehouse-17/ITEM-42",
      "source-version": "1"
    }
  ]
}
```

`complete` claims that this question has been answered. It does not certify that the ledger is correct or that Beta agrees with it.

## Durable acceptance, receipts, and retries

A receipt tells the sender whether the recipient accepted responsibility for a message. It is separate from an answer and from any business decision. _Idempotency_ means that retrying the same message does not create its effects a second time. The recipient checks identity and authority before accepting the message. Later failures are reported as unfinished work or inability.

{{< requirement "coin-acceptance" >}} A RECEIPT SHALL identify the whole message in `for_message`, with `result` `accepted` or `rejected`, and SHALL use the conversation and context reference of the message it acknowledges. A recipient SHALL accept only after durably storing the message and its included bytes and assuming processing responsibility. This storage requirement covers bytes actually included in the message, not files available only through external references. Acceptance does not establish comprehension, completeness, agreement, business action, or satisfaction. A rejection SHALL identify the processing problem and is not a substantive nonresponse.

{{< requirement "coin-atomicity" >}} A rejected message SHALL have no item effects. A recipient SHALL NOT reject a processable message because its evidence is insufficient or it cannot answer immediately. A failure after acceptance SHALL be handled by visible accountable recovery and does not revoke acceptance.

{{< requirement "coin-idempotency" >}} Accepted messages and pending work SHALL survive restart for the applicable retention period. After current identity and disclosure checks, an exact retransmission within the retained idempotency history SHALL receive the retained receipt without recreating effects or resetting clocks. A context change SHALL NOT turn a retry of an already accepted message into new work. Changed content under a retained message identifier SHALL be rejected without replacing the original message or its receipt. After the applicable idempotency guarantee expires, a sender SHALL establish the earlier delivery outcome through accountable recovery before resubmitting work that could duplicate an earlier effect.

{{< requirement "coin-receipts" >}} Every identifiable, authorized message with a verifiable conversation context and at least one non-RECEIPT item SHALL receive an accepted or rejected receipt. A receipt-only message needs no further receipt. A failure that prevents verification of identity, authority, or context SHALL use the binding's error response without inventing a conversation or context or disclosing protected information. Such an error is not a COIN message and creates no receipt duty. A synchronous reply MAY combine a receipt and an answer. Both items SHALL use the same governing context. If a reply needs a different context, it SHALL be sent as a separate message under that confirmed context.

**Example — Accepting a message (informative).**

On receiving Beta's request, Alpha sends this receipt item under the same context. It acknowledges the entire request message, not just one item, and does not answer the stock-count question.

```json
{
  "item_id": "request-receipt",
  "type": "RECEIPT",
  "for_message": {"message_id": "urn:example:beta:message:stock-question-17"},
  "result": "accepted"
}
```

If Beta retries the identical message after losing this receipt, Alpha returns its retained receipt and does not create a second answer duty.

## AMEND

An AMEND corrects or retracts a participant's earlier message content while preserving the original for inspection. Changes to the shared conversation context or reusable agreement follow the separate confirmation process in [#coin-context](#coin-context).

An AMEND identifies the original REQUEST, SUPPLY, or STATUS in `target`, its `operation` (`replace` or `retract`), and its `reason`. A replacement contains the full revised item, without its identifier, and keeps its function. `previous` names the amendments it revises. _Competing tips_ are amendments that revise the same earlier content without one following from the other, as can happen when actors or replicas amend concurrently. An amendment arriving before its predecessor creates an incomplete chain, which also remains unresolved until the missing history is recovered.

{{< requirement "coin-amend" >}} Only the participant that sent an item MAY amend it through an authorized actor. Recipients SHALL reject AMENDs from other participants. The original and all amendments SHALL remain inspectable. Retraction removes content from current use but not from history, and does not undo business actions. Disagreement SHALL use a linked SUPPLY or REQUEST. A new finding or decision SHALL be sent as a new report. Corrections to an erroneous report SHALL use AMEND. An AMEND SHALL remain within its governing context or wait for an appropriately confirmed context. Narrowing, clarifying, or expanding a REQUEST SHALL NOT silently reset its acceptance time or extend an established deadline. If added work needs a different deadline, supplier, or completion tracking, the sender SHALL issue a separate linked REQUEST for that work. An explicitly agreed deadline change SHALL be retained with its authority and applicability to the outstanding request.

{{< requirement "coin-conflict" >}} An amendment chain with a missing predecessor or competing tips SHALL be treated as unresolved, and arrival order and timestamps SHALL NOT choose a winner. A resolving AMEND SHALL name all known competing tips in `previous` and explain the choice. A conflict still unresolved at the agreed checkpoint SHALL follow the agreed reconciliation procedure or the fallback in [#coin-context](#coin-context).

**Example — Retracting an erroneous answer (informative).**

After sending its answer, Alpha discovers a transcription error and sends this AMEND. The original answer remains in history. Alpha notifies affected recipients and keeps the promised corrected answer visible as unfinished work.

```json
{
  "item_id": "retract-stock-answer",
  "type": "AMEND",
  "target": {
    "message_id": "urn:example:alpha:message:stock-answer-17",
    "item_id": "stock-answer"
  },
  "operation": "retract",
  "reason": "The count was transcribed incorrectly. Alpha will verify the ledger and supply a corrected answer."
}
```

## Correction and notification obligations

Correcting a stored item does not tell everyone who has already used it. The sender also needs to notify affected recipients, including recipients of derived or forwarded information, so they can reconsider earlier reliance.

{{< requirement "coin-corrections" >}} A participant that discovers a consequential error in its own content SHALL correct it and notify affected recipients, including those to whom it sent derived or forwarded uses, through authorized conversations or other agreed notification channels. It SHALL obtain delivery evidence, retry within the applicable bounds, and escalate undelivered notifications. Where delivery requires a new context, that context SHALL be established before ordinary messages are sent. Correction delivery SHALL NOT bypass access restrictions. Blocked notifications and unresolved consequences SHALL remain visible to authorized reviewers. A new artifact revision alone is not notification. Until the error's consequences are resolved, dependent new use SHALL be paused without silently erasing an authoritative external fact.

## Priority and timing policies

The Base defines no priority codes and no default. A _priority label_ is a scheduling signal, not a timing promise, a business outcome, or domain-specific urgency, unless a domain specification relates them. Unsupported required priority meaning is rejected under [#coin-spec-alignment](#coin-spec-alignment).

{{< requirement "coin-priority" >}} A REQUEST MAY carry a priority with `system`, `priority-vocabulary-version`, and `code` from a domain vocabulary. Before accepting a prioritized request, participants SHALL select the supported vocabulary and its code meanings, ordering, defaults, and change authority. The Base defines none of those values. An omitted priority SHALL use only an explicitly agreed domain default. In the absence of that default, the request remains unprioritized. A priority SHALL NOT imply a response interval unless an applicable timing policy establishes that interval. When a timing policy applies, it SHALL state the acknowledgement, progress, answer or final-inability, and escalation rules for the priorities it covers and for unprioritized work, and SHALL bound deferral so work does not wait indefinitely. Participants SHALL retain any derived due times. An authorized priority or policy change SHALL preserve history and existing commitments. A recipient SHALL NOT silently downgrade a priority or substitute a policy.

**Example — A domain-defined priority (informative).**

In a different conversation whose agreement selects this fictional inventory vocabulary and timing policy, a REQUEST can include the following objects. The inventory agreement above does not select priorities. The example domain defines the meaning of `expedite`. Priority codes are selected by domain specifications.

```json
{
  "item_id": "expedited-count",
  "type": "REQUEST",
  "text": "Provide the current ITEM-42 count for warehouse 17.",
  "priority": {
    "system": "https://inventory.example/vocabularies/request-priority",
    "priority-vocabulary-version": "1",
    "code": "expedite"
  },
  "timing_policy": {"id": "urn:example:policy:expedited-inventory", "timing-policy-version": "1"}
}
```

## STATUS, deadlines, and handoffs

STATUS explains what work is being done, who is responsible, and what happens next. It contains `state`, `text`, optional `scope` (`work` by default, or `conversation`), `for_items` for the work it identifies, optional `owner` (the sender by default), and, for `in-progress` or `waiting` work, `next_step`. Optional `timing_policy` identifies an applicable policy by identifier and `timing-policy-version`. An established time commitment is recorded in `due_at`. A work checkpoint can be a stated time or a monitored resumption event. A `completed` work STATUS reports that work is finished. The answer to the REQUEST is delivered in a SUPPLY.

{{< requirement "coin-pending" >}} Committed unfinished work SHALL have an accountable owner, next action, checkpoint or monitored resumption condition, and escalation route. Any applicable timing policy SHALL be identified or inherited through a retained reference. In the absence of a general timing policy, a sender SHALL state its own next checkpoint or resumption condition rather than invent an agreed response interval. An `in-progress` or `waiting` STATUS with work scope SHALL include `next_step` and identify its work in `for_items`. Work with different checkpoints or policies SHALL be reported separately. Conversation-scope STATUS declarations SHALL follow [#coin-lifecycle](#coin-lifecycle). A `stopped` STATUS SHALL state unfinished obligations and available recovery or handoff, or that none exists. Silence, exhausted budgets, and disconnected workers are not completion. Reports SHALL distinguish technical failure from substantive inability.

{{< requirement "coin-deadlines" >}} Where a timing policy or explicit time commitment applies, participants SHALL retain its clock basis, starting event, interval or calendar, due-time derivation, and applicable follow-up. Effective rules MAY come from the confirmed context, its agreement, a selected Profile, or deployment defaults disclosed before context confirmation. Context selections SHALL comply with the governing agreement and Profiles. Participants SHALL NOT use a context selection to override those restrictions. The supplier SHALL honor an effective answer deadline, including delivery of final explicit inability when necessary. Without an applicable rule or explicit commitment, no answer deadline is implied and the Base supplies no default response interval. The answer duty and progress reporting requirements remain in force. Explicit time commitments SHALL apply alongside priority policies. A requester's proposed `due_at` becomes a commitment when it is accepted explicitly or made binding by an agreed rule. Clarification, amendments, retries, handoffs, new items, context changes, and priority changes SHALL NOT silently reset or extend a deadline. Expiry of a committed checkpoint SHALL trigger its stated follow-up or the applicable human escalation route.

{{< requirement "coin-handoff" >}} Responsibility SHALL transfer only when the receiving participant records acceptance of the exact scope. An owner field or transport receipt alone leaves that responsibility with the existing owner. Unaccepted or added scope, and reporting duties, SHALL stay with the existing owner unless separately accepted. Delegating processing SHALL NOT change a REQUEST's supplier. Another participant becomes the supplier only through an agreed successor REQUEST and accounted-for closure of the original duty. Delegated work is performed for the original supplier until those conditions are met.

**Example — A checkpoint for unfinished work (informative).**

After retracting the erroneous answer, Alpha reports the work still owed on Beta's question. Here `due_at` is Alpha's explicit commitment for its next progress report or corrected answer. It does not silently extend any existing answer deadline.

```json
{
  "item_id": "verify-correction",
  "type": "STATUS",
  "scope": "work",
  "state": "in-progress",
  "for_items": [
    {
      "message_id": "urn:example:beta:message:stock-question-17",
      "item_id": "stock-question"
    }
  ],
  "owner": "urn:example:organization:alpha",
  "next_step": "Verify ITEM-42 against the warehouse ledger and supply the corrected count.",
  "due_at": "2026-11-16T15:20:00Z",
  "text": "Alpha is preparing a corrected answer after retracting its earlier answer."
}
```

## Conversation lifecycle

_Conversation state_ describes whether exchange work is active, waiting, finished, or stopped. A STATUS with `scope: conversation` declares this state. Completing one work item leaves the conversation's other duties in force. It is separate from the context, which records who participates and under which rules. Asking another question within the confirmed subject and purpose can reopen work under the existing context. Changes to participants, roles, or that scope require a newly confirmed context.

| State | Required meaning |
| --- | --- |
| `in-progress` | Active exchange. Identify the next action, owner, next work checkpoint, and any applicable timing policy. |
| `waiting` | Suspended exchange. Identify outstanding items, resumption event, monitoring owner, checkpoint, and fallback. |
| `completed` | No further exchange work is outstanding: accepted requests have linked complete answers, final explicit inability, or accepted withdrawal. Due reports, corrections, and required deliveries are accounted for. A partial answer alone leaves its answer duty open. |
| `stopped` | Exchange stopped incomplete. Identify unmet needs, obligations, reason, owners, and available recovery or escalation. |

`completed` concerns the agreed exchange, not agreement, achievement of a desired outcome, or business completion. An answer and a completion claim can share a message.

{{< requirement "coin-lifecycle" >}} A binding SHALL define how declaration authority and the accepted history checkpoint are established. A lifecycle declaration SHALL have the meaning given in the table above, include its `checkpoint`, and link its preceding declaration in `previous` when known; a `waiting` declaration SHALL also record `resumption_event` and `fallback`. A declaration covers only its own conversation unless another is explicitly a dependency. A completion claim SHALL remain unconfirmed until it and the required predecessor deliveries have accepted receipts, and a known history gap that could hide an obligation SHALL prevent verified completion. Conflicting claims SHALL be reconciled by their declarers, not by timestamp, or else under the agreed reconciliation procedure or the fallback in [#coin-context](#coin-context) at the agreed checkpoint. A named coordinator does not acquire other owners' duties.

{{< requirement "coin-resume" >}} New relevant accepted requests, material corrections, or agreed resumption events SHALL cause affected work to be reconsidered and its state updated, in this conversation or an explicitly linked successor that preserves history and responsibilities. Closing a conversation SHALL NOT cancel deadlines, withdraw requests, change business outcomes, or end later correction duties.

## Attachments and formal queries

An _attachment_ carries or references a file supporting an item. Describing a file, receiving its bytes, verifying its integrity, and interpreting its contents are separate events. A receipt confirms storage of included bytes. Interpretation and retrieval of externally linked files require their own checks.

{{< requirement "coin-attachments" >}} An attachment SHALL support its item's function and carry item-local identity, a description, [Content](../evidence/index.md#content-and-attachments), and descriptive metadata. Included bytes SHALL be stored with message acceptance. Retrieval, digest verification, and interpretation are checked independently. Changed bytes SHALL use a new identity in a new message or amendment, and metadata and retained versions SHALL remain auditable. An access, format, or integrity failure SHALL be reported with the exact reference and handled by accountable recovery. The reported failure leaves the content's absence unproven.

**Example — An attachment with descriptive metadata (informative).**

A SUPPLY item can include this descriptor in its `attachments` list. The content is a short illustrative count-sheet file. Its size and digest describe the exact UTF-8 bytes shown. The namespaced metadata identifies the warehouse and recording time, independently of the filename.

```json
{
  "attachment_id": "count-sheet",
  "description": "Warehouse 17 count sheet for ITEM-42.",
  "filename": "warehouse-17-count.csv",
  "body": {
    "media_type": "text/csv",
    "access": "available",
    "content": "sku,units\nITEM-42,120\n",
    "size_bytes": 22,
    "digest": {
      "algorithm": "sha-256",
      "value": "0def92fc0e35c1f8589ecc7342a65b0f3a6be3b1359726c5c842a7132888ae62"
    }
  },
  "metadata": {
    "https://inventory.example/metadata/count-sheet": {"warehouse": "17", "recorded_at": "2026-11-16T14:00:00Z"}
  }
}
```

A receipt for the containing message establishes storage of these included bytes. Reading the file and deciding whether its count is trustworthy are separate steps.

A _formal query_ expresses an information need in a declared language. Its `query_context` identifies the authorized dataset and execution assumptions. This query-specific information is distinct from the message's `context`, which is the URI of the shared conversation context.

{{< requirement "coin-queries" >}} A query SHALL declare its `language` and exactly one inline `expression` or `expression_attachment`. It SHALL also declare `query-language-version`, `dialect`, `data_model`, `data-model-version`, typed `parameters`, and `query_context` where needed for unambiguous, authorized evaluation. Agreed defaults SHALL be retained with the request. The query and readable text SHALL express the same need. A material conflict pauses processing that relies on the conflicting content until it is clarified. Execution SHALL be authorized and follow any agreed method; an alternative method SHALL preserve meaning and disclose material differences. An evaluation failure after acceptance SHALL be reported through STATUS and, when due, an answer or inability, never as zero, false, or an empty result. Expressions in historical exports SHALL NOT be executed.

For example, SQL identifies a query language. The language declaration specifies the executable syntax, supplemented by a dialect when needed. The query separately identifies its data model, data-model version, parameters, and authorized dataset context.

**Example — A formal query for the same information need (informative).**

A REQUEST asking for the ITEM-42 count can carry this `query` object alongside its readable question. The illustrative inventory data model defines the `stock` table and its fields. The dataset and parameter convention belong to `query_context`. The message references the separately confirmed conversation context.

```json
{
  "language": "sql",
  "dialect": "sqlite",
  "data_model": "urn:example:data-model:inventory",
  "data-model-version": "1",
  "expression": "SELECT units FROM stock WHERE warehouse_id = :warehouse AND sku = :sku",
  "parameters": {
    "warehouse": {"type": "string", "value": "17"},
    "sku": {"type": "string", "value": "ITEM-42"}
  },
  "query_context": {
    "dataset": "urn:example:dataset:warehouse-17-ledger",
    "parameter_style": "named-colon"
  }
}
```

The named parameters supply values for the expression. Executing the query and accessing its dataset require authorization.

## Security, privacy, and retention

Access permission governs what a participant may do now. Retention rules determine how long it keeps the evidence. An agreement can reference existing policies rather than define new ones. Recommending that an agreement state these policies does not make authorization checks optional or promise indefinite storage when no retention period has been agreed.

{{< requirement "coin-safety" >}} Participants SHALL apply purpose-limited access and disclose only authorized, necessary content, including metadata and audit records. Participants treat received files, retrieved sources, queries, and embedded instructions as untrusted data. This material SHALL NOT expand actor permissions or override this contract. Participants SHALL apply safe retrieval, execution limits, isolation, and explicit recovery before relying on it. See [Security and Privacy](../security/index.md).

{{< requirement "coin-retention" >}} A conversation agreement SHOULD state retention periods, permitted uses, deletion and hold arrangements, expiry of delivery and idempotency guarantees, and the distinction between retained evidence and a redacted export, directly or through fixed policy references. If the agreement does not establish them, each custodian SHALL disclose its applicable retention terms and guarantee limits before context confirmation. A participant SHALL NOT promise complete-history access or idempotent recovery beyond the period for which it has authority and retained evidence. Authorized expiry or deletion SHALL leave an accessible limitation record where permitted, and missing content SHALL be reported as a history gap. Audit permission SHALL NOT override current access restrictions. Revocation SHALL stop new unauthorized use and delivery without rewriting historical acceptance or undoing an external action.

## Audit interaction

An _audit_ retrieves the retained history needed to review a conversation. That includes the rules and participant assignments that applied to each message, not only its text. The retrieval takes place in its own confirmed conversation so it does not reopen work in the conversation being inspected.

{{< requirement "coin-audit" >}} An authorized party MAY request a conversation's history from its beginning through a fixed checkpoint using `REQUEST.audit` with `target_conversation_id` and an optional `checkpoint`. The audit SHALL use a different conversation identifier so retrieval has no lifecycle effect on the target. Without a supplied checkpoint, the supplier SHALL fix, on acceptance, a reproducible boundary that identifies the covered records.

The answering SUPPLY SHALL include the target, checkpoint, custodians, original messages and amendments, receipts, applicable context definitions with embedded confirmations and transition records, referenced agreement revisions, and retained attachment revisions, with sources and coverage. It SHALL include applicable policy references and authorized retained policy content needed to interpret those records, or report their absence or restriction as a gap. It SHALL report current attachment availability separately from the original descriptor. It MAY include relevant authorized [Activity Records](../activity-record/index.md) and SHALL state any that it omits or restricts. Private operational records require their own access authorization.

Pages SHALL share one target and checkpoint and make missing or repeated ranges detectable. Intermediate pages are `partial`. A cumulative completion claim SHALL identify its pages and remains unconfirmed until required deliveries are receipted. Missing messages, withheld or expired bytes, unresolved conflicts, and unretrieved required evidence SHALL be reported as gaps. A shared-history completeness claim needs evidence that coverage includes all relevant participants and records. Snapshot expiry SHALL be reported, not silently replaced. Later events outside a valid checkpoint do not invalidate a snapshot, but omitted in-scope records and false coverage claims SHALL be corrected.

A restricted export SHALL omit unauthorized originals and report authorized `excluded_records` and coverage limits. A redacted representation SHALL be labeled as a derivative, never presented as the original. Gap details SHALL remain access controlled and SHALL NOT reveal a withheld subject, conversation, or document identity. The same error MAY be used for missing and inaccessible objects. Audit content SHALL NOT recreate embedded item effects. An explicit, honestly explained inability can meet the answer duty while identifying an unmet information need. Audit supplies evidence for review. Conclusions about truth or fairness require separate evaluation.

**Example — An audit request with a history checkpoint (informative).**

An authorized reviewer sends this item in a separate audit conversation with its own confirmed context. The reviewer obtained this fixed checkpoint through an earlier authorized exchange. The binding defines how each log position identifies the participant's last covered record.

```json
{
  "item_id": "history-request",
  "type": "REQUEST",
  "text": "Return the warehouse-17 conversation history through the supplied checkpoint.",
  "audit": {
    "target_conversation_id": "urn:example:conversation:inventory-17",
    "checkpoint": {
      "id": "https://alpha.example/coin/checkpoints/inventory-17/snapshot-1",
      "captured_at": "2026-11-16T15:10:00Z",
      "positions": {
        "urn:example:organization:alpha": "alpha-log:12",
        "urn:example:organization:beta": "beta-log:9"
      }
    }
  }
}
```

The supplier returns the covered history, including the applicable contexts with confirmations and their agreement references, and reports any gaps. `captured_at` locates the fixed history boundary. Any response deadline is established separately by an applicable timing rule or commitment. Omitting `checkpoint` would ask the supplier to fix the boundary on acceptance.

## Optional assurance intermediaries

An _assurance intermediary_ is an authorized person or service that observes or checks an exchange. A _referee_ is an intermediary granted specific powers to assess or enforce protocol obligations. Its appointment and authority are recorded in the conversation context. Appointment and delegated authority are required even when the service is positioned between the parties on a network.

Monitoring copies are evidence under [#coin-observation](#coin-observation). An intermediary uses STATUS to report its work, REQUEST to seek clarification, and AMEND to correct its reports. [Assurance and Referees](../assurance/index.md) defines agreement, consent, decisions, challenges, and failure handling when an intermediary enforces protocol rules.

{{< requirement "coin-assurance" >}} An exchange MAY appoint an assurance intermediary through its confirmed context and an authorized agreement or fixed authority reference identifying the intermediary, the `base-spec-version`, `protocol-binding-version`, selected `profile-version` and `capability-version` values it checks, access, reporting checkpoints, failure and replacement arrangements, and delegated powers. Without separately granted powers, it SHALL only monitor and report. Blocking, endpoint acceptance, lifecycle declaration, and business actions each require explicit authority. An intermediary sending its own COIN messages SHALL participate under a confirmed context covering those messages. Its monitoring appointment alone creates no participant assignment in the observed conversation. A relay SHALL preserve originals, provenance, delivery state, retries, and accountability. Its custody acknowledgment represents endpoint acceptance only when the relay explicitly acts for that endpoint. The intermediary SHALL report its own failures and accepted work, and SHALL use SUPPLY for findings with exact references, requirement identifiers, a history checkpoint, evidence, and limitations. Conformance findings do not establish substantive correctness, satisfaction, or decision authority.

**Example — An observer appointment (informative).**

This field is an excerpt from a newly confirmed context appointing an independent observer. The participants and observer have authorized the referenced arrangement, which permits monitoring and reporting only. The existing inventory context would need a new context URI to add this appointment.

```json
{
  "referee": {
    "participant": "urn:example:organization:inventory-observer",
    "authority": "https://observer.example/authorities/inventory-observation/revisions/1"
  }
}
```

The authority reference does not permit blocking messages or deciding a business outcome. Reports sent by the observer are SUPPLY items in a conversation whose confirmed context permits those messages.
