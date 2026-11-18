---
title: Data Conventions
weight: 120
category: Reference
---

# Data Conventions

These conventions apply to the unified HTTP/JSON binding. Other bindings may
encode the same logical meaning differently and must publish their mapping.

## Identity and versions

Participants, Profiles, and artifacts use stable URI identifiers. Message/item
identifiers identify their assigning participant and scope; references compare
exactly, including case. A message reference is `{message_id}`, an item reference
adds `item_id`, and an attachment reference adds `attachment_id`. An artifact
reference identifies `id` and `version`; `kind` and retrieval `location` may be
included. None grants access.

Versions are nonempty strings identifying fixed content. Base/binding/Profile
versions, artifact revisions, source policy versions, terminology releases, and
effective dates remain separate. The current version is `unified-draft-4`.
Changing a deployment address does not itself revise a Profile.

## JSON and time

Protocol objects use defined fields, exact types, no duplicate keys, and omitted
unused optionals. Null is not a protocol placeholder. Open domain `data` follows
its own declared representation; null there retains that representation's meaning.
Do not silently coerce strings to numbers or missing fields to false/zero.
RFC 3339 timestamps include a timezone. UTC `Z` is the recommended serialization;
comparisons use instants, never lexical strings or timestamp-only amendment order.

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
