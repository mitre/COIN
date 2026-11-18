# Conversational Interoperability (COIN) Baseline Specification

**Proposed version 0.80 · 15 November 2026**

## 1. Objective

COIN enables one participant to supply information another participant needs, while making meaning, sources, limitations, and outstanding needs explicit. It supports natural language, formal queries, structured data, and attachments with descriptive metadata within the same exchange. Its baseline governs information exchange, including authorized audit of conversation history; domain specifications govern business actions and decision processes.

**SHALL** denotes a requirement, **SHOULD** a recommendation, and **MAY** an option. The section titled "Example: one message, three functions" is informative. The remaining sections, including the obligation sequences, define the proposed contract.

## 2. Parties and their Authority

Before exchanging protected information or performing an authorized action, participants SHALL establish the relevant subject and purpose, authenticate the parties and acting persons or services as required for the exchange, and verify authority and permitted scope. Existing directories, registration, and trading-partner arrangements MAY provide these functions. An endpoint address or identifier alone establishes no authority. Domain specifications define additional identity and context requirements.

Each endpoint SHALL publish supported profiles and bindings, roles, content types, limits, retention periods, and a human escalation route. Parties SHALL agree on a supported version before processing. Unresolved identity or authority permits only authorized clarification; processing that depends on it waits for resolution. Authorization SHALL be reevaluated when the actor or scope changes.

## 3. Participants and roles

A **participant** is an accountable party to an exchange. People and software may act as participants or on their behalf.

A **message** contains one or more **items**, each with its own identifier and function.

| Role | Scope | Responsibility |
| --- | --- | --- |
| Requester | Item | Identifies information needed in an individual request |
| Supplier | Item | Answers an individual request or explains inability to answer; may also volunteer information |
| Sender | Message | Sends the message containing the items |
| Recipient | Message | Receives that message |

For each accepted request item, its recipient assumes the supplier's obligation to answer. A participant may be requester for one item and supplier for another within the same message. Sender and recipient apply to the message as a whole. An **actor** is the person or service acting for a participant.

## 4. Messages and items

A **conversation** groups related messages. Each item performs one of five functions:

| Item type | Function |
| --- | --- |
| `REQUEST` | Ask for information |
| `SUPPLY` | Provide requested or unsolicited information |
| `AMEND` | Correct, replace, or retract the sender's earlier content |
| `STATUS` | Report work progress or the conversation lifecycle |
| `RECEIPT` | Acknowledge stored acceptance of a message or explain rejection |

Any combination MAY occur in one message. Item order alone establishes no dependency. Participants SHALL support all five types.

A **reference** identifies a message, a particular item within it, or an attachment to an item; it grants no access to that content.

The following are named logical fields; an interface may encode them differently while preserving their meanings. Required fields SHALL be present; conditional fields SHALL be present when their stated condition applies.

| Message field | Requirement | Meaning |
| --- | --- | --- |
| `version` | Required | `0.80` |
| `message_id`, `conversation_id` | Required | Unique message and conversation identifiers, including who assigned them |
| `sender`, `recipient` | Required | Participant identifiers |
| `actor` | Conditional | Actor identity when acting for the sender |
| `sent_at` | Required | Timestamp with timezone |
| `subject`, `purpose` | Required | What the exchange concerns and why information is exchanged |
| `items` | Required | Nonempty list of items |

| Shared item field | Requirement | Meaning |
| --- | --- | --- |
| `item_id` | Required | Identifier unique within the message |
| `type` | Required | One of the five types above |
| `about` | Optional | List of references to related items |
| `attachments` | Optional | List of attachment descriptors and any included file contents supporting this item, as defined in section 13 |

An item reference contains `message_id` and `item_id`; a message reference contains `message_id`. An attachment reference also contains `attachment_id`, identifying a descriptor within that exact item. References SHALL identify exact content; references to revised content SHALL identify its amendment. A contextual `about` reference alone does not mean the item relies on that content as evidence or that both items express the same information need. Each item also carries the fields defined below.

## 5. REQUEST

A request identifies one information need. Related details MAY share an item when tracked together. Needs with separate completion tracking, responsible suppliers, or deadlines SHALL use separate items.

| Field | Requirement | Meaning |
| --- | --- | --- |
| `text` | Required | Question and context, including necessary boundaries such as population, period, and units |
| `query` | Optional | Formal representation of the information need, with declared language and necessary interpretation context, as defined in section 14 |
| `due_at` | Optional | Requested answer time, with timezone |
| `audit` | Conditional | Required for the standardized audit interaction: target conversation and any requested history checkpoint, as defined in section 12 |

References in `about` MAY supply context. Clarification questions use `REQUEST`. A requested time does not itself establish an agreed deadline.

## 6. SUPPLY

A supply provides information. No preceding request is required.

| Field | Requirement | Meaning |
| --- | --- | --- |
| `text` | Conditional | Required when `data` is absent, the answer is `partial` or `unavailable`, or explanation or qualifications are necessary |
| `answers` | Conditional | Nonempty list of references to requests or their amendments when answering |
| `completeness` | Conditional | For an answer: `complete`, `partial`, or `unavailable` |
| `data` | Conditional | Structured values with types and applicable units; optional for other supplies, required when supplying audit history, including a verified empty history, as defined in section 12 |
| `sources` | Conditional | Supporting sources or attributed firsthand statements for factual information |
| `coverage` | Conditional | When supplied information depends on what records were searched or what was or was not found: `locations`, `period`, `method`, and `gaps` describing what was checked and what remains unchecked |

`complete` means the supplier considers the referenced questions answered; it does not mean certainty or requester satisfaction. `partial` means some requested information remains missing. `unavailable` means no requested information is supplied. For partial or unavailable answers, `text` SHALL explain what is missing and why, distinguishing unknown information from information withheld. Referenced requests with different completeness states require separate supply items. Any committed pending work SHALL be reported through `STATUS`.

Each `sources` entry SHALL retain attribution in `origin` and include `version` or `date`, `location`, and `access` when known. Allowed `access` values are `available`, `restricted`, `unavailable`, and `unknown`. Unknown metadata MAY be omitted; omission means unspecified and establishes neither verification, completeness, nor access. Supplied information SHALL distinguish reporting, extraction, and inference where the distinction affects interpretation. Unsolicited information has no answer-completeness value; its qualifications remain explicit.

Search coverage applies to requested and unsolicited information, including assertions of absence or completeness based on record searches. Quoting an identified source alone does not require it.

A supply MAY answer through attachments, including documents and imagery. Its `text` SHALL explain which attachments address the information need and any material limitations; attachment descriptions or filenames alone do not establish a responsive answer. Source attribution and completeness requirements apply to attached content as they do to text and structured values. Attachment delivery and processing follow section 13.

An answer to a formal query uses these same fields. Its `answers` SHALL identify the request or its applicable amendment. Its sources, coverage, and qualifications SHALL identify the dataset and scope actually evaluated, including any limitations affecting the result, as required by section 14. The presence of result rows, a zero count, or an empty result does not by itself establish answer completeness or successful query processing.

## 7. AMEND

An amendment revises the sender's earlier content without erasing it.

| Field | Requirement | Meaning |
| --- | --- | --- |
| `target` | Required | Reference to the original `REQUEST`, `SUPPLY`, or `STATUS` item being revised |
| `previous` | Conditional | List of preceding amendments to the same target when revising amended content; include all competing revisions when resolving conflict |
| `operation` | Required | `replace` or `retract`; corrections use `replace` |
| `reason` | Required | Why the content changes |
| `replacement` | Conditional | For `replace`: complete revised item content, excluding `item_id`, preserving its original type |

Only the original sender may amend an item. Disagreement with another sender uses `SUPPLY`, with a reference and explanation. An amendment SHALL retain the original, intervening amendments, and their relationships. Retraction removes content from current use, not history; it does not undo processing already performed.

Recipients SHALL resolve the referenced amendments before treating revised content as current. Missing or competing amendments remain unresolved; arrival order or timestamps alone cannot resolve them. The sender resolves competing revisions through an amendment identifying all of them in `previous` and explaining the chosen content. An amendment does not erase receipt or processing history.

## 8. STATUS

A status reports work or conversation state, not an answer or a business decision.

| Field | Requirement | Meaning |
| --- | --- | --- |
| `scope` | Optional | `work` or `conversation`; omission means `work`. Conversation scope concerns the enclosing message's `conversation_id` |
| `for_items` | Conditional | Nonempty list of references to reported work items; required for work scope and for conversation scope when outstanding work is reported |
| `state` | Required | `in-progress`, `waiting`, `completed`, or `stopped` |
| `text` | Required | Progress, result of processing, or explanation of the wait or stop; for conversation scope, the summary required below |
| `owner` | Conditional | Required when responsibility belongs to another participant; omission means the message sender owns the work |
| `next_step`, `due_at` | Conditional | For `in-progress` or `waiting`: next action and its due time, with timezone |

`completed` means the reported work finished; information needs may remain unmet. `stopped` means work ceased before completion and SHALL explain any recovery or handoff, or that none is available. Stopping automation does not close unresolved work. Partial supplies MAY accompany pending status items. Naming another participant as owner does not establish acceptance of a handoff. Status updates do not extend agreed deadlines.

### Conversation lifecycle

For `scope: conversation`, the same states have the following meanings:

| `state` | Conversation meaning | Required summary and conditions |
| --- | --- | --- |
| `in-progress` | Active exchange | Identify the next action, its owner, and due time. A newly accepted request starts or resumes active exchange unless an accountable waiting condition is reported. |
| `waiting` | Suspended exchange | Identify outstanding items, what event or information permits progress, who will monitor or act on it, the next checkpoint and due time, and the fallback if it does not occur. |
| `completed` | Exchange complete | Identify the delivered answers and required outcome reports, remaining limitations or disagreements, and why no further exchange work is outstanding. Each accepted request has a responsive answer or explicit inability to answer, or has been withdrawn. Required reports and currently due corrections have been delivered with accepted receipts; no unreported processing failure or unresolved delivery remains. |
| `stopped` | Exchange stopped incomplete | Identify unfinished obligations and unmet needs, the reason for stopping, responsible parties, and recovery or escalation arrangements, or explicitly state that none is available. This state is not successful completion. |

A claim that the conversation is suspended, complete, or stopped incomplete SHALL use a conversation-scoped `STATUS`. A new lifecycle report SHALL link the preceding declaration through `about` when known. New progress uses a new status; correction of an erroneous earlier report uses `AMEND`.

Conversation completion concerns the agreed information exchange, not satisfaction, agreement with an answer, or completion of a separate business process. An honest answer that information is unavailable can complete an exchange while leaving the underlying need unmet. Committed work that will return an answer or outcome to this conversation remains outstanding and requires `waiting` or `stopped`, not `completed`. Separate work may continue outside a completed exchange only when its scope, accepted owner, and reporting route are explicit and no obligation to report back here remains. Closing or suspending the exchange SHALL NOT withdraw a request, transfer responsibility, cancel a deadline, change a business outcome, or terminate later correction duties.

The binding or exchange agreement SHALL identify who may declare conversation state and how that declaration is checked against the authorized accepted history. A participant MAY stop its own work without claiming that others have completed theirs. The declarer SHALL account for all known outstanding exchange obligations and disclose history gaps; incomplete history that could conceal outstanding work precludes a verified `completed` state. Different owners, actions, or deadlines remain explicit in separate work statuses; the conversation status's owner monitors the exchange and does not acquire or discharge others' duties merely by being named.

A final answer or report and conversation status MAY share one mixed message. The completion declaration remains unconfirmed until that message and any required predecessor deliveries have accepted receipts. A rejected message establishes no completion. A receipt confirms delivery and processing responsibility, not agreement with the closing claim. No separate satisfaction exchange is required. Any recipient identifying a consequential omitted obligation or conflicting state SHALL report it through a linked `SUPPLY` or `REQUEST`; the affected exchange remains or becomes active until that conflict is reconciled or explicitly reported as suspended or stopped incomplete. Arrival order or the latest timestamp alone SHALL NOT settle conflicting declarations.

Bindings SHALL identify the accepted-history checkpoint covered by a lifecycle declaration and the resumption mechanism. Relevant new accepted requests, material corrections, or the declared resumption event SHALL cause the affected work to be reconsidered and its state updated; a closed conversation SHALL NOT silently discard them. Resume the same conversation or use an explicitly linked successor that preserves outstanding responsibilities and history. A participant observing the trigger SHALL notify the accountable owner under the binding's delivery rules. Repeated polling without new information does not itself advance work; checkpoint expiry triggers the stated follow-up or fallback without resetting other deadlines. Disconnects, silence, exhausted execution budgets, and local worker pauses establish no shared completion state.

## 9. RECEIPT

A receipt records acceptance or rejection of an entire message. Item processing may finish separately.

| Field | Requirement | Meaning |
| --- | --- | --- |
| `for_message` | Required | Reference to the received message |
| `result` | Required | `accepted` or `rejected` |
| `reason` | Conditional | Required for rejection: specific processing problem |

`accepted` means the message is stored so it survives restart and its recipient accepts responsibility for processing. `rejected` means it was not accepted for processing; rejection SHALL precede item effects. Missing required fields or unsupported required meaning produce rejection. Inability to supply requested information is reported through `SUPPLY`, not rejection of an otherwise processable request.

Every identifiable message containing a non-receipt item SHALL receive a receipt. If required message identity is missing, the interface SHALL report the error without inventing an identifier. A message containing only receipts requires none. A receipt MAY accompany other items; that mixed message itself requires a receipt. Receipt establishes neither agreement, answer completeness, completed work, nor requester satisfaction.

### Processing failure and information availability

A participant SHALL distinguish a format, retrieval, interpretation, or processing failure from a substantive lack of requested information. Before acceptance, a processing rejection uses `RECEIPT` with the specific problem. An otherwise processable message SHALL NOT be rejected merely because its evidence is insufficient or cannot be evaluated immediately. After acceptance, failure uses accountable `STATUS` and recovery; it SHALL NOT retroactively turn acceptance into rejection. If an answer deadline falls while recovery is pending, a linked `SUPPLY` SHALL explain the inability to answer and its technical cause, alongside the pending status.

Failure to retrieve or interpret supplied information SHALL NOT be reported as proof that the information is absent, false, or was not supplied. A repair request SHALL identify the affected item and the concrete access or representation problem, preserve its source and meaning, and avoid asking for unchanged information again without explaining why it is needed. Newly supplied information or a corrected processing problem SHALL prompt reconsideration of the affected work. Bindings SHALL define bounded retry and escalation behavior; exhausted retries leave visible unfinished work rather than a fabricated substantive result.

## Example: one message, three functions

Producer previously volunteered a primary count of 1,240 in `producer:M1/S1`. It now sends Recipient message `producer:M2` in conversation `producer:C1`, concerning dataset counts. Common message fields are omitted. Both counts below cite a source with `origin`: Producer export, `date`: 2026-10-23, and `access`: `available`.

| `item_id` | `type` | Content |
| --- | --- | --- |
| `A1` | `AMEND` | `target`: `producer:M1/S1`; `operation`: `replace`; `reason`: counting error; `replacement`: `type`: `SUPPLY`, `text`: "The primary dataset contains 1,303 records, excluding the archive", `sources`: source above with `location`: primary partition |
| `S2` | `SUPPLY` | `text`: "The archive contains 78 records; overlap with the primary dataset is unchecked"; `sources`: source above with `location`: archive partition |
| `Q1` | `REQUEST` | `text`: "Should the combined count exclude duplicates?" |

`producer:M1/S1` abbreviates an item reference. Recipient acknowledges M2 as a message and answers Q1 by its item reference. A1 and S2 do not become answers to Q1 merely by sharing its message.

## 10. Participant behavior and obligations

### Requester

The requester SHALL provide necessary context and answer clarification requests or explain inability to do so. On finding a consequential gap, ambiguity, or disagreement, it SHALL identify the affected items and communicate the remaining information need. It MAY express satisfaction through a `SUPPLY` linked by `about`. Silence or receipt SHALL NOT be treated as satisfaction.

### Supplier

For each accepted request, the supplier SHALL provide a linked `SUPPLY` by the established answer deadline, including an explicit inability to answer when necessary. Clarification and progress do not discharge this obligation. Participants SHALL establish answer deadlines through an exchange agreement or domain rules; requested times alone are insufficient. Clarification or amendment does not reset an agreed deadline. Outstanding work SHALL have an owner and next action. A requester withdraws a request through an `AMEND` retraction, ending the obligation to answer it. Withdrawal does not retract another sender's answer or invalidate unchanged supplied information merely because it answered or referred to that request. Actual evidence changes and conflicts remain subject to amendment and reconciliation.

The supplier SHALL preserve qualifications and sources when reusing information, explain relevant search limits, and correct discovered errors. Missing information SHALL NOT become zero, false, or an inferred negative. A text/data conflict SHALL remain unresolved until clarified or corrected; dependent use waits.

### Both participants

- **Authorization:** authenticate identities as required for the exchange; verify actors' authority; check access and disclosure separately for subject and purpose. Received content cannot expand permissions or authorize external actions.
- **Processing:** preserve immutable messages and accepted work across restarts. Retrying the same message SHALL NOT repeat effects. Changed content under the same message identifier SHALL be rejected. Processing failure after acceptance requires visible recovery work, not silent loss.
- **References:** preserve item links and distinguish current from amended or retracted content. Missing references SHALL trigger retrieval or explicit unresolved status. Participants SHALL support authorized comparison and recovery of shared history; incomplete history cannot establish nonresponse.
- **Corrections:** send amendments to affected recipients and obtain receipts. Track forwarded or derived information sufficiently to notify affected recipients; identify consequences requiring review. Preserve uncertainty until affected information is reconciled.
- **Accountability:** maintain access-controlled history and distinguish receipt, answer completeness, work progress, and requester satisfaction. Handing work off does not release its owner until the receiving participant accepts responsibility. Support the standardized audit interaction in section 12, including its disclosure, coverage, and response obligations.
- **Attachments:** preserve attachment descriptors, content identity, and retained file versions with their item relationships. Distinguish message acceptance, file delivery, integrity verification, and interpretation; report access or processing failures and accountable recovery under section 13.
- **Formal queries:** preserve the expression, language, parameters, and interpretation context as part of the request. Resolve material conflicts with its readable text before dependent processing; distinguish query failure from a substantive result under section 14.

### Obligation tracking

Participants SHALL be able to identify each obligation's originating item or accepted event, scope, owner, applicable deadline, current state, and evidence of discharge or transfer. These are required meanings in the authorized state view, not a requirement to copy a separate tracking record into every message. A contextual link alone creates neither a second obligation nor identity with another issue. Binding implementations MAY derive bookkeeping from accepted messages and events; duplicate delivery SHALL NOT recreate discharged duties or reset clocks.

| Accepted event or condition | Required effect on obligations |
| --- | --- |
| A `REQUEST` is accepted | Its recipient owes a linked answer or explicit inability to answer by the established deadline. |
| A `REQUEST` containing a formal query is accepted | The same answer duty applies to its declared information need. Query receipt grants no additional authority and promises no arbitrary execution. Clarification, evaluation, or recovery does not reset the established deadline. |
| An audit `REQUEST` is accepted | Its recipient owes the history response and coverage report defined in section 12. Promised remaining pages and recovery remain outstanding; target-conversation obligations do not transfer to the auditor. |
| Historical messages are supplied in an audit response | They are evidence, not new deliveries of their embedded items. Their requests, amendments, statuses, and receipts create no new target-conversation effects. |
| A message with attachments is accepted | Included file bytes and descriptors are durably stored. Acceptance alone does not establish retrieval of separately located files, integrity verification, interpretation, or satisfaction of the information need. Required remaining delivery or recovery stays outstanding. |
| A responsive `SUPPLY` is accepted | It satisfies the response duty only for the scope actually addressed, including explained missing information. Any unmet need, committed follow-up, correction duty, or domain-specific evaluation remains distinct. Neither the `complete` label alone nor a receipt proves that the content answers the request. |
| The requester retracts its request | The answer duty ends when the withdrawal is accepted; supplied facts and independent commitments remain. |
| A `STATUS` reports waiting, completion, or stopping | It reports the referenced work; it is not a substitute for an answer or evidence that another participant accepted a handoff. |
| The receiving participant accepts an identified handoff | Responsibility for the accepted scope transfers; different or unaccepted work remains with its existing owner. The original owner retains any outstanding reporting duties. |
| An affected recipient accepts a correction message | Delivery to that recipient is established. Reconciliation, effects on derived content, and delivery to other affected recipients remain separately tracked. |
| A message is rejected, has no confirmed receipt, or is retried | Rejection has no item effects; missing receipt leaves delivery unconfirmed; exact retry creates no duplicate effects. None establishes substantive nonresponse. |

The following sequences define required results for the stated conditions; they abbreviate message fields but are normative behavioral examples:

| Sequence | Required resulting state |
| --- | --- |
| A question is accepted; its complete, responsive answer and conversation `completed` status travel together; the final message receives an accepted receipt; no other exchange work exists | The exchange can be complete without an extra satisfaction message. The receipt itself does not endorse the answer. |
| An answer explicitly explains that the requested fact is unavailable; the report is accepted; no follow-up is promised or otherwise owed | The response duty is met, the information need remains unmet, and the exchange may be complete with that limitation explicit. |
| A partial answer is accepted; further retrieval is committed; a `waiting` status identifies its owner, retrieval trigger, checkpoint, and fallback | The current response is recorded, follow-up remains outstanding, and the conversation is suspended. New retrieved information or the checkpoint triggers follow-up, not presumed success. |
| A sender submits an answer and completion claim together; the recipient rejects the message | Neither item takes effect. The answer duty remains, and the sender must repair, recover, or report inability; it cannot claim completion based on the attempted send. |
| An unnecessary question is withdrawn after its answer was accepted | The answer duty ends; the unchanged answer remains usable. References for context do not retract it. |
| An exchange completes; a material correction is later accepted | The correction and affected work are reconsidered, with the same conversation resumed or a linked successor. Completion does not suppress correction duties. |
| One participant reports completion against an earlier history checkpoint while a new related request is accepted | The new answer duty remains. The affected exchange is active or explicitly waiting; the older completion claim cannot erase it. |

## 11. Derived specifications and bindings

A **derived specification** adds domain roles, information requirements, deadlines, or workflows without weakening baseline meanings. Domain decisions and event reports may be supplied as information. No derived specification is required for a baseline exchange.

A **binding** defines concrete field formats, data types, transport, authentication, reference resolution, delivery and retry rules, retention, and recovery. Participants SHALL agree on the binding and any derived specification before processing. Bindings SHALL preserve mixed items, qualifications, and amendment history; identify additional fields whose meaning must be understood; and reject unsupported required meaning. Bindings SHALL implement the audit request and response meanings in section 12, including authorization checks, checkpoint identification, record provenance, pagination when used, and disclosure of history gaps. They SHALL support attachment descriptors and define the supported file types, delivery modes, size limits, metadata formats, integrity checks, access, retention, and recovery required by section 13. They SHALL define the formal-query identifiers, supported languages or mechanisms, versions, dialects, model and context declarations, and parameter representations used under section 14. Baseline publication alone establishes no implementation conformance.

Bindings SHALL define conversation-state scope, declaration authority, history checkpoints, resumption and conflict handling, and the evidence used to discharge each obligation. Storage design and wire encoding remain binding choices. Implementations claiming conformance SHALL demonstrate the obligation sequences above, including mixed final-answer/status messages, rejection, late correction, concurrent new work, bounded recovery, unchanged deadlines, and the audit and attachment sequences in sections 12 and 13. They SHALL also demonstrate the formal-query sequences in section 14 for supported query capabilities; all bindings SHALL reject unsupported required query meaning as specified there. For the same authorized accepted history and declared external events, endpoints SHALL produce compatible obligation and lifecycle views or explicitly identify missing history or unresolved disagreement. A shared status label alone is insufficient evidence of that compatibility.

## 12. Audit interaction

An **audit** obtains the recorded history of an identified conversation, from its beginning through a fixed checkpoint, so an authorized party can examine its progress, obligations, and fairness. Audit is a standardized specialization of `REQUEST` and `SUPPLY`, with ordinary `RECEIPT`, `STATUS`, and `AMEND` behavior. It adds no item type and requires no domain specification. Participants SHALL support this interaction for history they are responsible for retaining, subject to authorization and disclosed retention limits. This does not require centralized storage or unlimited retention.

The auditor acts as requester; the participant providing records acts as supplier and identifies their custodians. An authorized neutral party may act as auditor without having participated in the target conversation. Audit access grants neither authority to act for its participants nor authority to change their obligations or outcomes. Providing records supplies evidence for evaluation; it does not certify fairness, truth, or the absence of unrecorded conduct.

### Audit request contents

An audit uses a `REQUEST` with the ordinary required fields and an `audit` object containing the following logical fields:

| Audit request field | Requirement | Meaning |
| --- | --- | --- |
| `target_conversation_id` | Required | Exact conversation identifier, including its assigning authority, whose history is requested |
| `checkpoint` | Optional | Previously identified history checkpoint to retrieve; omission requests history through the checkpoint fixed when this audit request is accepted |

The message's `subject` and `purpose` SHALL identify the audit context and intended use. The request's `text` SHALL describe the information need and necessary context. `due_at` retains its requested-time meaning; the ordinary rules establish the answer deadline. Each target conversation uses a separate request item.

The enclosing audit message SHALL use a `conversation_id` different from `target_conversation_id`. Audit questions, responses, receipts, progress, and corrections belong to that audit exchange. Their creation or completion does not itself reopen, suspend, or complete the target conversation. A finding that requires action in the target SHALL be communicated separately to an authorized accountable participant under the ordinary correction and lifecycle rules.

For an initial request without a checkpoint, the supplier SHALL fix and retain a reproducible boundary for the target's recorded history when accepting the request. The returned checkpoint SHALL identify that boundary and its capture time with timezone. A timestamp alone is insufficient if it cannot identify the covered records. Bindings SHALL define checkpoint identification across the named custodians without assuming a single global clock or total message order. If a shared boundary cannot be established, that gap SHALL be disclosed. A requested checkpoint that cannot be retrieved or established SHALL be reported as a limitation; the supplier SHALL NOT silently substitute a different checkpoint. New target messages after the boundary require a new audit request to extend coverage.

### Audit response contents

An audit answer uses `SUPPLY`, with `answers` identifying the audit request, `completeness`, `sources`, and `coverage`. When history is supplied, `data` SHALL contain the following logical fields. An `unavailable` answer MAY omit `data` when no history snapshot can be established or disclosed; its `text` SHALL explain the inability to the extent authorized.

| Audit response data field | Requirement | Meaning |
| --- | --- | --- |
| `target_conversation_id` | Required | The requested conversation, distinct from the audit exchange |
| `checkpoint` | Required | Fixed history boundary and capture time covered by this response |
| `custodians` | Required | Participants or services whose records are represented, with their respective coverage identified |
| `messages` | Required | Ordered list of original message envelopes and items for the covered history, or the current page of that history |
| `attachment_records` | Conditional | Required when covered messages declare attachments: original attachment references, content identities, current retrieval dispositions, and included bytes or authorized retrieval locations, with gaps identified |
| `page` | Conditional | When paginated: page identity, position or covered range, whether it is the last page, and continuation information when more pages remain |

The record SHALL include messages in both directions and among all covered participants, with their identifiers, actors, times, items, references, sources, and qualifications preserved. It SHALL retain original content together with amendments and retractions, including superseded content, rather than substitute only a current-state summary. Receipts and work- and conversation-scoped statuses are part of the history. Known rejected or unconfirmed transmissions SHALL be included where retained and authorized, with their recorded disposition distinguished from accepted history; they SHALL NOT be represented as accepted item effects.

Original attachment descriptors are part of those messages. `attachment_records` SHALL account for each declared attachment version, including replaced or retracted versions, across the returned pages. They SHALL preserve the distinction between availability reported in the original message and availability at audit retrieval, without rewriting the original descriptor. The audit SHALL supply authorized retained file bytes or a working authorized retrieval route for their exact content identity under section 13. Missing, restricted, expired, mismatched, or unretrieved bytes SHALL be reported as history gaps. A descriptor or filename alone does not provide the attached content, and an unverified location alone cannot support a whole-history completeness claim. Audit access to a message does not itself authorize access to its attachments or metadata.

The list SHALL preserve recorded causal and reference relationships. Bindings SHALL define a stable presentation order and associate each message with its custodian provenance and available delivery or acceptance evidence without changing the original message. Presentation order, sender timestamps, or missing receipts alone establish neither shared acceptance order nor nonresponse. Repeated copies SHALL be recognizable as the same message; conflicting records under the same identifier SHALL remain explicit with their provenance rather than being silently selected or merged.

`coverage` SHALL describe the custodians and locations checked, the period from the conversation's beginning through the checkpoint, the retrieval and reconciliation method, and all known or unresolved gaps. It SHALL distinguish a custodian's local record from a reconciled shared history and explain the basis for any whole-conversation completeness claim. Restricted, redacted, expired, lost, unretrieved, and conflicting records SHALL be distinguished as applicable, to the extent disclosure is authorized. Original messages SHALL NOT be silently rewritten to conceal exclusions. A binding MAY provide explicitly marked redacted representations separately from the list of intact original messages; they SHALL identify affected content where authorized and SHALL NOT masquerade as unchanged originals.

An audit response SHALL use `complete` only when all pages collectively supply the requested history from its beginning through the checkpoint, including its attachment contents and metadata, the coverage evidence supports that claim across the target's participants, and no known or unresolved omissions, redactions, or conflicts remain. Returning every record held by one custodian alone does not establish whole-conversation completeness. An intermediate page uses `partial`; a final limited answer uses `partial` or `unavailable`, with `text` explaining what is missing and why. `page` identifying the last available page establishes no completeness by itself. An empty list alone proves neither an empty conversation nor the absence of relevant records.

An optional derived summary of obligations or conversation state SHALL identify its checkpoint, supporting items or accepted events, and unresolved gaps or disagreements. Any obligation view SHALL preserve the scope, owner, deadline, state, and discharge or transfer evidence required in section 10. A summary SHALL NOT replace the original history or resolve competing amendments or lifecycle claims merely by choosing the latest timestamp.

### Obligations of the audit parties

| Party or event | Required obligation |
| --- | --- |
| Auditor | Supply the target identifier, subject, purpose, and necessary authority context; answer authorized clarification requests or explain inability. Use and further disclose records only within permitted scope, preserving their provenance and limitations. |
| Supplier before disclosure | Authenticate the auditor and acting actor as required; verify access to the target and permission to disclose its contents for the stated purpose. Reevaluate authorization when actor or scope changes and before each page is disclosed. A conversation identifier or an original participant's access does not itself authorize the auditor. |
| Acceptance of the audit request | The supplier assumes the ordinary answer duty by the established deadline: provide linked history and coverage, or an explicit partial or unavailable answer with reasons. Receipt, progress, a bare link, or an unexplained empty list is not the history response. |
| Remaining pages or promised recovery | The supplier retains responsibility for the outstanding scope, with linked `STATUS`, owner, next action, and due time. The binding SHALL define bounded continuation, retries, and escalation. Pagination, clarification, and retry SHALL NOT reset the answer deadline or silently discharge the remaining work. |
| Disclosure limits or retrieval failure | The supplier SHALL distinguish withheld information, unknown history, retention loss, and technical failure to the extent authorized. Unresolved authority permits no protected disclosure. Before acceptance, admission or processing problems follow sections 2 and 9; after acceptance, accountable reporting and recovery apply, without retroactively rejecting the request. Explanations SHALL NOT reveal protected content or even the target's existence when that fact is outside permitted scope. |
| Errors found in a delivered audit response | Its sender SHALL correct its own response through `AMEND`, notify affected recipients, and obtain receipts under the ordinary correction rules. The correction SHALL preserve the requested scope and identify whether record contents or the claimed checkpoint were erroneous. A different snapshot SHALL NOT be substituted as fulfillment of the original scope. Correcting the export does not amend another sender's original messages. |
| Auditor receives historical content | Embedded items are historical evidence and SHALL NOT be processed as newly delivered requests, supplies, amendments, statuses, or receipts. The enclosing audit messages retain their ordinary processing effects and receipt requirements. |

Bindings SHALL publish snapshot retention and continuation limits. All pages of one response SHALL identify the same target and checkpoint, be linked to the originating request, and have detectable missing or repeated ranges. Binding-level continuation does not create a new target-conversation obligation. A final cumulative completeness report SHALL identify the delivered pages or ranges on which it relies; the final page MAY carry that report. A completeness claim remains unconfirmed until its message and all required page deliveries have accepted receipts. An expired checkpoint, missing page, failed delivery, or authorization change SHALL lead to explicit limitation or recovery, not a silently restarted snapshot or a successful completeness claim. Exact retries retain the same message identities and SHALL NOT duplicate effects.

An explicit final inability to provide some or all history can discharge the audit response duty under section 10 while leaving the audit information need unmet. Promised retrieval, page delivery, recovery, and corrections remain separately outstanding. Audit completion establishes neither completion of the target conversation nor discharge, transfer, or extension of its obligations. Target content accepted after a valid checkpoint does not make an accurate earlier snapshot erroneous; discovered omissions or misrepresentations of the covered history do require correction.

### Required audit sequences

The following sequences are normative requirements in addition to section 10:

| Sequence | Required resulting state |
| --- | --- |
| An authorized auditor requests a conversation's history; the supplier returns all covered original messages, amendments, statuses, receipts, and substantiated coverage; delivery receives an accepted receipt | The audit response can be complete through its identified checkpoint. The target's state and obligations remain unchanged; fairness has not been certified. |
| A history spans several pages while the target continues exchanging messages | Intermediate pages are partial with accountable remaining work. All pages retain the original checkpoint; the final completeness report accounts for their accepted delivery. Later target messages fall outside this snapshot. |
| A custodian has only one participant's records, a retained message is withheld, or competing records cannot be reconciled | The supplier discloses the authorized scope and gaps, returns available history, and uses partial or unavailable as appropriate. A last page or locally exhaustive search cannot establish whole-conversation completeness. |
| A page cannot be delivered, a checkpoint expires, or authority is lost during retrieval | Delivered evidence remains identifiable; remaining work is reported through accountable status and an inability answer when due. No broader disclosure, deadline reset, silent checkpoint replacement, or false completion occurs. |
| A delivered response omitted a message already within its checkpoint; separately, a new target message arrives after that checkpoint | The omission requires correction and affected-recipient notification. The later message requires a new request for extended coverage and does not by itself invalidate the earlier snapshot. |
| The auditor receives an export containing an old request, a retraction, a completion declaration, and receipt records | Only the enclosing audit delivery is newly processed. Historical items create no duplicate duties, retractions, lifecycle transitions, or acknowledgments in the target conversation. |
| The covered history includes a document and an image, but one file's bytes can no longer be retrieved | Preserve both original descriptors and attachment identities, supply the available file, and disclose the retrieval gap in `attachment_records` and coverage. Metadata-only delivery cannot establish a complete audit of the conversation. |

## 13. Attachments and metadata

An **attachment** is a file associated with a particular item, such as a PDF document or medical image. Files MAY be carried with a message or retrieved separately under the agreed binding. An attachment is content supporting an existing item function, not a new item type. Participants SHALL support attachment descriptors and their binding's agreed delivery modes; support for every file format or the ability to interpret every kind of image or document is not required.

### Attachment contents and identity

Each entry in an item's `attachments` list SHALL carry the following logical fields. File bytes may be represented as binary parts or encoded content; the binding defines their wire representation and association with the descriptor.

| Attachment field | Requirement | Meaning |
| --- | --- | --- |
| `attachment_id` | Required | Identifier unique within the containing item, including any amendment replacement; the complete reference also identifies its message and item |
| `description` | Required | What the file contains and how it relates to the item, with material limitations explicit |
| `media_type` | Required | Declared media type, such as `application/pdf` or `image/jpeg`; use `application/octet-stream` when the type is unknown and explain the uncertainty |
| `filename` | Optional | Original or suggested filename; it establishes neither file type nor content identity |
| `size_bytes` | Conditional | Required when bytes are included or offered for retrieval: nonnegative size of the file after transport decoding; otherwise include when known |
| `digest` | Conditional | Required when bytes are included or offered for retrieval: algorithm and digest value identifying the exact file bytes after transport decoding |
| `access` | Required | Availability at the time of the message: `available`, `restricted`, `unavailable`, or `unknown`; this declaration grants no permission |
| `content` | Conditional | File bytes when included with the message, associated unambiguously with this descriptor |
| `location` | Conditional | Retrieval reference when file bytes are offered separately, identifying how an authorized recipient can obtain the exact file version |
| `created_at`, `version` | Optional | File creation time with timezone and source-assigned version when known; omission means unspecified |
| `metadata` | Optional | Additional descriptive or domain attributes under an identified namespace or schema; include types, units, and schema version where needed for interpretation |

A descriptor claiming `available` SHALL provide `content` or `location`, or both. Access restrictions, retrieval requirements, and any known location expiry SHALL be explicit through the binding's access metadata. Retrieval authorization remains subject to section 2 regardless of an availability claim. If bytes cannot be supplied and their size or digest is unknown, those fields MAY be omitted; omission does not establish content identity or successful delivery. The item SHALL explain the limitation. Source attribution for factual attached content follows section 6; a digest verifies byte identity, not authorship, truth, or interpretability.

References SHALL distinguish attachment versions. Changed file bytes require a new content identity and a new message or an `AMEND` to the containing item; they SHALL NOT replace the bytes behind an existing attachment identity. An amendment's replacement contains the full revised item and its attachment descriptors. A reference to an attachment in that replacement identifies the amendment's message and item, plus the attachment identifier. Original descriptors and retained file versions remain part of history under the published retention rules. A renewed retrieval location for unchanged bytes MAY be supplied in a new linked `SUPPLY` identifying the original attachment reference and digest. Normal location expiry does not make a truthful earlier availability declaration erroneous.

Additional metadata MAY describe such properties as document title, author, language, page count, image dimensions, or acquisition context. Domain specifications or bindings define the meanings of specialized imagery or document metadata. Unknown optional metadata SHALL be preserved without inventing an interpretation; unsupported required meaning follows section 11. Attachment metadata is subject to the same subject, purpose, and disclosure checks as file contents.

### Delivery and processing obligations

Before acceptance, the binding SHALL associate included file parts with their descriptors and detect missing required parts or unsupported required representations. Rejection, when needed, follows section 9 and precedes item effects. Acceptance requires durable storage of included file bytes and descriptors; a receipt SHALL NOT imply retrieval of a separately located file, verified integrity, successful interpretation, or agreement with its content.

The sender SHALL provide accurate descriptors and maintain separately offered content for the agreed retrieval and retention period, or disclose its limits and an accountable alternative. A recipient SHALL verify a supplied digest before using the file as the identified content and report mismatch, inaccessible content, unsupported interpretation, or other processing failure against the exact attachment reference. Such failures SHALL NOT be treated as evidence that the underlying information is absent, false, or was never supplied. No participant is required to claim an interpretation it cannot perform.

When file retrieval or repair remains committed, its responsible participant SHALL report linked `STATUS` with owner, next action, and due time, using bounded retry and escalation under the binding. Attachment retrieval or repair SHALL NOT reset an answer deadline. If a necessary file cannot be supplied by that deadline, the supplier SHALL give a partial or unavailable answer explaining the missing scope and cause, alongside status for any pending work. A known inaccessible or mismatched file SHALL NOT be represented as a delivered answer to a request for that file. The recipient's acceptance of the enclosing message alone does not discharge outstanding file delivery or recovery.

### Required attachment sequences

The following sequences are normative requirements in addition to sections 10 and 12:

| Sequence | Required resulting state |
| --- | --- |
| A supply includes a PDF document and an image, each linked to its item with descriptions, media types, sizes, digests, and included bytes | Acceptance durably stores the bytes and descriptors. The recipient verifies file identity before use; acceptance alone establishes neither successful interpretation nor answer completeness. |
| A message points to a separately retrievable file, and its receipt is accepted before retrieval finishes | The message is accepted, but file delivery and verification remain distinct. Any committed retrieval or recovery retains its owner and deadline. |
| A file cannot be retrieved, its digest differs, or the recipient cannot interpret its format after accepting the message | The recipient reports the exact attachment and processing problem. Accepted history remains intact; accountable recovery and any answer due remain visible, without asserting substantive absence or retroactively rejecting the message. |
| A sender corrects a file and supplies changed bytes; separately, a retrieval location expires for an unchanged file | Changed content receives a new identity through a new message or amendment preserving history. A renewed location for unchanged content retains the original attachment reference and digest; expiry alone does not rewrite earlier history. |
| A recipient may see an item's text but lacks permission to see its attachment or descriptive metadata | No broader disclosure occurs. The authorized response distinguishes withheld content from unknown or technically inaccessible content to the extent permitted; a reference alone grants no access. |

## 14. Formal queries

A `REQUEST` MAY include a `query` object expressing its information need in a formal language or query mechanism. Its required `text` remains the readable question and context. The query is part of the request's meaning, not a new item type or a grant of execution authority. Baseline conformance requires preserving and handling its declared meaning under these rules, not support for every query language or execution engine.

### Query contents

| Query field | Requirement | Meaning |
| --- | --- | --- |
| `language` | Required | Unambiguous identifier for the query language or mechanism under the agreed binding |
| `version`, `dialect` | Conditional | Language or mechanism version and dialect when needed to determine the expression's meaning; an agreed binding default MAY supply them |
| `expression` | Conditional | Nonempty inline formal expression; required unless `expression_attachment` is present |
| `expression_attachment` | Conditional | Exact attachment reference to the formal expression under section 13; required when `expression` is absent |
| `data_model` | Conditional | Target data-model or schema identifier and version when needed for interpretation; an agreed binding default MAY supply them |
| `parameters` | Conditional | Named, typed values for query parameters not otherwise bound by the expression or agreed context, with units where applicable |
| `context` | Conditional | Other necessary interpretation context, such as dataset scope, library and terminology identifiers and versions, evaluation time, or timezone, when not fixed by the expression or agreed binding |

Exactly one of `expression` and `expression_attachment` SHALL be present. An attachment's media type identifies its representation; it does not replace the query's language and interpretation context. Necessary dependencies SHALL be identified precisely enough to determine their meaning; unavailable or inaccessible dependencies remain explicit limitations. Interpretation context supplied by binding defaults SHALL be reproducibly identified with the request and retained in its authorized history. Bindings SHALL define parameter types and application rules. Participants SHALL NOT silently alter parameter values, use a different language version or model, or supply defaults that materially change the requested meaning.

Language and data model SHALL remain distinct. SQL requires its applicable dialect and schema context; CQL identifies an expression language. FHIR alone does not identify a query mechanism: a request SHALL identify the actual mechanism, such as FHIR Search, and its necessary version and context. OMOP identifies a common data model and SHALL NOT stand in for the language of a query against that model. Domain-specific bindings or derived specifications define those identifiers and their interpretation; the baseline does not impose a healthcare language, model, or workflow.

### Interpretation and processing obligations

The request's `text`, formal expression, parameters, and context SHALL express the same information need. A material conflict or unresolved ambiguity SHALL trigger a linked clarification request or explicit inability; dependent processing waits for resolution. Participants SHALL NOT silently choose one conflicting representation as authoritative. A clarification or correction uses the ordinary request and amendment rules and SHALL NOT reset an agreed answer deadline. Any corrected query SHALL retain its earlier expression, parameter values, context, and amendment relationships in history.

Receiving a query grants no additional authority over datasets, disclosure, external actions, or data modification. The supplier SHALL verify the subject, purpose, actor, and permitted processing scope before dependent access or execution. A query does not compel literal execution by a particular engine. An alternative method MAY be used only when it satisfies the requested meaning and any agreed method requirements; its material differences and limitations SHALL be disclosed rather than represented as execution of the original expression. If the required scope or method cannot be met, the supplier SHALL explain that inability.

Before acceptance, missing required query fields, invalid required representations, or unsupported required meaning SHALL cause message rejection under sections 9 and 11, before any item effects. An otherwise processable query SHALL NOT be rejected merely because its answer is unavailable, its evidence is insufficient, or evaluation cannot finish immediately. After acceptance, a syntax, retrieval, dependency, translation, interpretation, or execution failure SHALL be reported through accountable `STATUS` and recovery under section 9, without retroactively rejecting the message. The supplier SHALL provide the linked answer or explicit partial or unavailable answer by the established deadline, alongside status for any pending work.

A query failure SHALL NOT be encoded as an empty successful result, zero, false, or proof that matching information is absent. A substantive empty result SHALL be distinguished from failure and qualified by the dataset, period, access limits, and search or evaluation coverage. Language translation and result conversion SHALL preserve meaning or disclose unresolved differences; dependent use waits when those differences affect interpretation. Query success alone establishes neither answer completeness nor satisfaction.

Original query declarations, including parameters and context, are part of the immutable request retained for audit. Attached expressions and retained versions follow sections 12 and 13. Audit delivery of a historical query SHALL NOT execute it or create a new answer duty for that query.

### Required formal-query sequences

The following sequences are normative requirements for supported query capabilities, with rejection of unsupported required meaning required of all bindings:

| Sequence | Required resulting state |
| --- | --- |
| A supported formal query, its typed parameters, and readable text express the same need; authorized processing succeeds | The supplier returns a linked `SUPPLY` identifying the scope evaluated, sources, coverage, and limitations. Results use ordinary data, text, or attachments; successful execution alone does not establish completeness. |
| Readable text requests one population or period while the expression or its parameters specify another | Dependent processing waits for clarification or correction. Neither representation silently overrides the other, and the answer deadline remains unchanged. |
| A message requires an unsupported language or omits required query meaning, and the problem is detected before acceptance | The entire message is rejected with the specific problem before item effects. Supported items in the same rejected message do not take effect. |
| An accepted query cannot be evaluated because an attached expression, library, dataset, translation, or execution step fails | Report accountable recovery and an explicit partial or unavailable answer when due. Preserve acceptance and distinguish the failure from an empty successful result or substantive absence. |
| A query succeeds with no matching records within a restricted dataset, or a different method is used to answer it | Report the actual dataset, method, and limits. Do not extend the absence claim beyond checked coverage or imply that the original expression was executed when it was not. |
