---
title: Migration Notes
weight: 130
category: Reference
---

# Migration Notes

This is a new consolidated working revision, `unified-draft-4`, proposed
15 November 2026. It is not a relabeling of Baseline v0.80, PA v0.73, the earlier
published `draft`, or the experimental `COIN-PA-EXEC/0.71-1` binding.

## Base editorial revision

This proposed edit to the `unified-draft-4` working text keeps the same 28 Base
requirement labels and makes them easier to read, implement, and cite. It has not
been assigned a new version; the existing validation record describes the earlier
text.

- Every normative statement now sits inside a labeled requirement and uses a BCP 14
  keyword. Text outside requirements is informative. Findings cite a label and
  quote the sentence they check.
- A normative Terms section defines required meaning, material, consequential,
  accountable recovery, and related terms.
- A short informative example shows one answered request.
- Messages may carry `agreement`, and must once more than one agreement revision
  has applied (`coin-context`).
- `partial` and `unavailable` answers should code their causes in `gap_reasons`
  (`coin-coverage`).
- The agreement names a reconciliation procedure for references, amendment
  conflicts, and lifecycle claims still unresolved at their checkpoint
  (`coin-context`, `coin-references`, `coin-conflict`, `coin-lifecycle`).
- Expanding a REQUEST by `replace` starts a separate deadline for the added scope
  (`coin-amend`).
- Retraction takes effect on acceptance without supplier consent (`coin-answers`).
- Only the original sending participant, through any authorized actor, may amend
  (`coin-amend`).
- Every rejected message has no item effects, not only one rejected for required
  meaning (`coin-atomicity`).
- The binding defines how deployments publish limits, retention defaults, and
  escalation routes; the agreement governs them (`coin-auth`).

## Requirement label revision

`unified-draft-4` replaces opaque letter-prefixed requirement labels with explicit,
clickable `#coin-...` anchors and `#coin-pa-...` for PA. For example, `B-AMEND`,
`B-CONFLICT`, and `B-CORRECTIONS` become `coin-amend`, `coin-conflict`, and
`coin-corrections`; `PA-CORRECTIONS` becomes `coin-pa-corrections`. A displayed
label starts with the word "Requirement". The registry records each old name in
`legacy_ids`, and tests/referee records cite the canonical identifier without the
URL's `#` delimiter. Archived source assertions and prior results retain their
original names. The AMEND section now separates amendment obligations from the
broader correction/notification obligations. These are labeling and editorial
changes; message functions and obligation meanings are preserved.

## Domain-defined priority revision

`unified-draft-3` adds optional coded REQUEST `priority` and optional REQUEST/STATUS
`timing_policy` references. Domain specifications define all priority values,
ordering, defaults and change authority; neither the Base nor this binding supplies
an enum or an implicit default. `due_at` remains available for specific time
constraints but is no longer required on active/waiting STATUS. Agreements supply
effective response/progress/escalation timing and prevent indefinite deferral.
Priority changes cannot silently reset clocks or relax established deadlines.
This is an intentional working-draft wire change; the previous package and its
validation evidence retain their original version/fingerprint.

## Critical-review revision

`unified-draft-2` tightens the first unified draft. Partial answers no longer
discharge answer duties; cross-conversation/wrong-recipient answers cannot close
work; lifecycle state is isolated by conversation. Receipts identify a JCS/SHA-256
message digest, STATUS can encode history and resumption/fallback, audit has a
continuation and exclusion model, and optional referee powers require explicit
consent. Security/privacy requirements and an implementer guide are now explicit.
These are intentional changes to an unpublished working draft, not a promise of
wire compatibility. Historical results and the first validation report retain
their original versions. No published release has been silently relabeled.

## Decisions and sources

The source repository commits and input hashes are recorded in
`provenance/source-inputs.json`. The previously uncommitted Baseline v0.80 input
is preserved under `provenance/inputs/`; the research repository is not edited.
The original published pages remain available in the source Git revision.

| Earlier design | Unified decision |
| --- | --- |
| Separate Disclosure and Inquiry protocols; one model per Profile | One exchange model; patterns compose within a Profile. Old URLs become explanatory migration pages. |
| Concrete Disclosure operations and preparer duties | Preserve requirements discovery, clarification, evidence checks, and preparation as structured REQUEST operations and Profile capabilities. |
| Native Criteria required for Disclosure | Optional shared representation; supported versioned alternatives may be selected by a Profile. |
| Published Profile and Capability definitions | Adopt their explicit workflow/access requirements, with Base compatibility and declared role/class scope. |
| Baseline v0.80 messages, obligations, audit, files, and formal queries | Preserve meanings and provide a concrete binding, shared Content, and observable test scopes. |
| Separate PA assessment wire record | Use the common assessment model; PA requires applicability and retains issue/disposition/decision distinctions. |
| Participant Activity Record and shared transcript | Linked views with stable identities, original versions, and separate access/acceptance evidence. |
| AI-specific Preparer definition | Role semantics apply to people, deterministic services, and AI-assisted implementations. |

## Wire changes

This is an intentional incompatible draft binding. Canonical fields use snake_case.
The published Criteria metadata fields are normalized into `kind`, `id`, `version`,
`title`, and `sources`; `valueSet` becomes `value_set` with a versioned `id`.
Example root identifiers that were local names receive the `urn:coin:criteria:`
prefix; their source-to-target mappings are recorded in
`provenance/criteria-conversions.json`. Local criterion and expression IDs remain
unchanged.
The existing five example statements, logical operands, and terminology codes are
preserved and checked against source snapshots. Both source and converted hashes
are retained. Conversion does not validate their clinical meaning.

Legacy Disclosure HTTP responses do not establish the new durable receipt
guarantee. An adapter must add actual storage, stable logical request identity,
obligation tracking, and accountable recovery; it cannot manufacture acceptance
from a successful HTTP status. Old `clarified` maps to a scoped interpretation;
`meets`/`does-not-meet`/`unresolved` map to common findings without becoming a
business decision. Legacy evidence `format`/`url` map to common Content
`media_type`/`location`; byte identity and availability must be established where
the new binding requires them.

## Acid-test migration

Historical studies, implementations, fixtures, evaluations, failures, and freeze
records remain in `COIN`. The [migration inventory](../conformance/legacy-tests.json)
lists source test methods, hashes, requirement mappings, disposition, and remaining
coverage. It distinguishes portable intent, binding/configuration choices,
research-harness checks, PA-specific behavior, and assertions requiring review.
No historical result is counted as a pass for this revision.

Generic tests are runnable without Docker or medical data. Sandbox integrations
consume an exact package fingerprint and retain independent run evidence. Four
rounds and particular time intervals remain experimental choices. Legacy issue
identity and handoff ambiguities are not silently promoted into new requirements.

## Implementation and validation boundary

This revision provides normative documents, schemas, examples, artifact validation,
bounded synthetic trace checks, and a sandbox integration plan/fixture audit.
It does not introduce working provider/payer agents or a production COIN service.
Actual restart/delivery probes, staged correction runs, model experiments, source
adjudication, and qualified review remain separately identified work.

The HTTP and source-data checks are repeatable with the documented commands.
The validation report records exact package hashes and exercised checks. A build
or checker pass is not endpoint, clinical, security, or operational certification.
