# Domain-defined priorities and timing policies

Working revision: `unified-draft-3`, following `unified-draft-2`.

The Base specifies optional coded REQUEST `priority` with `system`, `version`,
and `code`. Domain specifications define all values, ordering, defaults, and
change authority. There is no Base enum or implicit default. Omission follows
only an explicitly agreed domain default or unprioritized-work policy.

REQUEST and STATUS may identify an already-agreed `timing_policy` by immutable
`id`/`version`; otherwise retained conversation/work configuration applies.
Active/waiting STATUS still requires an owner and next action, and waiting work
retains resumption/fallback obligations. Repeating `due_at` is optional when the
policy supplies timing. Optional explicit time constraints remain available;
requested times alone are not agreement. Established deadlines remain binding.

Priority changes, amendments, and retries do not silently restart or extend an
existing clock. Referees use the retained domain policy and evidence; missing
policy evidence makes a timing finding indeterminate. Unsupported required
priority meaning is rejected rather than silently downgraded.

The PA specialization leaves values to selected PA domain specifications or
implementation Profiles. It keeps clinical urgency, protocol processing priority,
and independently established business/clinical deadlines distinct.

New unit/vector probes cover arbitrary qualified codes, policy-derived deadlines,
omission with/without an explicit domain default, unknown code/version, STATUS and
AMEND without repeated due times, explicit deadline constraints, and clock
preservation. HTTP probes use only synthetic domain codes and verify actual
acceptance/rejection and persisted policy-derived timing. These synthetic values
and elapsed-second intervals are not COIN Base or PA priority standards.

The prior contract and validation record are preserved in
`baselines/unified-draft-2-contract.zip`. The current validation record is
`../validation/unified-draft-3.json`; retained runnable evidence is under
`acid-unified-draft-3/final/`. Source research and sandbox fixtures are unchanged.
