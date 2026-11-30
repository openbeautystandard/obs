# Open Beauty Standard (OBS)

**A common language for beauty services.** OBS is an open standard for describing, discovering and comparing
beauty services across menus, software and AI agents: a taxonomy of every beauty service, each with a
permanent code, and an ontology of how services relate and which prices are like for like. Website: **https://openbeautystandard.org**

**Status: 0.9, a public draft for comment (beta).** Not approved; open decisions are in
[spec/ISSUES.md](spec/ISSUES.md). Comments are welcome as issues.

| Path | What |
| --- | --- |
| [`spec/`](spec/) | OBS Core ([obs-core-0.9.md](spec/obs-core-0.9.md)), agent interoperability, conformance, the OBS Aesthetics extension (outline), open issues |
| [`vocabulary/`](vocabulary/) | the source: services tree (`services.yaml`), facets, expertise, occasions and salon facts (`people.yaml`), scope, and the code registry (`codes.yaml`) |
| [`schema/`](schema/) | JSON Schemas for offerings, search requests and responses, capabilities; the MCP tool definitions |
| [`reader/`](reader/) | the reference reader: one menu line, its heading and price, to OBS concepts and facets |
| [`reference/`](reference/) | the reference implementation: menu lines to offerings, and the search contract |
| [`conformance/`](conformance/) | the conformance runner (levels 1-4) and its fixtures |
| [`fixtures/`](fixtures/) | an invented salon's menu with the reader's readings |
| [`scripts/`](scripts/) | the code registry check, the exports (SKOS, JSON-LD, JSON, CSV) and schema generators |
| [`codes/released/`](codes/released/) | the frozen code registry of each release since 0.9.1: CI fails if a released code changes or goes |
| [`releases/`](releases/) | every release as it was cut: its specification, schemas and downloads; never rewritten |

```bash
pip install -r requirements.txt
python scripts/codes.py check                      # the code registry: append-only, frozen releases
python scripts/check_fixtures.py                   # the reader on the invented menu
python conformance/run.py --mcp --reader reference # conformance self-test of the reference implementation
python scripts/build_exports.py                    # SKOS Turtle, JSON-LD, JSON, codes; into dist/
```

To read a line yourself:

```python
import sys; sys.path.insert(0, 'reader')
import vocabulary as v
tax = v.load('vocabulary')
c = v.classify_line('Partial Balayage - Long Hair', 'Color', tax=tax)
print(c.codes(tax), c.extent, c.length)            # ['01.04.06'] partial long
```

## Licences

Proposed, not yet reviewed by counsel: Apache 2.0 for the specification and code, CC BY 4.0 for the
vocabulary and documentation. See [LICENSING.md](LICENSING.md). **No licence is granted until the licence
files are added**; until then, please ask before reusing.

## Contributing and governance

See [CONTRIBUTING.md](CONTRIBUTING.md) and [GOVERNANCE.md](GOVERNANCE.md). The founding paper is
*The Language of Beauty* (REVELLE Research, Whitepaper 001): https://openbeautystandard.org/whitepaper/

Contact: support@hellorevelle.com

An open industry initiative founded and maintained by [Revelle LLC](https://hellorevelle.com). © 2026 Revelle LLC.
