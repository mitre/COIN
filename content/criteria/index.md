---
title: Requirements and Criteria
weight: 50
category: Shared Components
---

# Requirements and Criteria

Requirements can be supplied as structured Criteria, existing CQL or questionnaire
artifacts, scoped prose, or another agreed representation. A Profile identifies
what is supported and required. The Base does not prescribe a universal policy
language or require disclosure of private decision logic. Scope and limitations
of disclosed requirements SHALL be explicit; a matched result does not establish
that every requirement in a broader workflow was disclosed.

## Requirements exchange

Use REQUEST.operation `requirements`, followed by ordinary linked SUPPLY.
A successful result supplies a versioned `requirements` artifact with `scope`,
`authority`, `sources`, and a Content `representation`. A `needs-context` result
is a partial answer explaining the gap and may include a linked clarification
REQUEST. A `not-found` result is an unavailable answer explaining the limitation,
not a claim that there are no requirements. Processing failures follow Base recovery.

The artifact's `outcome` is `matched`, `needs-context`, or `not-found`.
`matched` requires `sources` and `representation`; the other outcomes omit the
representation and require `explanation`. `needs-context` additionally carries
nonempty `needed_context` entries with `field` (a JSON Pointer within the request
context) and `reason`. Artifacts retain `context` or an exact `request_ref`,
together with the issuing authority and scope. Artifact identity and revision
identify this scoped response; any represented Criteria set keeps its own identity
and revision. These outcomes do not replace the enclosing SUPPLY's answer
completeness or create permission to switch policy.

Clarification and preliminary evidence checks use operations `clarify` and `check`,
an exact `requirements_ref`, and `target_id` where applicable. The readable request
text states the question. Each question is interpretable with its explicit
references; an implicit private chat history is not required. A clarification
explains the identified revision, not an unannounced new policy. Changed
requirements receive a new version and trigger affected-work review.
An evidence check uses the [common assessment format](../evidence/index.md), and
does not create an authorization or permanently disqualify other evidence.

## Optional Criteria representation

{{< requirement "coin-criteria" >}} A native Criteria artifact has `kind: criteria`, immutable `id`
and `version`, `title`, nonempty `sources`, a nonempty `criteria` array, and an
`expressions` array which may be empty. Each criterion has a unique `id`, readable
`statement`, and optional terminology `bindings`. Each expression has a unique
`id`, `operator`, `operands`, optional `description`, and conditional `count`.
Criterion and expression IDs share a namespace. Optional `result` explicitly
identifies one expression as the overall result; it is omitted when expressions
is empty. Names, order, and unreferenced roots do not imply a default result.

| Operator | Operands | Count |
| --- | --- | --- |
| `all`, `any` | One or more distinct references | Absent |
| `not` | Exactly one reference | Absent |
| `at-least` | One or more distinct references | 1 through operand count |
| `at-most`, `exactly` | One or more distinct references | 0 through operand count |

References SHALL resolve within the set and form an acyclic graph. Statements,
terminology, and expressions SHALL agree. Independently assessable requirements
and alternatives have separate IDs. Qualifications about the same person,
encounter, specimen, event, period, or treatment episode SHALL remain linked;
unrelated events cannot jointly satisfy a requirement for one event.

## Findings and missing evidence

Criteria and expressions are assessed as `satisfied`, `not-satisfied`, or
`unresolved`. Not yet assessed differs from assessed as unresolved. The Profile
defines the input scope and when collection is sufficiently complete to assess.
Applicability, when reported, is a separate dimension; unknown applicability
cannot justify a definite positive or negative finding.

Applicability metadata does not silently rewrite an expression graph. Represent
source-dependent conditions explicitly in Criteria predicates/expressions or the
selected alternative policy representation. A source requirement that does not
apply SHALL NOT itself justify an adverse outcome. The Profile identifies its
applicability and aggregation rules; unknown applicability is not an exclusion
or a reason to assume either satisfaction or failure.

A missing record does not prove an underlying fact false. A documentation
predicate about a specified submission may be not satisfied after an adequate
completed check finds the required document absent. Apply the source's actual
predicate and absence rules. Inaccessible or unfinished retrieval is not a
completed empty collection. Conflicting evidence remains explicit.

Let S count satisfied operands and U count unresolved operands:

| Operator | Satisfied | Not satisfied |
| --- | --- | --- |
| `all` | Every operand satisfied | Any operand not satisfied |
| `any` | Any operand satisfied | Every operand not satisfied |
| `not` | Operand not satisfied | Operand satisfied |
| `at-least` | S >= count | S + U < count |
| `at-most` | S + U <= count | S > count |
| `exactly` | S = count and U = 0 | S > count or S + U < count |

All other cases are unresolved. `any` is inclusive; negation preserves uncertainty.
Count operators count directly referenced findings, not clinical events or records.
Different IDs alone do not establish independent meaning. Automated structural
and logical validation does not establish faithful policy interpretation.

## Terminology and source fidelity

A binding names a `term` from its statement and exactly one nonempty `codes`
array or `value_set` reference. Codes identify `system`, `code`, and optional
`version`/`display`; value sets identify `id` and any necessary `version`.
Bindings are actual accepted-concept restrictions, not search hints. Descendants
are not implicitly included. Applicable terminology releases and expansions
SHALL be established; unavailable terminology is not an empty accepted set.
Alternate evidence representations may establish an accepted concept through a
supported equivalence without broadening its meaning. Terminology match alone
does not establish context, timing, or event status.

Requirements representations preserve their source and distinguish policy
version, artifact revision, interpretation, and effective evaluation date.
Clarifications identify the issuing authority and reliance scope. Cached reliance
requires an explicit validity interval; expiration prevents new reliance without
retroactively changing an external decision. An interpretation that changes
meaning requires correction and affected-recipient notification.

## Examples and validation

The [converted examples](../schemas/index.md#requirements-examples) preserve the
published draft's statements and logical intent while adopting this revision's
wire representation. They are teaching artifacts, not validated clinical policy.
The [Criteria schema](../schemas/criteria.schema.json) checks structure;
`python conformance/check.py` additionally checks references, cycles, operator
limits, and the supplied logic vectors. Source fidelity, equivalence, clinical
interpretation, and evidence adequacy require separately reported review.
