---
title: Implementer Guide
weight: 118
category: Reference
---

# Implementer Guide

This guide is informative. The Base, selected binding/Profile, and identified
normative shared rules govern conformance. Read the Base first; implement one
small exchange before adding policy interpretation or a referee.

## Terms that must stay separate

The normative definitions are in the Base [Terms](../base/index.md#terms). This
table contrasts terms that implementers often confuse.

| Term | Meaning |
| --- | --- |
| Participant / actor | Accountable party / person or service acting under its authority. |
| Message / item | Immutable addressed envelope / one of five identified functions. |
| Acceptance / answer | Durable recipient custody and responsibility / substantive SUPPLY responding to a REQUEST. |
| Partial / unavailable | Answer duty remains open / explicit final inability can discharge the duty, but not promised follow-up. |
| Finding / decision | Evidence-based assessment / externally authorized business outcome. |
| Priority / timing policy | Domain-defined urgency / agreed response, checkpoint and escalation obligations. |
| Checkpoint / deadline | A retained history or work boundary / an effective time obligation, derived or explicitly agreed. |
| Referee finding / power | Evidence-based protocol report / separately consented authority to act. |

## Minimum implementation sequence

1. Retain an authenticated conversation agreement: identities/namespaces, versions,
   subject, clocks, scope, limits, access, retention, declaration authority,
   reconciliation procedure, and escalation route. Put its `{id,version}` in each
   outgoing message's `agreement` field.
2. Validate JSON/schema, supported required meaning, file identity, and authorization
   without executing item effects. Resolve in-message references together.
3. Atomically retain acceptance, original message, included bytes, receipt, and a
   recoverable processing marker. Return the same receipt on an exact retry.
4. Process durable work idempotently. An answer is delivered to the requester in
   its conversation; partial leaves work open. Track outbound receipt confirmation.
5. Retain amendments/conflicts and reconsider dependent uses. Do not erase an
   external decision or reset a deadline merely because information changed.
6. Export an authorized fixed-checkpoint audit with original versions, pagination,
   attachment availability, and explicit gaps. Exported requests never execute.
7. Add PA preparation, actual business adapters, and scoped review as declared.
   Add referee observation or enforcement only after authority and failure handling.

## Delivery and work transitions

| Event | Delivery state | Answer/work state |
| --- | --- | --- |
| Preacceptance rejection | Rejected attempt; no item effects | No newly accepted supplier duty |
| Accepted REQUEST | Durable acceptance; sender waits for receipt | Open duty with timing derived from the agreed policy and any established deadline |
| Accepted receipt arrives | Sender has delivery confirmation | Request remains open |
| Partial SUPPLY arrives at requester | Its delivery is independently receipted | Referenced duty remains open |
| Complete/final unavailable SUPPLY | Answer delivery must be accounted for | Answer duty discharged; other commitments remain |
| Retry or crash/restart | Recover original decision | No duplicate effects or reset clocks |
| Another conversation changes | Its own state changes | No implicit change here |
| Corrected evidence arrives | Retain amendment and delivery evidence | Reconsider affected duties/outcomes explicitly |

## Run the supplied checks

```sh
python -m pip install -r conformance/requirements.txt
python -B conformance/check.py
python -B -m unittest discover -s conformance/tests -v
python -B conformance/acid/run.py --output /path/to/new-review-run
```

The acid runner creates a new directory, refuses overwrites, uses synthetic
records, and retains conversations and actual local transport/storage evidence.
It does not invoke a medical policy service or deploy sandbox agents. The report
identifies its implementation scope and checks that still require external review.
