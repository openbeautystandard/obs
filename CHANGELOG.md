# Changelog

## 0.9.10 (2027-01-01)

Wigs and textured hair (OBS-48). Wigs is its own service (01.13), with Wig install, Custom wigs, Lace front wigs and Wig styling & maintenance: installing, making and styling a wig are different jobs, and all read as one technique of hair extensions before. 01.07.06 is retired (`deprecated`, `replaced_by` 01.13), and a request for it is answered as 01.13. 01.07 is now labelled Extensions; its code and meaning are unchanged. New techniques: eleven extension methods, from genius weft to halo; Hair tinsel, which is no longer priced with full installs; two-strand and flat twists; five for locs; six for natural hair; Money piece and Custom color. Custom color is never read from a menu line: "Custom Color" lines stay All-over color. Reader fixes: "halo" is a hair extension only where the line or its heading is about hair, else the laser; I-Tip and K-Tip lines are read as their methods without a heading. Sixteen conformance test cases added. Thirty-two codes added; one retired, none removed or reassigned.

Codes: frozen, compared with 0.9.9.
Added: `01.07.08 hair.extensions.tinsel`; `01.04.15 hair.color.money_piece`; `01.04.16 hair.color.custom`; `01.07.09 hair.extensions.genius_weft`; `01.07.10 hair.extensions.machine_weft`; `01.07.11 hair.extensions.microlink`; `01.07.12 hair.extensions.nano_ring`; `01.07.13 hair.extensions.flat_tip`; `01.07.14 hair.extensions.v_tip`; `01.07.15 hair.extensions.ponytail`; `01.07.16 hair.extensions.braidless_sew_in`; `01.07.17 hair.extensions.quick_weave`; `01.07.18 hair.extensions.closure_frontal`; `01.07.19 hair.extensions.halo`; `01.13 hair.wigs`; `01.13.01 hair.wigs.install`; `01.13.02 hair.wigs.custom`; `01.13.03 hair.wigs.lace_front`; `01.13.04 hair.wigs.styling`; `01.08.06 hair.braids.two_strand`; `01.08.07 hair.braids.flat_twists`; `01.09.01 hair.locs.starter`; `01.09.02 hair.locs.retwist`; `01.09.03 hair.locs.interlocking`; `01.09.04 hair.locs.sisterlocks`; `01.09.05 hair.locs.styling`; `01.10.02 hair.natural.wash_and_go`; `01.10.03 hair.natural.twist_out`; `01.10.04 hair.natural.finger_coils`; `01.10.05 hair.natural.bantu_knots`; `01.10.06 hair.natural.detangling`; `01.10.07 hair.natural.big_chop`.
Retired: `01.07.06 hair.extensions.wigs -> 01.13`.
Ontology `3565d4c43c97`. Specification: [/specification/0.9.10/](/specification/0.9.10/); downloads: [/downloads/0.9.10/](/downloads/0.9.10/).

## 0.9.9 (2026-12-15)

A split (OBS-45): "Brow tint & henna" (04.02) was one concept for two services, a dye tint and a henna tint, which are different products priced differently. It is now Brow tint (04.04) and Brow henna (04.05). 04.02 means both, so it can't be narrowed to either: it is retired (`deprecated`, `replaced_by` both new codes), its key not reused, and a request for 04.02 is answered as 04.04 with a note naming 04.05 too. A line naming both ("Brow Tint & Henna") reads as both; Brow lamination includes Brow tint. Six conformance test cases added, including the first search case on a real retired code. Two codes added; one retired, none removed or reassigned.

Codes: frozen, compared with 0.9.8.
Added: `04.04 brows.tinting`; `04.05 brows.henna`.
Retired: `04.02 brows.tint -> 04.04, 04.05`.
Ontology `d868a28d5919`. Specification: [/specification/0.9.9/](/specification/0.9.9/); downloads: [/downloads/0.9.9/](/downloads/0.9.9/).

## 0.9.8 (2026-12-08)

New techniques (OBS-41): "LED, microcurrent & high frequency" (06.04) has three techniques with their own codes, LED light therapy (06.04.01), Microcurrent (06.04.02) and High frequency (06.04.03), so a business can say which devices it has. Nothing renamed or retired: 06.04 stays the reading for device lines that name none of the three ("Galvanic Treatment"), and a search for 06.04 still finds them all. Reader fix (OBS-40): "root", "roots", "ombre" and "platinum" count as hair colour only when the heading, the business or other words in the line are about hair (a dentist's "Root Planing" is no longer root colour); a hair-only reading at a business that does no hair is read in its own categories or left unknown; a body area alone at a nail salon ("Toe Cut") is no longer read as waxing. Ten conformance test cases added. Three codes added; none changed.

Codes: frozen, compared with 0.9.7.
Added: `06.04.01 skin.devices.led`; `06.04.02 skin.devices.microcurrent`; `06.04.03 skin.devices.high_frequency`.
Ontology `75ccc4afccc1`. Specification: [/specification/0.9.8/](/specification/0.9.8/); downloads: [/downloads/0.9.8/](/downloads/0.9.8/).

## 0.9.7 (2026-12-04)

Reader fix (OBS-37): the word "enhancement" is read as nail extensions only when the heading, the business or other words in the line are about nails; elsewhere the line is read from its other words or left unknown, as section 8 requires (a med spa's "Cheekbones Enhancement" is cheek filler, a spa's "Aromatherapy Enhancement" is massage). "Cheek, chin and jawline enhancement" are read as the matching fillers. Conformance test cases can give the business's kind (`kind`), passed to a reader only when a case has one. Checked against 168,908 real menu lines: none at a nail business changed. No codes changed.

Codes: frozen, compared with 0.9.6.
Ontology `22b02732ccdd`. Specification: [/specification/0.9.7/](/specification/0.9.7/); downloads: [/downloads/0.9.7/](/downloads/0.9.7/).

## 0.9.6 (2026-11-30)

Licences adopted (OBS-17): Apache 2.0 for the specification and code (LICENSE), CC BY 4.0 for the vocabulary, exports and documentation (LICENSE-CC-BY-4.0), granted by Revelle LLC; contributions take a DCO sign-off. No separate evaluation gate before 1.0 (OBS-15): the conformance suite, the playground and public issues are the review. Facials have the area facet (OBS-36): underarm, butt, belly and neck facials are their own price groups; a concept can name the value it usually has (`usual`, `obs:usualValue`: a facial's area is the face, a back facial's the back), which reads the same as saying nothing. No codes changed.

Codes: frozen, compared with 0.9.5.
Ontology `7a9533f3fec8`. Specification: [/specification/0.9.6/](/specification/0.9.6/); downloads: [/downloads/0.9.6/](/downloads/0.9.6/).

## 0.9.5 (2026-11-30)

Reader fixes: OBS-1, OBS-2 and OBS-34 closed, OBS-25 closed (resolved by 0.9.3's scope). The reference reader no longer reads a service word in a line's name as a second service ("The Blonde Reset — Full Foil, Long Hair" is highlights), keeps an area only for services that have one ("Back to Roots — Root Touch-Up", hair lengths), and reads "Soak Off" or "Gel Removal" as the service its heading names. Checked against 93,933 real menu lines: no line moved between comparable and not comparable. Four conformance cases added; the runner reads a facet left out as unstated (Core 6). Whitepaper section 10 notes both fixes. New: OBS-36 (a back facial has no area). No codes changed.

Codes: frozen, compared with 0.9.4.
Ontology `892d853b382d`. Specification: [/specification/0.9.5/](/specification/0.9.5/); downloads: [/downloads/0.9.5/](/downloads/0.9.5/).

## 0.9.4 (2026-11-30)

OBS as a taxonomy and an ontology. `obs.ttl` and `obs.jsonld` now declare themselves as an OWL ontology (`https://openbeautystandard.org/ns`, with its version, licence and specification) and define every OBS term with a label, a meaning, a domain and a range: `obs:mayInclude` (what a service may include) and `obs:hasFacet` (the facets that mean something for a service) as object properties, `obs:default`, `obs:notWith`, `obs:doneBy`, `obs:readFromMenus`, `obs:key`, `obs:level` and the `obs:Code` datatype, so Protégé, reasoners and SPARQL know what they mean. No codes, concepts or words changed.

Codes: frozen, compared with 0.9.3.
Ontology `c3cb62b3a4dc`. Specification: [/specification/0.9.4/](/specification/0.9.4/); downloads: [/downloads/0.9.4/](/downloads/0.9.4/).

## 0.9.3 (2026-11-30)

All of beauty: barbering, permanent makeup, massage and spa, piercing, teeth and image consulting have codes, and only what isn't beauty is outside OBS (OBS-30, decided). Barbering is hair (fades, clipper cuts, line-ups, designs, beards, shaves); OBS Wellness (20 Massage & bodywork, 21 Spa & thermal), OBS Permanent Makeup & Piercing (30, 31) and OBS Beauty-Adjacent (35 Smile, 36 Image & color consulting) are draft extensions; future categories start at 40.

Also new: hair loss & restoration, polish change, paraffin, press-on nails, tanning bed and strip lashes; the area facet's `neck` and `multiple` (two areas or more, never compared with one area). The reference reader: a word outside OBS inside a service's own name ("Tattoo Removal") no longer puts a line out; what a line includes in brackets isn't its service; short words ("Tint", "Wax") are read beside the line's own services.

Codes: frozen, compared with 0.9.2.
Added: `20 massage`; `21 spa`; `30 pmu`; `31 piercing`; `35 teeth`; `36 image`; `01.01.07 hair.cut.fade`; `01.01.08 hair.cut.clipper`; `01.01.09 hair.cut.lineup`; `01.01.10 hair.cut.design`; `01.06.04 hair.treatment.hair_loss`; `01.11 hair.beard`; `01.11.01 hair.beard.color`; `01.12 hair.shave`; `01.12.01 hair.shave.face`; `01.12.02 hair.shave.head`; `20.01 massage.relaxation`; `20.02 massage.deep_tissue`; `20.03 massage.hot_stone`; `20.04 massage.prenatal`; `20.05 massage.lymphatic`; `20.06 massage.reflexology`; `20.07 massage.eastern`; `20.08 massage.cupping`; `21.01 spa.sauna`; `21.02 spa.hydro`; `21.03 spa.float`; `21.04 spa.salt`; `21.05 spa.cryo`; `30.01 pmu.brows`; `30.01.01 pmu.brows.microblading`; `30.01.02 pmu.brows.powder`; `30.01.03 pmu.brows.combo`; `30.01.04 pmu.brows.nano`; `30.02 pmu.lips`; `30.03 pmu.eyeliner`; `30.04 pmu.scalp`; `30.05 pmu.freckles`; `30.06 pmu.paramedical`; `30.07 pmu.removal`; `31.01 piercing.ear`; `31.02 piercing.body`; `31.03 piercing.jewelry`; `35.01 teeth.whitening`; `35.02 teeth.gems`; `36.01 image.color_analysis`; `36.02 image.styling`; `02.03.05 nails.enhancements.press_on`; `02.05 nails.polish`; `02.06 nails.paraffin`; `06.09 skin.uv_tanning`; `07.05 makeup.strip_lashes`.
Ontology `c3cb62b3a4dc`. Specification: [/specification/0.9.3/](/specification/0.9.3/); downloads: [/downloads/0.9.3/](/downloads/0.9.3/).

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
