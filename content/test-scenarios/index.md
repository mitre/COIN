---
title: Test Scenarios and Vectors
weight: 100
category: Conformance
---

# Test Scenarios and Vectors

The [portable vectors](../conformance/vectors.json) connect named requirements
to explicit synthetic observations and expected checker findings. Run from this
repository with Python 3.11+ after installing `conformance/requirements.txt`:

```sh
python -B conformance/check.py
python -B -m unittest discover -s conformance/tests -v
```

The first command checks artifact schemas, examples, Criteria graphs, vector
expectations, documentation links, navigation, and inventory integrity. The second
tests the checker with additional independent counterexamples. Neither invokes
models, starts Docker, or rewrites historical experiment outputs.

## Executable provider–payer acid experiments

```sh
python -B conformance/acid/run.py --output /path/to/new-review-run
```

The output directory must be new and outside normative source (or under
`reviews/`). The runner retains readable conversations, original JSON messages,
actual HTTP attempts, an incremental transport journal, durable-store snapshots,
crash observations, query observations, referee actions/reports and their evidence,
and a result with explicit scope. A failed/interrupted run retains incomplete
evidence and is never counted as a pass.

The roles use separate subprocesses and SQLite stores, but share a reference
receiver implementation. This tests concrete transport/storage behavior and the
documented scripted cases; it is neither a multi-vendor interoperability study nor
a model experiment. Loopback HTTP/test controls are outside production security
requirements. No Docker services, real patient data, EHR/PAS filing, or clinical
coverage adjudication are involved. Referee proofs are installed through an
authenticated test control, not a production federation/key mechanism.

The review cases cover preparation and alternative evidence; incomplete retrieval;
source correction and issue disposition; attachment corruption; concurrent retries
and three actual crash boundaries; fixed-checkpoint audit and revoked/cross-cursor
access; authorized SQL versus denied writes/cross-member reads/failure; and a
consented referee rejecting bypass and false completion by either party.

## Core scenarios

Priority probes use explicitly synthetic domain vocabularies and elapsed-second
test policies; they define no Base or PA priority values. Tests cover qualified
codes, omission with/without a domain default, unsupported code/version, inherited
STATUS timing, established deadline constraints, and clock preservation across
priority changes/retries. Real calendars and change authority remain independently
verified deployment obligations.

- Mixed requests, answers, receipts, and pending work without role confusion.
- Rejection before item effects, exact duplicate delivery, and changed payload IDs.
- Explicit partial/unavailable answers versus progress-only completion claims.
- Sender-owned amendments, competing tips, and exact-reference recovery.
- Handoffs with actual accepted scope, including observer copies that create no duty.
- File integrity, content/metadata access, fixed audit checkpoints, and historical replay.
- Formal query/text consistency requiring review, unsupported meaning, and failure
  distinct from a successful empty result.

## Artifact scenarios

Criteria vectors cover reference resolution, cycles, count bounds, and unresolved
three-valued logic. Findings distinguish absent findings from unresolved findings
and preserve unknown applicability. Positive examples include structured evidence,
base64 file content, typed queries, Profile metadata, and a mixed exchange.
Schemas do not establish patient identity, diagnosis, semantic query equivalence,
or faithfulness of a converted policy. Those need separately reported evidence.

## PA integration scenarios

The sandbox integration plan starts with complete and missing-evidence bariatric
cases, then a staged C19 correction. Existing C19 fixtures are a static final
state; they SHALL NOT be counted as an observed mid-conversation correction.
Later cases cover independent gaps, identity mismatch, corrections after approval,
recorded denial/reconsideration, medication evidence, and qualified review.

Instrumented runs must distinguish source availability from actor permission,
emit actual reads/transactions/acceptance, and retain artifacts before sandbox
reset. Simulated PAS approval is an external synthetic result, not the scoring
oracle. No new clinical expectation is inferred merely from an old case ID.

## External trace inspection

```sh
python -B conformance/check.py --trace path/to/observed-trace.json
```

This checks supplied trace records under the published trace schema and bounded
rules. It does not certify the trace producer's honesty or physical durability.
A missing event is distinguished from a demonstrated failure where the rule's
trigger cannot be established. The [coverage registry](../conformance/requirements.json)
marks runtime probes and semantic checks that are not implemented here.
