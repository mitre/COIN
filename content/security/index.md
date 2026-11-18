---
title: Security and Privacy
weight: 95
category: Conformance
---

# Security and Privacy

These requirements apply to participants, suppliers of attachments, and assurance
services. They complement [#coin-auth](../base/index.md#coin-auth), [#coin-safety](../base/index.md#coin-safety), [#coin-retention](../base/index.md#coin-retention), [#coin-http-security](../http-binding/index.md#coin-http-security), and [#coin-http-limits](../http-binding/index.md#coin-http-limits).
They do not assert compliance with a particular law or certify a deployment.

## Threats and boundaries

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

## Content and query handling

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

## Collection, disclosure, and retention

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

## Deployment decisions and unresolved risks

Each deployment selects concrete identity/token/key mechanisms, credential
rotation/revocation, recipient authorization, protected storage, incident response,
and retention policy before production. This draft defines outcomes and invariants;
it does not supply a security-certified identity federation or key service.
Formal threat modeling, privacy review, penetration testing, and operational
stakeholder review remain required release work appropriate to the deployment.

The structure of this review is informed by
[RFC 3552](https://www.rfc-editor.org/rfc/rfc3552.html) and
[RFC 6973](https://www.rfc-editor.org/rfc/rfc6973.html).
