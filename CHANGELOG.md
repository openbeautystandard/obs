# Changelog

## 0.9.2 (2026-11-30)

Open issues decided in public: 25 of the 35 are closed on GitHub, each with its decision and reasoning; the rest say what's next.

- **Addresses** (#8): every term's address is its page: `/facets/{facet}/{value}`, `/occasions/{key}`, `/salon-facts/{key}` (were `/facet/...`, `/occasion/...`, `/salon-fact/...`, which had no page); every facet and value has one now.
- **Evidence** (#10): the evidence record is specified; new optional field `claim`: explicit or inferred.
- **Spec decisions written in**: inclusions (#4, #29), keys (#6), extensions only name offerings (#23), concepts booked by name (#31-33), intervals, "mini" and languages deferred without breaking anything (#5, #21, #12), packages and combinations (#16), schema.org informative (#9).
- **Tests**: a retired code answers as its replacement (#20); picked-only makeup terms are never read (#14).
- **Still open**: reader fixes in progress (#1, #2, #25, #34); needs people (#15, #17, #19, #28); later (#26); proposal for comment (#30: where barbering and permanent makeup go).
- The spec's issue list is now a snapshot of GitHub Issues at each release.
- No change to the vocabulary, the reader or the codes.

Codes: frozen, compared with 0.9.1.
Ontology `d5836a549d02`. Specification: [/specification/0.9.2/](/specification/0.9.2/); downloads: [/downloads/0.9.2/](/downloads/0.9.2/).

## 0.9.1 (2026-11-30)

Relaxed by design, and the codes are frozen.

- **Related results.** A search returns the asked service and the services around it, each labelled with its `relation` (exact, narrower, broader, sibling, same_category) and its `fit` (full or partial); `expand` sets how far to look (default `nearby`). The client decides what to show: a salon that lists color correction but not vivid color comes back as a sibling, never as vivid color.
- **Tolerant.** OBS only adds. Unknown fields, facets and values are ignored; `obs_version` is informational; an unknown code answers as its nearest known parent and a retired one as its replacement, with `notes`. The only error is a request with no usable code. Schemas no longer refuse fields they don't know. 0.9.0's `include_descendants` and `match_status` still work.
- **Codes frozen.** The current order is kept (OBS-18): a released code never changes meaning, is never reused and never disappears; the checks fail if one does.
- Conformance is a self-check, not a gate; readers are checked on their results (classification fixtures).
- Versions (Core 11) rewritten: OBS only adds. Every release is archived and tagged; 0.9.0 is archived as first published.
- Revelle LLC named as founder, maintainer and rights holder; contact support@hellorevelle.com.
- New open issues: OBS-31 to OBS-34 (from external review), OBS-35 (relaxed compatibility, decided).
- No change to the vocabulary or the reader since 0.9.0.

Codes: frozen.
Ontology `d5836a549d02`. Specification: [/specification/0.9.1/](/specification/0.9.1/); downloads: [/downloads/0.9.1/](/downloads/0.9.1/).

## 0.9.0 (30 November 2026)

The first public draft, for comment. Not approved.

- 8 categories, 43 services, 89 techniques; 9 facets; 31 expertise terms, 16 occasions, 15 salon facts.
- Hair removal is its own category (Waxing, Sugaring, Threading, Laser hair removal, Electrolysis); brow
  waxing and threading stay under Brows.
- "Senior" alone is an audience (seniors); a stylist's level needs "senior stylist" or similar.
- `includes` is published as `mayInclude`: a line naming both is one line of the first.
- Open decisions before 1.0: the [issue list](/specification/issues/).
