---
title: Data Conventions
weight: 100
category: Implementation
---

# Data Conventions

These conventions apply to the HTTP/JSON binding. Other bindings may
encode the same logical meaning differently and must publish their mapping.

## Identity and versions

Participants, Profiles, and artifacts use stable URI identifiers. Message/item
identifiers identify their assigning participant and scope; references compare
exactly, including case. A message reference is `{message_id}`, an item reference
adds `item_id`, and an attachment reference adds `attachment_id`. An artifact
reference identifies `id` and `version`; `kind` and retrieval `location` may be
included. None grants access.

Conversation agreement, binding, Profile, Capability, and policy references use
the explicit revision fields listed in the
[HTTP/JSON binding](../http-binding/index.md#representation-and-validation).
A message's `context` is the URI of one exact context revision. A formal query's
`query_context` is a separate object describing its dataset and execution scope.

Versions are nonempty strings identifying fixed content. Exchange protocol,
binding, and Profile versions, artifact revisions, source policy versions,
terminology releases, and effective dates remain separate. The current
`exchange-protocol-version` is `{{% param "specVersion" %}}`. Messages, conversation agreements,
Profile metadata, and assurance agreements use `exchange-protocol-version` to
identify that revision. Discovery uses `exchange-protocol-versions` for the list
of supported revisions.
Changing a deployment address does not itself revise a Profile.

## JSON and time

Protocol objects use defined fields, exact types, no duplicate keys, and omitted
unused optionals. Null is not a protocol placeholder. Open domain `data` follows
its own declared representation; null there retains that representation's meaning.
Do not silently coerce strings to numbers or missing fields to false/zero.
RFC 3339 timestamps include a timezone. Both `Z` and `z` are accepted for UTC;
uppercase `Z` is the recommended serialization. Comparisons use instants, never
lexical strings or timestamp-only amendment order.

## Content and metadata

Content references in Activity Records are fragment-only JSON Pointers into an
immutable record revision or absolute fixed-content URIs. Operational references
and cross-participant message/item references remain distinct. JSON Pointer array
positions do not become stable IDs across changed records.

Media types identify decoded content. Binary inline content is explicitly base64;
digests identify decoded file bytes with a declared algorithm. Descriptive metadata
uses namespaced attributes/schema identifiers and types/units where needed.
Profile-specific terminology and data-model versions remain explicit. Unknown
optional metadata is preserved without invented interpretation. Unknown required
meaning is rejected before acceptance, or reported through recovery if discovered
after acceptance.

This binding has no ad hoc criticality flag in free-form metadata. Unknown
metadata remains optional unless a selected Profile/capability version explicitly
requires its meaning. A sender needing new mandatory interpretation negotiates
that requirement before use; it cannot create it through a surprising metadata key.

## References

- [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) and
  [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html) define uppercase requirement words.
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) defines JSON encoding and its data model.
- [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html) defines timestamps.
- [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html) defines JSON canonicalization used for message identity.
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) and
  [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html) define HTTP semantics and caching.
- [RFC 4648](https://www.rfc-editor.org/rfc/rfc4648.html) defines base64 encoding.
- [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html) defines JSON Pointers.
