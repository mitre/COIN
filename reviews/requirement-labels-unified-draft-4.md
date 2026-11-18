# Requirement labels and amendment wording

This editorial revision makes 55 requirement identifiers explicit, readable,
and directly linkable. Published labels display `Requirement #coin-...`;
PA-specific labels use `Requirement #coin-pa-...`. Machine-readable findings
use the same identifiers without the URL fragment delimiter `#`.

The requirement registry records each prior identifier in `legacy_ids`.
Archived revisions and test runs retain their original identifiers and grades.
The prior canonical contract is preserved in
`baselines/unified-draft-3-contract.zip`.

The Base explains how to read labels. The AMEND section is now titled
"AMEND messages and associated obligations". Broader correction and
notification obligations have their own section because they can require
recipient notification and review of earlier reliance beyond issuing an AMEND.
No normative behavior is intentionally changed.

Current schemas, examples, vectors, checker findings, referee selections, and
the sandbox contract selection identify revision `unified-draft-4`. The inline
requirement renderer is included in the canonical package fingerprint. The
checker verifies the registry's identifiers and fragment URLs against the
rendered requirement declarations.

Validation evidence is recorded in `validation/unified-draft-4.json` and
`reviews/acid-unified-draft-4/final/`. The runtime harness remains a bounded,
same-author reference experiment, not independent implementation or production
conformance evidence.
