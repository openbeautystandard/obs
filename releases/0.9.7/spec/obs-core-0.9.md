# Open Beauty Standard (OBS) Core 0.9, public draft for comment

**Status: 0.9, a public draft for comment (beta); not approved.** 30 November 2026. The path: 0.9
(this draft, for comment), 0.9.1 (external feedback taken in), 1.0 (stable vocabulary, codes, schemas and
tests; codes frozen), 1.1 (more coverage and platform mappings), 2.0 (major revisions from real use). Written from the vocabulary files (`vocabulary/*.yaml` in
[openbeautystandard/obs](https://github.com/openbeautystandard/obs), with the code registry `codes.yaml`) and
the reference reader (`reader/vocabulary.py`), ontology version `d5836a549d02`. Companion parts: [agent.md](agent.md) (search
and the MCP binding), [conformance.md](conformance.md) (levels and tests), `schema/` (OBS Schema). Where this draft and the code disagree, the code is what runs today and
the disagreement is an issue in [ISSUES.md](ISSUES.md). Nothing here is final until the issues marked
"before 1.0" are decided and the release is approved.

OBS is an open industry initiative founded and maintained by Revelle LLC. The explanatory paper is *The
Language of Beauty* (REVELLE Research, Whitepaper 001); this document is the specification it describes.

The key words MUST, MUST NOT, SHOULD, SHOULD NOT and MAY are used as in RFC 2119 and RFC 8174, and only
where they appear in capitals. Examples are informative. All menu examples are invented.

## 1. Scope

OBS describes beauty services as they appear on menus and booking pages: what a line is, what else it
says, and what its price can be compared with. It also describes what a professional is experienced with
(expertise), who or what a service is for (occasions) and how a salon works (salon facts).

OBS defines meaning; it doesn't decide anyone's market. It is modular: a stable **Core**, and **official
extensions** for domains with their own vocabulary, regulation and pricing, each specified, versioned and
tested separately. Every extension inherits all of Core (identifiers, facets, schemas, evidence, price
comparison, the search contract) and adds its own concepts, facets and tests.

| Top-level codes | Module | Status in this draft |
| --- | --- | --- |
| `01`-`07` | **OBS Core**: hair, nails, lashes, brows, hair removal, skin & body, makeup | defined |
| `08`-`19` | **OBS Aesthetics** (official extension): medical aesthetics and med spas. `08` Injectables is defined; `09`-`19` are held for it (advanced aesthetic treatments) | `08` defined; extension outlined ([extensions/aesthetics.md](extensions/aesthetics.md)) |
| `20`-`29` | **OBS Wellness** (draft extension): `20` Massage & bodywork, `21` Spa & thermal | defined, draft |
| `30`-`34` | **OBS Permanent Makeup & Piercing** (draft extension): `30` Permanent makeup (and tattoo removal), `31` Piercing & jewelry | defined, draft |
| `35`-`39` | **OBS Beauty-Adjacent** (draft extension): `35` Smile (teeth whitening, tooth gems), `36` Image & color consulting | defined, draft |
| `40`-`89` | future industry categories | reserved |
| `90`-`99` | special-purpose use | reserved |
| | surgery, medicine, dentistry, mental health, fitness and other services that aren't beauty | outside OBS |

These allocations are proposed, not final (issue OBS-30). A service both a salon and a med spa offer keeps
its Core code whoever provides it: a facial is `06.01` and laser hair removal is under `05` in either
place. Men's, women's, kids' and seniors' services within a defined category are fully in scope (a men's cut
is a haircut for men). **Barbering is hair**: fades and tapers, clipper cuts, line-ups and designs are
haircut techniques (`01.01.07`-`01.01.10`), and beards (`01.11`) and shaves (`01.12`) are Hair services.
OBS covers all of beauty; which parts of it a business, a platform or a directory shows is its own decision,
never the standard's (principle 12). Only what isn't beauty is outside OBS: a line that is says so with
`out_of_scope`, unless the word is part of a service's own name ("Tattoo Removal", "Teeth Whitening"). A
line in a domain a future module will define SHOULD be recorded as `reserved_domain`, not as unclassified,
so it can be read again when the domain is defined. The reference reader can't yet tell those apart (OBS-25).

A hair salon's platform never needs to implement Aesthetics; a med spa's can implement Core and Aesthetics.

Injectables (OBS Aesthetics) are classified as menu services. Classifying a line as an injectable says nothing about the
provider's licensure, the treatment's safety or anyone's clinical suitability, and an implementation MUST NOT
present it as if it did.

**Non-goals.** OBS is not a booking or transport protocol (MCP and others can carry OBS concepts), not a form
businesses fill in, not a quality or skill rating, and not a database of businesses. It doesn't require any
REVELLE software or service.

## 2. Principles

OBS's governing rule: **maximum interoperability, minimum prescription.** It is opinionated about meaning,
strict about identifiers, precise about data exchange, flexible about implementation and neutral about
business models. OBS defines what a service is and which prices are like for like; how a business reads its
menu, and which comparisons it chooses to show, are its own decisions.

1. Describe, don't prescribe: menus stay as written; OBS is a way of reading them.
2. One concept, one identity: a key is permanent and never reused.
3. "A kind of" is not "the same as": there is no "similar to" relation.
4. A line is more than its service: facets are first-class.
5. Compare like with like (section 7).
6. Context is part of the text: the heading and the business are read with the line.
7. Every claim has evidence (section 8).
8. Abstain rather than guess.
9. Words change fast, concepts slowly: words are added in minor releases; concepts are reviewed.
10. Scope is explicit (section 1).
11. Standardise the result, not the method: any way of reading menus conforms if its output does (section 8).
12. Neutral about business models: OBS never decides which markets, prices or professionals deserve comparison.
13. Tolerant by design: OBS only adds; anything a receiver doesn't know is ignored, never refused; a code never
    changes meaning (section 11).

## 3. Identifiers: keys and OBS Codes

Every service concept has two permanent identifiers, generated from one registry: a **key** (`hair.color.balayage`)
and an **OBS Code** (`01.04.06`). Expertise terms, occasions and salon facts have keys only (`exp.hair.curly`,
`for.bridal`, `fact.walk_ins`); facet values are written `facet:value` (`visit:fill`).

**Why codes.** Names are not exchange identifiers: "Balayage", "balayage" and "Lived-In Balayage" are three
strings for one concept, and the same word means different things in different trades ("Fill"). A code is
short, language-neutral and the same in every system, while each business keeps its own words on its menu.

### 3.1 OBS Codes

- A code is two ASCII decimal digits per level, dot-separated: `01` (Hair), `01.04` (Hair color), `01.04.06`
  (Balayage). It MUST be handled as a string, never a number (`01` is not `1`).
- `00` is reserved at every level; segments are `01`-`99`. A parent is its own shorter code, never padded.
  A service with no techniques has a two-level code; no level is invented to fill a slot.
- 1.0 has at most three levels. The largest branch today has 14 children of 99.
- The registry (`codes.yaml`) is append-only, and **frozen release by release since 0.9.1**: every release's
  registry is kept in `codes/released/`, and the checks fail if a later registry changes or drops any code in
  it. A released code MUST NOT be reassigned, reused or removed, and MUST NOT change meaning. A retired concept keeps its row, `status: deprecated`, and its `replaced_by` codes
  (several for a split; a split never silently points at one narrower concept).
- A new concept gets the next number under its parent that has never been used, never one derived from
  alphabetical order or a list position.
- A code is a **permanent identifier derived from its original classification**, not a guaranteed current
  path. A code records where a concept was first placed. If a concept is later moved, it keeps its code and the
  registry records its current parent. Clients MUST use the registry's relationships, not code prefixes, to
  decide what is under what.
- Every concept's registry entry gives: code, key, label, level, parent, status, release, definition (to be
  written, issue OBS-19), words, applicable facets and address.

### 3.2 Provider extensions

A provider names its offerings with its **own ids**: `provider_id` and `offering_id` (its SKU or service id,
however many it has). That, with the OBS code, is all basic conformance needs. Optionally, a provider MAY
also give a named offering a **provider extension**: a namespace it controls, the canonical code, and a
two-digit local code (`01`-`99`), useful to publish a signature service others can refer to. Extensions are
never required at any conformance level.

```json
{"service_code": "01.04.06",
 "provider_extension": {"namespace": "https://halden-hair.example/obs", "code": "01",
                        "label": "Signature Sun-Kissed Balayage"}}
```

- The namespace MUST be an `https` address on a domain the provider controls. An extension's identity is the
  triple (namespace, service_code, code); `01.04.06.01` on its own means nothing and MUST NOT be exchanged as a
  bare string.
- Within one namespace, a triple MUST name one offering. Two providers MAY use the same local code for
  different offerings; they are unrelated.
- An extension MUST sit under an active canonical code, never a deprecated one, and never redefines it. A
  client that doesn't know an extension MUST treat the offering as its canonical code.
- A provider keeps its own SKUs and booking ids separately; the 99 local codes per canonical code are for
  named offerings, not a limit on a menu.
- An extension never becomes a canonical code without the registry's review (section 12).
- An extension only names an offering: its facets and price belong to the offering, never to the extension (OBS-23).

### 3.3 Addresses

Every address is a page on openbeautystandard.org, with the term's machine-readable form beside it (OBS-8).

| What | Pattern |
| --- | --- |
| A service concept | `https://openbeautystandard.org/concepts/{code}` (`.../concepts/01.04.06`) |
| A facet / a facet value | `https://openbeautystandard.org/facets/{facet}` / `.../facets/{facet}/{value}` |
| Expertise, occasion, salon fact | `https://openbeautystandard.org/expertise/{key}`, `/occasions/{key}`, `/salon-facts/{key}` |
| OBS's own properties | `https://openbeautystandard.org/ns#` |
| Schemas | `https://openbeautystandard.org/schema/0.9/{name}.schema.json` |

`https://openbeautystandard.org/concept/{key}` redirects to the concept's code address.

## 4. The services tree

Three levels, never more: **category** (8), **service** (43), **technique** (89). A technique is a kind of
its service, a service of its category (`skos:broader`). Each concept has a key, an English label, and the
words menus use for it (`skos:altLabel`). 1.0 has English labels only; no other language is supported yet.

| Category | Key | Code |
| --- | --- | --- |
| Hair | `hair` | `01` |
| Nails | `nails` | `02` |
| Lashes | `lashes` | `03` |
| Brows | `brows` | `04` |
| Hair removal | `hair_removal` | `05` |
| Skin & body | `skin` | `06` |
| Makeup | `makeup` | `07` |
| Injectables | `injectables` | `08` |

The full tree is in `services.yaml` and in every export. Concepts marked `read: false` (25 makeup terms) are
for a professional to pick; a reader MUST NOT assign them from menu text.

Relations between concepts:

| Relation | Meaning |
| --- | --- |
| `broader` / `narrower` | is a kind of. A search for a concept SHOULD include everything narrower. |
| `mayInclude` | a line naming both is one line of the first: "Cut & Blowdry" is a haircut. It does **not** mean every haircut includes a blowout (OBS-4). What a particular offering includes or charges separately is the provider's to say (`includes`, `charged_separately`), and that wins (OBS-29). |
| `notWith` | a phrase that, when present, means the concept is not what the line says ("Brazilian blowout" is not a blowout). |
| `hasFacet` | which facets matter for this concept's price comparison (section 6). |
| `usualValue` | the value of a facet a concept has unless the line says another: a facial is on the face, so "Face Firming Facial" is area unstated and compared with facials, while "Belly Facial" (area chest) is its own price group (OBS-36). |
| `doneBy` | the professions that do a category's services (informative). |

A code identifies **what service**; facets say **which variant**. Variants are never encoded as codes:
partial long-hair balayage and full short-hair balayage share `01.04.06` and are different price groups.

Siblings are never merged: Balayage and Highlights are both kinds of Hair color, and neither is the other.

Some concepts are booked by name although another dimension also describes them: Men's cut and Kids' cut
(also an audience), Bridal hair and Bridal makeup (also the bridal occasion), Lived-in and Dimensional color
(also a look). They stay concepts, because menus and people use them as services, and a reading SHOULD record the
audience or occasion as well (OBS-31, OBS-32, OBS-33).

## 5. Expertise, occasions and salon facts

- **Expertise** (31, `exp.*`): what someone is good with that isn't a menu line (curly hair, sensitive skin,
  darker skin tones).
- **Occasions** (16, `for.*`): who or what a service is for (brides, prom, first visit, kids).
- **Salon facts** (15, `fact.*`): how a place works (walk-ins, parking, Spanish spoken). They describe a
  salon, never a person.

What someone **offers** (a concept on their menu), what they **have experience with** (expertise, with
evidence) and what their **work demonstrates** (quality, a look) are different claims. OBS represents the
first two. It doesn't represent the third, and an implementation MUST NOT present an OBS concept or
expertise term as a judgement of quality.

## 6. Facets

Nine facets, each with values and a default (`facets.yaml`):

| Facet | Values | Default |
| --- | --- | --- |
| `line` (kind of line) | service, add_on, combo, package, membership, consultation, product, gift_card, fee, class | service |
| `visit` | full, fill, removal, repair, trial, follow_up | full (issue OBS-7) |
| `audience` (for) | any, women, men, kids, teens, seniors | any |
| `client` | any, new, returning | any |
| `extent` (how much) | unstated, full, partial, single | unstated |
| `length` | unstated, short, medium, long, extra_long | unstated |
| `area` | unstated, brows, lip, chin, face, neck, underarms, arms, legs, bikini, brazilian, back, chest, body, multiple (two areas or more: never compared with one area; "Lip or Chin" is one) | unstated |
| `level` | unstated, junior, stylist, senior, master | unstated |
| `basis` (how it's priced) | fixed, from, range, per_unit, hourly, free, on_request | fixed |

In 0.9 there is no interval facet: "Volume 2 Week Fill" keeps "2 week" in its words (OBS-5); "mini" reads as
`extent: partial` (OBS-21); labels are English, and translations can be added later as further labels (OBS-12).
Each can be added without breaking anything (section 11).

**Stated versus unknown.** In exchange, a facet a line doesn't state is left out, and left out means
unknown: it MUST NOT be read as the default. An offering states `visit: full` when the line says "Full Set";
an offering with no visit is unknown, not a full set. A price whose basis isn't known is `"basis":
"unstated"`, never assumed fixed. (The defaults above are the reference reader's internal ones; it can't yet
tell a stated "full" or "fixed" from an unknown one, issue OBS-7.) A facet value MUST NOT be inferred from
other lines. A facet value SHOULD be recorded only for a facet the concept has (issue OBS-2:
the reference reader doesn't yet enforce this).

## 7. Comparing prices

OBS defines **how** prices are compared, not **which** are worth comparing. Two prices are like for like
only when they share a **price group**:

- the same concept: exactly one service or technique (a category alone, such as "Chin" with no heading,
  has no group; a combination of two services has none);
- the same value of each of `visit`, `extent`, `length` and `area` that the concept has, unknown included:
  a line that doesn't say its length is grouped only with lines that don't either;
- the same `audience`, `client` and `level`: men's cuts with men's cuts, kids' with kids', a master
  stylist's price with masters', a new-client offer with new-client offers;
- the same `line`: services with services, add-ons with add-ons, packages with packages of the same
  `quantity` (a package with an unknown quantity has no group); memberships, consultations, products, gift
  cards, fees and classes have no group in 1.0;
- the same `basis`: set prices with set prices, starting prices with starting prices, ranges with ranges,
  per-unit and hourly prices with the same unit. Free and on-request prices have no group;
- the same currency. Prices in different currencies MUST NOT be compared without a stated conversion.

Written `code|facet:value|...` in a fixed order: the code; `visit`, `extent`, `length`, `area` where the
concept has them; then `audience`, `client`, `level`, `line`, `basis`; then `quantity` or `unit` where they
apply. For example `01.04.04|extent:partial|length:long|audience:any|client:any|level:unstated|line:service|basis:fixed`.
An implementation MAY use keys in its own storage.

An implementation that conforms MUST compare a price only within its group and MUST NOT average across
groups. Which groups it shows is its own decision (informative: REVELLE's own price summaries show adult,
single-visit, set and starting prices; that is REVELLE's methodology, not OBS).

## 8. Reading a line, and evidence

Input: the line's text as written, the heading it sits under (if any), the business's kind or the
professional's profession (if known), and its price type and unit (if known).

Output (a **reading**): the concept or concepts, the facet values stated, where the concept came from
(`name`, `section` or `business`), whether the line is out of scope, the price group (or none), and the
ontology version used.

OBS standardises the **result**, not the method. A reader may use rules, a model, a person or a mapping
table; it conforms when its readings agree with the published classification fixtures (`conformance/`).
The fixtures pin cases like these:

| Line (under its heading) | Expected reading |
| --- | --- |
| Brazilian Blowout (Smoothing) | Keratin & smoothing `01.05.01`, never waxing |
| Chin (Waxing) | Waxing `05.01`, area: chin |
| Chin (no heading) | category Hair removal only: no service, no price group |
| Volume Lash Fill (Lashes) | Volume lash extensions `03.01.03`, visit: fill |
| Balayage & Haircut (Color) | two concepts, a combination: `01.04.06` and `01.01` |
| Shampoo, Cut & Blowdry (Hair) | one haircut `01.01` (a cut may include its styling) |
| Signature Haircut Trio (Packages) | Haircut `01.01`, line: package |
| Oxygen Glow Ritual (Studio Rituals) | unknown: no concept |

An unrecognised or ambiguous line MUST be returned as unknown, never as the nearest concept. (The reference
reader gets there by context, longest-phrase matching and an abstain rule; those are its method, not OBS.)

**Evidence.** A claim that a professional or a salon offers a concept MUST carry where it came from (the
menu line, the page, the words). A salon's own menu is evidence about the salon; it MUST NOT by itself be
presented as a named professional's claim. When a professional sets or removes a term on their own page,
that choice MUST win over what was read, including after a re-read. The evidence record (OBS-10) is the
`evidence` object of OBS Schema: where it came from (`source_type`, `source_url`), when (`observed_at`), whose claim
it is (`scope`: the business, or a named `professional_id`), the words as written (`text`), and `claim`: `explicit`
(the source says it) or `inferred` (read from context, such as a heading). A provider's own data wins over
anything read elsewhere; freshness is judged by `observed_at`, by the client.

## 9. Formats

Each release is published from the YAML source as SKOS in Turtle and JSON-LD, and as YAML and JSON, with
SHA-256 checksums and a manifest naming the release, the ontology version and the source commit
(`scripts/build_exports.py`). Exports MUST NOT be edited by hand. The RDF exports are also an OWL ontology
(`https://openbeautystandard.org/ns`): OBS's own terms are declared there with a label, a meaning, a domain and
a range: `obs:mayInclude` (what a service may include), `obs:hasFacet` (the facets that mean something for a
service and its narrower concepts), `obs:usualValue` (the value a concept has unless a line says another),
`obs:default` (a facet's default value), `obs:notWith`, `obs:doneBy`,
`obs:readFromMenus`, `obs:key`, `obs:level` and the `obs:Code` datatype.

**schema.org** (informative, OBS-9). A menu line MAY be published as an `Offer` whose `itemOffered` is a `Service` with
`serviceType` = the concept's label, `additionalType` = the concept's address, and `category` = the facet
values' addresses (proposed, issue OBS-9). A `from` price is a `minPrice`; a per-unit price a
`UnitPriceSpecification`. A professional's `knowsAbout` MAY list the addresses of what they offer.

**Exchange.** Offerings, search requests and responses, and capabilities have JSON Schemas (`schema/`, OBS
Schema). Besides the code, facets, price and evidence, an offering MAY state: its duration and processing
time; what it requires first (a consultation, a patch test, a prior visit); where it is done (in the salon,
mobile, at the client's home, online); what it explicitly includes (other concepts, such as a toner with
highlights) and what is charged separately; a price's unit and quantity and any mandatory extra charges; and
whether a price is promotional. These are exchange fields; the reference reader doesn't extract them from
menu text yet. The search contract and its optional MCP binding are in the [agent specification](agent.md).

## 10. Conformance

Conformance is a **self-check, not a gate**. The runner ([conformance.md](conformance.md)) reports what an
implementation supports, from using codes (identification), through facets and extensions, evidence and
pricing, to answering searches, and an implementation may support as much or as little as is useful to it.
An implementation declares the Core release and extensions it implements, each with its release:

```json
{"obs_core": "0.9.1", "extensions": {"aesthetics": "0.1.0"}}
```

Conformance doesn't require REVELLE's reader or any REVELLE service; a reader built with rules or with a
model is checked on its results. There is no certification.

## 11. Versions: OBS only adds

Versions are kept relaxed so that software built against one release keeps working with the next, and the
other way round.

- **Nothing is renamed or removed.** New releases add codes, words, facet values, fields and relations. A
  concept that has to go is retired, keeps its code, and points to what replaced it; a request using it is
  answered as the replacement.
- **Ignore what you don't know.** A receiver skips any field, value or code it doesn't recognise and carries
  on; an unknown code is read as its nearest known parent.
- **A code never changes meaning.** The one firm rule, and what makes the rest safe. Released registries are
  kept in `codes/released/` (since 0.9.1), and the checks fail if a later registry changes or drops a code.
- **The number tells you what's new, not what breaks.** 0.9.x are the public drafts for comment; 1.0 is the
  first approved release; after it, 1.x releases keep adding the same way. A break would need a 2.0 served
  beside 1.x, and OBS is designed never to need one.

| Number | Example | What it is |
| --- | --- | --- |
| Release | `0.9.1` | a published set of changes: archived at `/specification/<version>/` and `/downloads/<version>/`, tagged `v<version>`, never rewritten |
| `obs_version` | `"0.9"` | informational, in requests and responses; any value is accepted |
| Ontology | `d5836a549d02` | a hash of the vocabulary files and the reader, recorded with each reading, so a reading can be repeated |

## 12. Governance and licences

Revelle LLC maintains the first releases and appoints the first maintainers, who disclose their affiliation.
Core is kept deliberately stable. Each official extension has its own maintainers and may invite domain
bodies and practitioners to shape it; their remit is that extension, not Core.
Before 1.0, an external review group (working professionals across disciplines, salon owners, booking-software
engineers, standards and AI-integration specialists) reviews the draft; its feedback, the decisions and what
stays open are published in the repository. Every concept gets a normative definition before 1.0.
Proposals are public; changes in meaning are reviewed by beauty professionals as well as engineers and
decided with a public reason. Licences ([../LICENSING.md](../LICENSING.md)): Apache 2.0 for this
specification and the code, CC BY 4.0 for the vocabulary and documentation.
