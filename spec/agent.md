# OBS Agent Interoperability 0.9, public draft

**Status: draft, not approved, 30 November 2026.** Part of the Open Beauty Standard (OBS) 0.9. The schemas are
in `schema/` (OBS Schema); the reference implementation is `reference/obs_reference.py`; the tests are
`conformance/` (Level 4). Examples use invented providers.

MCP standardises how AI assistants talk to tools. OBS proposes a shared language for **what** those tools say
when they search for beauty services: an assistant could send one structured query to several providers and
compare their answers with the same meaning. OBS doesn't depend on MCP; the same contract works over an
ordinary HTTP API, in structured web data or in a batch export. Adoption is voluntary: no platform has adopted
it, and no AI platform requires it. An assistant platform might one day choose to ask beauty-service tools for
OBS conformance; that is an opportunity the standard is built for, not a prediction.

## 1. Search request

`search-request.schema.json`. Required: `obs_version` (`"0.9"`) and `service_code`.

```json
{"obs_version": "0.9", "service_code": "01.04.06", "include_descendants": false,
 "facets": {"extent": "partial", "length": "long"},
 "location": {"query": "New York, NY, US"},
 "price": {"max": 250, "currency": "USD", "basis": "fixed"}}
```

- `include_descendants`: also match concepts under the code, by the registry's relationships (never by
  prefix). Default false.
- `facets`: the values asked for. A facet not asked for is not a filter. A facet the concept doesn't have is
  ignored and returned in `unsupported_facets`.
- `location`: passed to the provider, which decides distance; OBS doesn't define geography.
- `price`: `max` in `currency` (ISO 4217; no conversion is implied), on `basis` (default `fixed`).
- `include_uncertain` (default true) and `page` (`size` up to 100, opaque `cursor`).

## 2. Matching

Each offering (an `offering.schema.json` object) is matched in this order; the first that applies decides.

| Result | When |
| --- | --- |
| not returned | not placed (unclassified, reserved domain, out of scope); another code (or not under it when descendants are asked); a facet that contradicts the request; with a price limit: a price over `max`, in another currency, or not one visit's (per unit, hourly, on request; a package unless the request asks for `line: package`) |
| `exact` | the code itself (or a provider extension under it); every asked facet stated and equal; a price on the asked basis within `max` |
| `descendant` | as exact, for a concept under the asked code |
| `uncertain` | nothing contradicts the request, but something it asks isn't known: a facet the line doesn't state, a price on another basis (a starting price when a set price was asked, or an unstated basis) at or under `max`, no price at all |

OBS is neutral about who and what is searched for: **a facet the request doesn't ask is not a filter.** A
search for haircuts returns men's, women's and kids' cuts alike; an agent that wants adults' cuts asks
`audience: any`, one that wants single visits asks `line: service`.

An unknown facet value is never a wildcard: "Signature Sun-Kissed Balayage, from $185" doesn't say partial or
long, so for a partial long-hair request under $250 it is uncertain, not exact. A full short-hair balayage at
$245 contradicts the request and isn't returned.

Results are ordered exact, descendant, uncertain; then by price. Each carries `match_status` and
`match_notes` (what was unknown or assumed). A response says `"availability": "not_included"`: an offering is
what a menu says, not an open appointment. Live availability, booking and payment are separate and out of
scope; a provider returns availability only from its own booking system.

## 3. Response

`search-response.schema.json`: `obs_version`, `registry_release`, `results`, `unsupported_facets`,
`next_cursor`, `availability`; or `error`.

```json
{"obs_version": "0.9", "registry_release": "0.9.0",
 "results": [{"provider_id": "juniper-row.example", "offering_id": "j1",
   "original_label": "Partial Balayage – Long Hair", "service_code": "01.04.06",
   "concept_uri": "https://openbeautystandard.org/concepts/01.04.06",
   "classification": {"status": "placed", "via": "line"},
   "facets": {"extent": "partial", "length": "long"},
   "price": {"amount": 220, "currency": "USD", "basis": "fixed"},
   "price_group": "01.04.06|extent:partial|length:long",
   "evidence": [{"source_type": "provider_menu", "scope": "business",
                 "source_url": "https://juniper-row.example/menu", "observed_at": "2026-11-30"}],
   "match_status": "exact", "match_notes": []}],
 "unsupported_facets": [], "next_cursor": null, "availability": "not_included"}
```

Providers keep their own ids (`provider_id`, `offering_id`); OBS assumes no shared entity ids. Evidence (source,
date, business or a named professional) lets a client merge and deduplicate across providers, and judge
freshness by `observed_at`.

## 4. Errors and versions

| `error.code` | When |
| --- | --- |
| `unsupported_version` | `obs_version` isn't one the server supports; `supported_versions` lists them |
| `unknown_code` | the code isn't in the server's registry release |
| `deprecated_code` | the code is retired; `replaced_by` lists its replacements |
| `invalid_facet` | a facet or value OBS doesn't define |
| `invalid_request`, `unsupported_currency`, `internal` | as named |

Capabilities (`capabilities.schema.json`) say which OBS Core release and official extensions (`obs_core`,
`extensions`), which OBS versions, registry release, levels, facets and
currencies a server supports, whether it searches descendants, whether it has live availability, and where
its self-test report is.

## 5. MCP binding (optional)

`schema/mcp-tools.json` defines two tools with self-contained JSON Schemas, for MCP revisions that support
`outputSchema` and `structuredContent` (2025-06-18 or later):

- `obs_search_services`: `inputSchema` is the search request, `outputSchema` the search response; the result
  goes in `structuredContent` (and, for older clients, as JSON text). Read-only.
- `obs_capabilities`: no input; returns the capabilities.

A server claiming the binding is tested with `conformance/run.py --mcp`. The binding adds nothing to the
semantics: the same request gives the same answer over HTTP.

REVELLE's own MCP server (`/mcp`, REVELLE's tools) doesn't offer these tools yet; it is planned as the first
implementation, once it passes the tests.
