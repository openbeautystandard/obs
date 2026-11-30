# Changelog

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
