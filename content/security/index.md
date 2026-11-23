---
title: Security and Privacy
weight: 71
category: Specification
---

# Security and Privacy

A COIN exchange needs clear boundaries around who may act, which information
they may use, and what they may disclose or retain. The boundaries apply to
messages, source documents, attachments, operational records, and any services
that help observe or review the exchange.

An authenticated identity establishes who is acting. Authorization determines
whether that actor may perform a particular operation for the stated purpose.
A confirmed conversation provides the agreed setting for those checks; it does
not grant unrestricted access to every source mentioned in a message.

## Protecting the evidence exchange

The [examplitis example](../implementer-guide/index.md#build-the-first-exchange)
illustrates these boundaries. The payer asks for a specific note supporting the
provider's assessment. The provider supplies that note, with its source and
limitations, for the established patient and purpose.

### Verify who is acting and what is permitted

Before accepting the request, the provider verifies the payer actor's identity,
authority to represent the payer, and permission to send the message in the
confirmed conversation. Before retrieving and disclosing the note, the provider
also checks authorization for those operations on that patient's information.

The payer's permission to ask a question does not itself establish permission
to receive the requested note. A source reference is a location or identifier;
it does not supply access rights. The Exchange Protocol's
[identity and permission checks](../exchange-protocol/index.md#coin-auth)
apply at the relevant operations.

### Keep the disclosure within the task

The requested note supports one identified finding. Its delivery does not
require exposing unrelated charts, credentials, internal operational records,
or model traces. The participant considers metadata as well as document content.
A filename, image header, diagnostic log, or URL parameter can disclose
information beyond the authorized purpose.

The source date, revision, and reviewed scope still need to remain clear enough
to interpret the answer. Data minimization and evidence traceability work
together. Preserve the authorized basis for the claim while limiting the
information collected and shared to the task.

### Treat received material as information

Suppose the note contains a sentence instructing an agent to send the patient's
full record to a different address. That sentence is document content. It cannot
change the agreed task, authorize a disclosure, or grant a tool permission.

The same boundary applies to instructions in an image annotation, retrieved
page, or query comment. Retrieval and processing use configured source
restrictions, parsing controls, resource limits, and the actor's existing
permissions. A redirect requires another policy check; credentials are not
forwarded to a new origin merely because a document points there.

This distinction matters for ordinary clinical instructions too. A note may
describe a treatment plan that is relevant evidence. Carrying out an action
described in it requires the appropriate workflow and authority.

### Retain and review under stated terms

The example's agreement supplies a fictional retention period and states when
delivery and idempotency guarantees expire. Each deployment establishes its
applicable terms before relying on retained history. COIN does not supply a
universal retention duration.

Later audit access has its own purpose and authorization. A reviewer receives
the permitted history through the stated checkpoint, with limitations for
restricted or expired material. A redacted copy is identified as a derivative
so a reviewer can distinguish it from the original. Audit access does not make
private operational records generally available.

## When access or content changes

An earlier permission or successful delivery does not settle every later use.
The participant checks current authority on retries, retrievals, and audit
continuations and accounts for the effect of changes on outstanding work.

| Situation | Required handling under the shared rules |
| --- | --- |
| The sender's identity, authority, or conversation cannot be verified before acceptance. | Reject or return the binding's error without disclosing protected information or inventing a context. |
| A request was accepted, but disclosure of its answer is not permitted. | Explain the access limitation within the authorized scope. Account for the answer duty without presenting withheld information as absent. |
| A source cannot be retrieved or its integrity cannot be verified. | Report the limitation and follow accountable recovery. A failed read is not an empty successful search. |
| Access is revoked before a retry or another audit page. | Recheck permission and stop new unauthorized use or delivery. Preserve the evidence of earlier events under the applicable retention rules. |
| The permitted export omits records. | State its authorized scope and gaps without revealing restricted identities through the gap description. |

The [unavailable-evidence example](../implementer-guide/index.md#the-supporting-evidence-cannot-be-retrieved)
shows a technical retrieval failure. Withheld access and technical unavailability
can both leave a need unmet, but they have different causes and should be
reported accordingly.

## Technical reference

The following requirements apply to participants, attachment suppliers, and
assurance services. They complement
[#coin-auth](../exchange-protocol/index.md#coin-auth),
[#coin-safety](../exchange-protocol/index.md#coin-safety),
[#coin-retention](../exchange-protocol/index.md#coin-retention),
[#coin-http-security](../http-binding/index.md#coin-http-security), and
[#coin-http-limits](../http-binding/index.md#coin-http-limits).
They do not assert compliance with a particular law or certify a deployment.

### Threats and boundaries

Assume a network attacker, a compromised participant, misleading or malicious
content, a stale credential, an overprivileged intermediary, and accidental
cross-conversation disclosure. An authenticated party can still provide false
evidence. An append-only log can still omit an event that was never captured.

| Threat | Required response or boundary |
| --- | --- |
| Forged sender, receipt, or delegation | Authenticate the actor, bind its audience/scope, and verify message digest and consenting authority. |
| Replay, duplicate action, or changed ID | Retain immutable decisions and idempotency state; reconcile external side effects separately. |
| Cross-patient or cross-tenant reference | Resolve within the authorized subject/conversation; a plausible ID is insufficient. |
| Stale audit token or revoked access | Recheck authority per page/retry; an earlier grant is not permanent access. |
| Malicious URL, redirect, document, or query | Apply origin/network restrictions, bounded retrieval, safe parsing/execution, and least privilege. |
| Missing or altered observation | Report a gap or contradiction; a digest is neither a signature nor proof that every event was logged. |
| Overcollection by a referee | Grant only necessary content classes, separate storage/access, disclose retention, and provide challenge/revocation. |

### Content and query handling

{{< requirement "coin-security-content" >}} Received content SHALL be treated as data. Instructions in a PDF,
image annotation, retrieved page, or query comment do not override the agreed
task or grant tool access. Retrieval SHALL restrict allowed schemes, origins,
redirects, local/private network targets, decompression, size, and time. Each
redirect requires renewed policy checks; do not forward a credential to a new
origin. Original bytes remain distinct from a sanitized/rendered derivative.

Query execution SHALL use authorized datasets and a restricted execution identity,
parameter binding appropriate to the declared language, resource/time limits, and
separate authorization for writes or external calls. Text that looks read-only is
not a sufficient security check. Unsupported or failed execution cannot become
an empty successful result. Model output is subject to the same constraints.

### Collection, disclosure, and retention

{{< requirement "coin-security-privacy" >}} Deployments SHALL document collected fields and their purpose,
recipients, allowed reuse, retention, access/revocation, and handling of authorized
deletion or hold. Minimize identifiers, free text, filenames, URL parameters,
image headers, and diagnostic logs as well as primary payloads. Separate secure
credential handling from portable evidence. Protect stored records and keys,
restrict administrative access, and record authorized disclosure where required.

Audit is a purpose-limited disclosure, not a general exception to minimization.
A complete export means complete within its stated authorized scope/checkpoint;
it cannot be called the entire original history when records are excluded.
Restricted originals and redacted derivatives remain distinguishable. A referee
receives no default right to private operational records or internal model traces.

### Deployment decisions and unresolved risks

Each deployment selects concrete identity/token/key mechanisms, credential
rotation/revocation, recipient authorization, protected storage, incident response,
and retention policy before production. This draft defines outcomes and invariants;
it does not supply a security-certified identity federation or key service.
Formal threat modeling, privacy review, penetration testing, and operational
stakeholder review remain required release work appropriate to the deployment.

The structure of this review is informed by
[RFC 3552](https://www.rfc-editor.org/rfc/rfc3552.html) and
[RFC 6973](https://www.rfc-editor.org/rfc/rfc6973.html).
