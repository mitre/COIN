# Critical review of the unified COIN specifications

Review date: 15 November 2026. Reviewed baseline: `unified-draft-1`. Resulting
working revision: `unified-draft-2`. This is the same author's critical review,
scripted provider/payer roleplay, and reference implementation testing. It is not
independent stakeholder approval, clinical adjudication, or standards-body review.

## Assessment

The architecture is useful: one small exchange model with a domain-neutral Base,
shared requirements/evidence, and a PA specialization. The first unified draft
was too optimistic about what its tests demonstrated. Schema validity and a
checker validating its own vectors were not enough to establish workable duties.
Four failures were reproduced before correction; the literal baseline traces and
observed results are in `baseline-counterexamples.json`. The prior complete source
and validation record are preserved in `baselines/unified-draft-1.zip`.

The revised draft is suitable for standards working-group discussion and focused
implementation experiments. It is not ready for a final ballot or a production
conformance program. The remaining gates below are substantial.

## Findings and disposition

| Finding | Consequence | Disposition and evidence |
| --- | --- | --- |
| Partial SUPPLY incorrectly marked the duty answered | A party could falsely close an incomplete exchange | Fixed checker/state rules; retained failing baseline and regression vector; actual HTTP roleplay asserts open duty. |
| Answer checked supplier but not requester/conversation | A message elsewhere could discharge this request | Fixed all three boundaries; regression vectors and 48 generated boundary combinations. |
| Completion considered every conversation's work | Unrelated pending work blocked a valid closure | Isolated lifecycle state by conversation; retained false-positive baseline. |
| Receipt referred only to a reusable message ID | Rejection of changed content could be confused with original acceptance | Mandatory JCS/SHA-256 attempted-message digest; real changed-body retry and formatting invariance probes. |
| Handoff check required identical work and checkpoint times | A legitimate earlier checkpoint was rejected | Earlier checkpoint is permitted within the accepted work deadline; dedicated regression. Later checkpoints cannot silently extend it. |
| Lifecycle prose required fields the wire schema could not express | Implementers had to invent private fields | Added checkpoint/previous/resumption/fallback fields and conditional requirements. |
| Audit had no concrete continuation/access-recheck contract | Pages could drift or disclose data after revocation | Added continuation/exclusion rules; actual fixed-boundary, cross-requester/cross-checkpoint, later-event and revocation probes. |
| Retention/audit wording could imply unlimited history disclosure | Conflicting retention, privacy, and completeness promises | Explicit authorized scope, expiry/deletion limitations, protected originals versus derivatives. |
| Operational logs said to retain complete payloads unconditionally | Credentials and unnecessary sensitive fields could be overcollected | Corrected Activity Record rules; explicit secret exclusion and protected custody. |
| Referee powers and consent were descriptive only | A relay or observer could be mistaken for an enforcement authority | Added agreement/consent/action artifacts, scoped powers, findings, challenge and failure contracts. |
| A cooperative gate could be bypassed by direct delivery | Misbehaving parties could avoid the referee | Recipients now enforce gate-required clearance; real direct, forged-locator and wrong-body clearance probes. |
| Observer output could look like an allow action | Observation could be mistaken for authorization | Observer emits assurance-report only; explicit regression in the referee experiment. |
| Security/privacy rules were too dispersed | Vendors lacked an actionable threat boundary | Added a threat table, minimization, URL/file/query handling, scope/revocation, no-store and limits. |
| First draft lacked a practical entry path and formal status | Readers could confuse working prose, examples and certification | Added implementer guide/glossary/transitions and status/normative references/readiness gates. |
| Repeated real restarts exposed a readiness-file race in the harness | A test could fail before exercising its intended scenario | Fixed atomic readiness publication; classified as a harness defect, not a protocol failure. |

## Readability and coherence

The Base still has many obligations. The guide now presents the terms that
implementers repeatedly confuse, a minimum implementation sequence, and delivery
versus work transitions. Normative rules remain separate from informative guides,
examples, reviews and test claims. The same Content/file representation applies to
queries, evidence and attachments. Applicability metadata cannot silently change a
Criteria graph. Processing delegation cannot silently change a request's supplier.

Readable message text is intentionally retained: the protocol is not restricted
to one policy language or a universal clinical ontology. This flexibility means
semantic understanding cannot be established by a JSON Schema alone. Profiles
must identify their required representations and source-based interpretation.
The standard should resist adding a new message type for every workflow event.

## Payer perspective

The separation of preparation, actual submission, findings, and authorization
protects decision authority and makes evidence scope explicit. Criteria disclosure
can be scoped and versioned; private decision logic is not automatically public.
The revised reciprocity rule requires a material basis for additional evidence,
consideration of alternatives, and reconsideration of consequential corrections.

Risks remain: operational burden, clear ownership of response deadlines, private
policy/version applicability, authorization of automated business transactions,
and integration with actual review/appeal systems. A payer cannot treat a schema
failure or network outage as clinical evidence or provider nonresponse. Synthetic
approval screens and a referee's protocol verdict are insufficient justification
for an actual authorization outcome.

## Provider perspective

The provider gets explicit requirements scope, accountable questions, linked
dispositions, source-preserving correction, and protection against repeatedly
requesting already resolved or unused alternative evidence. Partial answers and
technical inability no longer disappear into a completion flag. A provider can
challenge an exact issue or referee finding while preserving the actual deadline.

The provider also owes truthful provenance, relevant conflicting evidence, and
correction notification. It cannot claim submission or accepted review merely
because it sent a packet. Human usability, documentation burden, urgent fallback,
and mapping local records into the requested representation need provider-led
evaluation; this scripted review cannot supply that acceptance.

## Vendor and implementer perspective

The schemas and binding now encode more of the prose. Immutable identity,
receipt-body binding, atomic local acceptance, retained work, namespace ownership,
bounded retries, expiry and explicit wire fields reduce private interpretations.
The reference runner demonstrates actual receiver persistence and failure probes.

Important limits remain. The two roles share the same transport implementation;
separate SQLite files are not independent-vendor interoperability. External
transactions need their own idempotency/reconciliation. The receiver is deliberately
a test instrument: its test controls, local tokens and failpoints must never be
deployed. Qualified implementers must choose and test concrete identity, keys,
clock/calendar agreements, business adapters, version publication and operational
recovery. The checker does not implement every normative rule.

## Data safety advocate perspective

Audit and a referee both create additional sensitive-data recipients and stores.
Their usefulness does not justify universal access. The revision covers purpose,
authorized scope, minimization (including filenames/image headers/metadata),
retention/revocation, secret handling, safe derivatives, and non-disclosing errors.
Actual tests deny wrong-principal/wrong-subject delivery, cross-cursor audit access,
post-revocation replay, cross-member SQL reads, writes and attachment attempts.

These tests do not establish production identity security, safe PDF/DICOM decoding,
general SQL/query isolation, malicious model resistance, storage/key protection,
or compliance with any particular law. Deployment privacy review must include
patient-facing rights/processes, lawful access/retention decisions, incident
response and administrators, not just encrypted transport. Production URL and
document pipelines still need dedicated abuse tests.

## Referee-in-the-middle

A referee belongs in the Base as an optional assurance capability with explicit
agreement, not as a mandatory sixth message type or a new source of clinical
authority. Observation, relay, gating and delegated acceptance have different
obligations. Both parties and the referee consent to the exact revision before
enforcement. The agreement states access, powers, conflicts, validity, retention,
failure policy and challenge route. A receipt is not consent.

To prevent bypass, recipients enforce required gate clearance themselves on all
paths and verify the exact message digest and current grant. Merely routing
cooperative agents through a monitor is inadequate. The experiment exercises a
trusted test-control lookup; production proof/key federation is explicitly still
deployment work. Observer reports never become allow/block actions.

The same referee rules block false completion by provider and payer. Each action
retains the attempted message, considered observation IDs, a unique evidence ID,
and its narrow basis. A party can request review of a finding; the referee owes a
response and corrects its own errors. Independent escalation, neutrality/conflicts,
availability and replacement need real governance. No referee can prove truth or
fairness from hidden or fabricated evidence simply by validating protocol formats.

## Standards organization readiness

The revision now has clearer requirement language, normative/informative boundaries,
references, conformance classes, threat/privacy analysis, wire definitions,
positive/negative cases and retained executable evidence. These improve a working
draft; they do not confer standards status.

The remaining release gates are:

1. Two genuinely independent implementations, including interoperability in both
   directions, delayed/out-of-order references, comprehensive lifecycle/correction,
   deadline/calendar and audit reconciliation tests, and explicit coverage gaps.
2. Real payer, provider, vendor, privacy/security and clinical/operational review.
   Use disputes and incomplete cases, not just successful authorizations, in studies.
3. A concrete authenticated referee proof/lookup profile, rotation/revocation,
   production bypass tests, outage/replacement exercises and external challenge
   adjudication. Independence is a governance property, not a role name.
4. Profile-specific source/terminology/clinical mapping validation and actual
   business adapters. Do not infer benefit, fairness or correctness from agreement
   between two automated parties or a simulated PAS approval.
5. Immutable versioned publication, identifier/extension stewardship, compatibility
   and errata policy, licensing/IP review, and an identified standards process.

The review used [BCP 14](https://www.rfc-editor.org/rfc/rfc8174.html) for requirement
language, [RFC 3552](https://www.rfc-editor.org/rfc/rfc3552.html) and
[RFC 6973](https://www.rfc-editor.org/rfc/rfc6973.html) to frame security/privacy
questions, and the [W3C Process](https://www.w3.org/policies/process/20250818/)
as one example of review and implementation-evidence expectations. These are
comparison points, not a claim that W3C or IETF endorses COIN.

## How to continue strengthening it

Freeze this reviewed package and ask Adam or another implementer to implement a
small receiver from the documents without reading the reference receiver. Record
every clarification needed. Exchange traffic with a separately built peer, then
mutate delivery, identity, timing, policy revision, source availability and
authority. Require an independent reviewer to adjudicate evidence and capability
claims. Add a regression for each confirmed defect, revise the normative source,
and rerun only the affected probes plus the release checks. Preserve incomplete
runs and disagreements alongside passes.
