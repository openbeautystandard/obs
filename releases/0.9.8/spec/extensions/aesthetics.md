# OBS Aesthetics 0.1, outline

**Status: outline, 30 November 2026. An official extension of the Open Beauty Standard, versioned separately
from OBS Core.** It inherits all of Core: identifiers and codes, facets, schemas, evidence, the price
comparison rule, the search contract and the conformance levels. It adds the concepts, facets and tests that
medical aesthetics needs, so that Core stays small and stable for salons that never offer them.

## What it covers

| Area | Codes | In this outline |
| --- | --- | --- |
| Injectables: neuromodulators, fillers, biostimulators, skin boosters, Kybella, thread lifts | `08` | defined (Core 0.9's Injectables, 19 concepts) |
| Laser and energy-based treatments | `09`-`19` (to allocate) | not yet defined |
| Body contouring | `09`-`19` | not yet defined |
| Advanced skin resurfacing | `09`-`19` | not yet defined |
| Non-surgical hair restoration | `09`-`19` | not yet defined |

Services a salon and a med spa both offer keep their Core codes in either place: facials (`06.01`), hair
removal including laser (`05`), peels and microneedling (`06.02`, `06.03`). Whether Core's laser & light
(`06.06`), skin tightening (`06.05`) and body treatments (`06.07`) are better defined here is open (OBS-30);
if they move, they keep their codes, and only the module they belong to changes.

## What it will add (to specify)

- **Pricing units and quantities**: per unit, per syringe, per area, per session, per vial; package and
  series quantities (Core's `price.unit` and `price.quantity`, with the extension's own unit list).
- **Requirements**: consultation, medical history, patch or test spot, prior treatment intervals.
- **Credentials and regulation**: who may perform a treatment (the professional's credential, a supervising
  physician), recorded as evidence about the provider. Classification never asserts licensure, safety or
  clinical suitability.
- **Its own conformance tests**, run with Core's: classification fixtures for aesthetic menus, price groups
  with units, and search cases.

## Declaring it

```json
{"obs_core": "0.9.0", "extensions": {"aesthetics": "0.1.0"}}
```

A platform that doesn't declare Aesthetics may ignore codes `08`-`19`; one that does must meet Core and the
extension at the levels it claims.

## Governance

The extension has its own maintainers and review group, and may invite medical-aesthetics bodies and
practitioners to shape it. Their remit is this extension, not Core.
