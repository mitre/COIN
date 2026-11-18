---
title: Evidence and Findings
weight: 60
category: Shared Components
---

# Evidence and Findings

Shared artifacts organize information without changing its conversational
function. A SUPPLY may contain an artifact in `data`; REQUESTs identify the exact
information need or artifact operation. Ordinary facts and answers need no artifact
label. Arbitrary domain data remains permitted under the agreed binding.

## Identity and provenance

{{< requirement "coin-artifact" >}} Artifacts have a `kind`, stable `id`, and immutable `version`.
An artifact reference identifies `id` and `version`, with optional `kind` and
retrieval `location`. Source policy versions and effective dates remain separate.
Changed content receives a new artifact revision. Reissuing a representation
does not silently amend a previously sent message or settle its consequences.

The concrete artifact types in this package are `criteria`, `requirements`,
`evidence`, `assessment`, `interpretation`, `activity-record`, `assurance-report`,
`audit-history`, and the PA report kinds. A Profile may define additional types
without weakening the Base. Required unknown meaning is rejected; arbitrary
SUPPLY data is not silently interpreted as a known artifact merely because it
contains similarly named fields.

Sources retain `origin` and known `version`, `date`, `location`, and `access`.
Use firsthand attribution when appropriate. Reporting, extraction, mapping, and
inference remain distinct. These fields do not establish truth by themselves.

## Content and attachments

{{< requirement "coin-content" >}} Content contains `media_type`, `access`, and exactly one of inline
`content` or absolute retrieval `location` when actual content is offered.
`access` is `available`, `restricted`, `unavailable`, or `unknown`. Inline content
may be a JSON object or text. Binary inline content uses `encoding: base64` with
standard padded RFC 4648 encoding and no line breaks. `encoding` is absent for
unencoded JSON/text. The media type describes decoded content, not its transport.
Unsupported required media types follow the binding's rejection/recovery rules.

An attachment descriptor has `attachment_id`, `description`, `body` (Content),
optional `filename`, `created_at`, source `version`, and namespaced `metadata`.
Its body includes `size_bytes` and `digest` whenever file bytes are included or
offered for retrieval. A digest contains `algorithm` and `value`; this binding
supports `sha-256` with 64 lowercase hexadecimal digits. It covers exact decoded
file bytes, not base64 characters or an unspecified reserialization of JSON.
Structured inline evidence need not pretend to be a serialized file.

Unavailable descriptors may omit unknown bytes, size, and digest with a stated
limitation. `available` requires content or a usable authorized location. Declared
availability is not permission. Known expiry and retrieval arrangements remain
explicit. The receiver SHALL verify offered file identity before dependent use
and report integrity, access, decoding, or interpretation failure against the exact
attachment reference. A digest establishes byte identity, not authorship or meaning.

Attachment IDs are unique within an item, including any amendment replacement.
A replacement attachment is referenced through the amendment's message/item IDs.
Changed bytes require a new content identity and new message or amendment.
Renewing a location for unchanged bytes may use a new linked SUPPLY identifying
the original attachment and digest. Expiry alone does not falsify an accurate
earlier availability declaration. Retained older versions remain inspectable.

## Evidence

An `evidence` artifact contains `scope`, `sources`, and `representation` (Content).
It may identify the requirements or targets it addresses. Scope preserves the
patient/subject, service, episode, population, and time relationships needed to
interpret the evidence. Sources can be restricted; a reference grants no access.
Claims of absence or exhaustive evidence need actual retrieval coverage.

## Findings and assessments

{{< requirement "coin-findings" >}} An `assessment` artifact identifies the exact `requirements`
artifact reference, unique assigned `targets`, and `findings`. Each finding has
`target_id`, `state`, `explanation`, and `basis` content references. A target without
a finding is unassessed. Its state is not inferred as unresolved or negative.
When `applicability` is reported it is `applies`, `does-not-apply`, or `unknown`;
unknown applicability requires an unresolved finding. A Profile may require this
field. Findings preserve supporting and conflicting evidence and actual checked
scope; absence claims refer to the completed retrieval evidence.

Separate revisions retain earlier findings and their basis. An expression finding
identifies operand findings, and its result SHALL agree with the Criteria rules.
A satisfied finding is not an authorization. A not-satisfied finding about one
item does not exclude another qualifying item or settle a whole policy.

## Interpretations and assurance reports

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
