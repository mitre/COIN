---
title: Specification Status and References
weight: 140
category: Reference
---

# Specification Status and References

`unified-draft-4` makes requirement labels explicit, clickable `#coin-...` and
`#coin-pa-...` citation anchors. The working text also contains the proposed
[Base editorial revision](../migration/index.md#base-editorial-revision). It follows `unified-draft-3` (domain-defined
priorities) and the critically reviewed `unified-draft-2`. It is not an approved standard, production certification, or
statement that a standards organization has reviewed COIN. The initial draft and
its validation record are preserved with their original fingerprint.

## Authority and interpretation

The Base governs common behavior; a Profile adds duties without weakening it;
the selected binding defines encoding/transport. Normative shared requirements
apply when their artifact/capability is used. Versioned normative prose, schemas,
and behavioral tables must agree. An unresolved contradiction is a specification
defect: do not claim conformance for the disputed behavior or silently invent a
priority rule that changes meaning. Report it and retain the selected revision.
Examples, diagrams, guides, reviews, and test outputs are informative.

Requirement IDs identify groups of related duties; they are not evidence that
every sentence is automatically checked. The registry records narrower exercised
checks and remaining gaps. Optional capabilities state prerequisites; required
unknown extensions are rejected. New protocol fields or required meanings need
an agreed revision/Profile rather than an unannounced vendor extension.

## Standards readiness

This is suitable for a working-group discussion and implementation experiments.
It is not yet ready for final standardization. Remaining release gates include:

- Independent implementations and interoperability results covering both directions,
  failures, clock semantics, audit reconciliation, and every claimed capability.
- External payer, provider, vendor, privacy/security, and clinical/operational review;
  this author's scripted roleplay is not stakeholder acceptance or independent consensus.
- A selected governance body, change/errata process, extension/identifier stewardship,
  licensing/IP review, and a versioned immutable publication policy.
- Deployment-ready authentication/authorization, privacy/retention decisions,
  operational threat assessment, and qualified validation of any clinical mapping.

Different standards organizations have different processes. As one comparison,
the [W3C Process](https://www.w3.org/policies/process/20250818/) addresses review,
implementation evidence, consensus, and progression; passing this package's tests
does not satisfy that process. No particular organization's acceptance is predicted.

Working schema/example URLs track this draft. Implementers pin a package
fingerprint and selected revision. Stable release publication must preserve the
exact schema identities/content, manifests, tests, notices, and archived revisions
before implementations depend on those URLs as immutable releases.

## Normative references

- [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) and
  [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html): uppercase requirement words.
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html): JSON encoding and data model.
- [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html): timestamps.
- [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html): canonical message identity.
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) and
  [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html): HTTP semantics/caching.
- [RFC 4648](https://www.rfc-editor.org/rfc/rfc4648.html): base64 file encoding.
- [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html): JSON Pointers.
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12): schema validation.

These references do not define COIN's clinical policies, organizational powers,
or specific legal obligations. Those remain explicitly selected outside the Base.
