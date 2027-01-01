"""Build OBS's machine-readable exports from the one source, vocabulary/*.yaml.

    uv run --with rdflib python scripts/build_exports.py [--out dist] [--commit SHA]

Writes dist/<version>/: obs.ttl (SKOS, Turtle), obs.jsonld (the same graph as JSON-LD), obs.json
(plain JSON for code), manifest.json and SHA256SUMS. Nothing here is kept by hand: change the YAML, run
this again. Fails (exit 1) when a key is duplicated, a reference doesn't resolve or the tree has a
cycle, and parses its own Turtle back before it writes the manifest.

Left out of every export, because they are REVELLE's own and not part of the standard: `was` (where a
term came from in REVELLE's older lists), `slug` (REVELLE's page addresses) and `kinds` (REVELLE's
kinds of business). Addresses are the proposed pattern (spec/ISSUES.md, OBS-8); nothing is
published yet.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obs_paths import OBS, READER, VOCAB  # noqa: E402

ROOT = OBS
SRC = VOCAB
SPEC_VERSION = '0.9.10'
BASE = 'https://openbeautystandard.org/'
NS = BASE + 'ns#'
LICENCE = 'https://creativecommons.org/licenses/by/4.0/'
INTERNAL = {'was', 'slug', 'kinds'}
CODES: dict[str, str] = {}


def ontology_version() -> str:
    """The same hash REVELLE stores with every reading (app/models/menu_terms.version)."""
    h = hashlib.sha1()
    for p in sorted(SRC.glob('*.yaml')) + [READER]:
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def codes_by_key() -> dict[str, str]:
    """Active OBS codes (vocabulary/codes.yaml, scripts/codes.py)."""
    rows = (yaml.safe_load((SRC / 'codes.yaml').read_text()) or {}).get('codes') or []
    return {r['key']: str(r['code']) for r in rows if r.get('status', 'active') == 'active'}


def concept_uri(key: str) -> str:
    """A concept's permanent address is its code: https://openbeautystandard.org/concepts/01.04.06."""
    return f'{BASE}concepts/{CODES[key]}'


def facet_uri(facet: str, value: str | None = None) -> str:
    """A facet's address, and a value's: https://openbeautystandard.org/facets/extent/partial (OBS-8)."""
    return f'{BASE}facets/{facet}' + (f'/{value}' if value else '')


def people_uri(kind: str, key: str) -> str:
    """/expertise/{key}, /occasions/{key}, /salon-facts/{key}: the pages that show them (OBS-8)."""
    return f"{BASE}{ {'occasion': 'occasions', 'salon-fact': 'salon-facts'}.get(kind, kind)}/{key}"


def walk(terms: list[dict[str, Any]], parent: str | None, depth: int, out: list[dict[str, Any]]) -> None:
    kinds = ['category', 'service', 'technique']
    for t in terms:
        row = {k: v for k, v in t.items() if k not in INTERNAL and k != 'children'}
        row['level'] = kinds[min(depth, 2)]
        row['broader'] = parent
        out.append(row)
        walk(t.get('children') or [], t['key'], depth + 1, out)


def load() -> dict[str, Any]:
    services: list[dict[str, Any]] = []
    walk(yaml.safe_load((SRC / 'services.yaml').read_text()), None, 0, services)
    CODES.clear()
    CODES.update(codes_by_key())
    modules = (yaml.safe_load((SRC / 'codes.yaml').read_text()) or {}).get('modules') or []

    def module(code: str) -> str:
        top = int(code.split('.')[0]) if code else 0
        return next((m['name'] for m in modules if int(m['top'][:2]) <= top <= int(m['top'][-2:])), 'core')
    for s in services:
        s['code'] = CODES.get(s['key'], '')
        s['module'] = module(s['code'])
    facets = yaml.safe_load((SRC / 'facets.yaml').read_text())
    people = yaml.safe_load((SRC / 'people.yaml').read_text())
    scope = yaml.safe_load((SRC / 'scope.yaml').read_text())
    strip = lambda rows: [{k: v for k, v in r.items() if k not in INTERNAL} for r in rows]  # noqa: E731
    return {'services': services, 'facets': facets, 'expertise': strip(people['expertise']),
            'occasions': strip(people['occasions']), 'salon_facts': strip(people['salon_facts']),
            'out_of_scope': scope['out_of_scope']}


def check(data: dict[str, Any]) -> list[str]:
    """Keys unique, every reference resolves, the tree has no cycle."""
    problems: list[str] = []
    keys = [s['key'] for s in data['services']]
    for kind in ('expertise', 'occasions', 'salon_facts'):
        keys += [r['key'] for r in data[kind]]
    seen: set[str] = set()
    for k in keys:
        if k in seen:
            problems.append(f'duplicate key {k}')
        seen.add(k)
    services = {s['key']: s for s in data['services']}
    for s in data['services']:
        if not s.get('code'):
            problems.append(f"{s['key']}: no OBS code (run scripts/codes.py assign)")
        for ref in s.get('includes') or []:
            if ref not in services:
                problems.append(f'{s["key"]} includes unknown {ref}')
        for f in s.get('facets') or []:
            if f not in data['facets']:
                problems.append(f'{s["key"]} has unknown facet {f}')
        node, hops = s, 0
        while node.get('broader'):
            node, hops = services[node['broader']], hops + 1
            if hops > len(services):
                problems.append(f'cycle above {s["key"]}')
                break
    return problems


# OBS's own terms, declared so ontology tools (Protégé, reasoners, SPARQL) know what each one means and connects:
# (local name, kind, label, comment, domain, range). Kinds: object (links two things), data (a value), datatype.
TERMS = (
    ('mayInclude', 'object', 'may include',
     'A service that commonly comes with this one, so a line naming both is still this one service (brow lamination '
     'may include brow tint; "Shampoo, Cut & Blowdry" is a haircut). Not a claim that every provider includes it.',
     'skos:Concept', 'skos:Concept'),
    ('hasFacet', 'object', 'has facet',
     'A facet that means something for this service and its narrower concepts (highlights: extent; waxing: area). '
     'Prices are compared only between offerings with the same value of each such facet.',
     'skos:Concept', 'skos:Collection'),
    ('usualValue', 'object', 'usual value',
     'The value of a facet this service has when a line names it: a facial is on the face, so "Face Firming Facial" is a '
     'facial with area unstated, while "Belly Facial" is area chest. Reads the same as saying nothing.',
     'skos:Concept', 'skos:Concept'),
    ('default', 'object', 'default value',
     "The value a facet takes when a menu line doesn't say (area: unstated; visit: full).",
     'skos:Collection', 'skos:Concept'),
    ('notWith', 'data', 'not with',
     'Words that, on the same menu line, mean the line is not this service ("brazilian blowout" is not a blowout).',
     'skos:Concept', 'rdf:langString'),
    ('doneBy', 'data', 'done by', 'The trade that usually provides this category (hair, nail, esthetician, medical...).',
     'skos:Concept', 'xsd:string'),
    ('readFromMenus', 'data', 'read from menus',
     'False for a concept a professional picks but a reader never assigns from menu words.',
     'skos:Concept', 'xsd:boolean'),
    ('key', 'data', 'key', 'The permanent text key of a concept (hair.color.balayage); never reused.',
     'skos:Concept', 'xsd:string'),
    ('level', 'data', 'level', 'Where a concept sits in the services tree: category, service or technique.',
     'skos:Concept', 'xsd:string'),
    ('version', 'data', 'version', 'The OBS release a concept scheme belongs to.', 'skos:ConceptScheme', 'xsd:string'),
    ('Code', 'datatype', 'OBS code',
     'A permanent numeric code, two digits per level, dot-separated, a string never a number: 01 (Hair), 01.04 '
     '(Hair color), 01.04.06 (Balayage).', None, None),
)


def terms(g, OBS):  # type: ignore[no-untyped-def]
    """The ontology itself and its terms, declared in the graph."""
    from rdflib import OWL, RDF, RDFS, SKOS, XSD, Literal, URIRef
    from rdflib.namespace import DCTERMS
    names = {'skos:Concept': SKOS.Concept, 'skos:Collection': SKOS.Collection,
             'skos:ConceptScheme': SKOS.ConceptScheme, 'rdf:langString': RDF.langString,
             'xsd:string': XSD.string, 'xsd:boolean': XSD.boolean}
    onto = URIRef(NS.rstrip('#'))
    g.bind('owl', OWL)
    g.bind('rdfs', RDFS)
    g.add((onto, RDF.type, OWL.Ontology))
    g.add((onto, RDFS.label, Literal('Open Beauty Standard (OBS)', lang='en')))
    g.add((onto, RDFS.comment, Literal(
        'An open taxonomy and ontology of beauty services: every service a permanent code, its facets, what it may '
        'include, and which prices are like for like. Services, facets, expertise, occasions and salon facts are SKOS '
        'concept schemes; the terms below are OBS\'s own.', lang='en')))
    g.add((onto, OWL.versionInfo, Literal(SPEC_VERSION)))
    g.add((onto, OWL.versionIRI, URIRef(f'{BASE}downloads/{SPEC_VERSION}/obs.ttl')))
    g.add((onto, DCTERMS.license, URIRef(LICENCE)))
    g.add((onto, RDFS.seeAlso, URIRef(f'{BASE}specification/{SPEC_VERSION}/')))
    kinds = {'object': OWL.ObjectProperty, 'data': OWL.DatatypeProperty, 'datatype': RDFS.Datatype}
    for name, kind, label, comment, domain, rng in TERMS:
        u = OBS[name]
        g.add((u, RDF.type, kinds[kind]))
        g.add((u, RDFS.label, Literal(label, lang='en')))
        g.add((u, RDFS.comment, Literal(comment, lang='en')))
        g.add((u, RDFS.isDefinedBy, onto))
        if domain:
            g.add((u, RDFS.domain, names[domain]))
        if rng:
            g.add((u, RDFS.range, names[rng]))


def graph(data: dict[str, Any]):  # type: ignore[no-untyped-def]
    from rdflib import RDF, SKOS, Graph, Literal, Namespace, URIRef
    from rdflib.namespace import DCTERMS, XSD

    OBS = Namespace(NS)
    g = Graph()
    g.bind('skos', SKOS)
    g.bind('dct', DCTERMS)
    g.bind('obs', OBS)
    schemes = {name: URIRef(f'{BASE}scheme/{name}') for name in ('services', 'facets', 'expertise', 'occasions', 'salon-facts')}
    for name, s in schemes.items():
        g.add((s, RDF.type, SKOS.ConceptScheme))
        g.add((s, SKOS.prefLabel, Literal(f'OBS {name.replace("-", " ")}', lang='en')))
        g.add((s, DCTERMS.license, URIRef(LICENCE)))
        g.add((s, OBS.version, Literal(SPEC_VERSION)))

    terms(g, OBS)

    def words(u: URIRef, ws: list[str] | None) -> None:
        for w in ws or []:
            g.add((u, SKOS.altLabel, Literal(str(w), lang='en')))

    for s in data['services']:
        u = URIRef(concept_uri(s['key']))
        g.add((u, RDF.type, SKOS.Concept))
        g.add((u, SKOS.inScheme, schemes['services']))
        g.add((u, SKOS.notation, Literal(s['code'], datatype=OBS.Code)))
        g.add((u, OBS.key, Literal(s['key'])))
        g.add((u, SKOS.prefLabel, Literal(s['label'], lang='en')))
        g.add((u, OBS.level, Literal(s['level'])))
        words(u, s.get('words'))
        if s['broader']:
            g.add((u, SKOS.broader, URIRef(concept_uri(s['broader']))))
            g.add((URIRef(concept_uri(s['broader'])), SKOS.narrower, u))
        else:
            g.add((u, SKOS.topConceptOf, schemes['services']))
        for ref in s.get('includes') or []:
            g.add((u, OBS.mayInclude, URIRef(concept_uri(ref))))
        for phrase in s.get('not_with') or []:
            g.add((u, OBS.notWith, Literal(str(phrase), lang='en')))
        for f in s.get('facets') or []:
            g.add((u, OBS.hasFacet, URIRef(facet_uri(f))))
        for f, value in (s.get('usual') or {}).items():
            g.add((u, OBS.usualValue, URIRef(facet_uri(f, value))))
        for trade in s.get('trades') or []:
            g.add((u, OBS.doneBy, Literal(str(trade))))
        if s.get('read') is False:
            g.add((u, OBS.readFromMenus, Literal(False, datatype=XSD.boolean)))

    for f, spec in data['facets'].items():
        fu = URIRef(facet_uri(f))
        g.add((fu, RDF.type, SKOS.Collection))
        g.add((fu, SKOS.prefLabel, Literal(spec['label'], lang='en')))
        g.add((fu, OBS.default, URIRef(facet_uri(f, str(spec['default'])))))
        for v, vs in (spec.get('values') or {}).items():
            vu = URIRef(facet_uri(f, str(v)))
            g.add((vu, RDF.type, SKOS.Concept))
            g.add((vu, SKOS.inScheme, schemes['facets']))
            g.add((vu, SKOS.notation, Literal(f'{f}:{v}')))
            g.add((vu, SKOS.prefLabel, Literal((vs or {}).get('label', str(v)), lang='en')))
            words(vu, (vs or {}).get('words'))
            g.add((fu, SKOS.member, vu))

    for kind, path, scheme in (('expertise', 'expertise', 'expertise'), ('occasions', 'occasion', 'occasions'),
                               ('salon_facts', 'salon-fact', 'salon-facts')):
        for r in data[kind]:
            u = URIRef(people_uri(path, r['key']))
            g.add((u, RDF.type, SKOS.Concept))
            g.add((u, SKOS.inScheme, schemes[scheme]))
            g.add((u, SKOS.notation, Literal(r['key'])))
            g.add((u, SKOS.prefLabel, Literal(r['label'], lang='en')))
            words(u, r.get('words'))
    return g


def plain(data: dict[str, Any]) -> dict[str, Any]:
    return {'obs': SPEC_VERSION, 'ontology': ontology_version(), 'licence': 'CC-BY-4.0',
            'services': [{k: v for k, v in s.items()} for s in data['services']],
            'facets': data['facets'], 'expertise': data['expertise'], 'occasions': data['occasions'],
            'salon_facts': data['salon_facts'], 'out_of_scope': data['out_of_scope']}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument('--out', default=str(OBS / 'dist'))
    p.add_argument('--commit', default=None)
    a = p.parse_args()
    data = load()
    problems = check(data)
    if problems:
        print('\n'.join(problems), file=sys.stderr)
        return 1
    version = ontology_version()
    out = Path(a.out) / f'{SPEC_VERSION}+{version}'
    out.mkdir(parents=True, exist_ok=True)
    g = graph(data)
    (out / 'obs.ttl').write_text(g.serialize(format='turtle'))
    (out / 'obs.jsonld').write_text(g.serialize(format='json-ld', indent=1))
    (out / 'obs.json').write_text(json.dumps(plain(data), indent=1, ensure_ascii=False))

    from rdflib import Graph
    back = Graph().parse(out / 'obs.ttl', format='turtle')
    if len(back) != len(g):
        print(f'Turtle read back {len(back)} triples, wrote {len(g)}', file=sys.stderr)
        return 1

    commit = a.commit or subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', 'HEAD'],
                                        capture_output=True, text=True).stdout.strip()
    rows = [s for s in data['services']]
    (out / 'codes.json').write_text(json.dumps([{'code': s['code'], 'key': s['key'], 'label': s['label'], 'level': s['level'],
                                                'parent': CODES.get(s['broader'] or '', None), 'uri': concept_uri(s['key'])}
                                               for s in rows], indent=1, ensure_ascii=False))
    import csv, io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['code', 'key', 'label', 'level', 'parent', 'uri'])
    for s in rows:
        w.writerow([s['code'], s['key'], s['label'], s['level'], CODES.get(s['broader'] or '', ''), concept_uri(s['key'])])
    (out / 'codes.csv').write_text(buf.getvalue())
    (out / 'codes.yaml').write_text((SRC / 'codes.yaml').read_text())   # reserved codes (09-11) are in it
    files = ['obs.ttl', 'obs.jsonld', 'obs.json', 'codes.yaml', 'codes.json', 'codes.csv']
    sums = {f: hashlib.sha256((out / f).read_bytes()).hexdigest() for f in files}
    counts = {'categories': sum(s['level'] == 'category' for s in data['services']),
              'services': sum(s['level'] == 'service' for s in data['services']),
              'techniques': sum(s['level'] == 'technique' for s in data['services']),
              'facets': len(data['facets']), 'expertise': len(data['expertise']),
              'occasions': len(data['occasions']), 'salon_facts': len(data['salon_facts']),
              'triples': len(g)}
    manifest = {'obs': SPEC_VERSION, 'status': 'draft, not approved', 'ontology': version, 'source_commit': commit,
                'licence': {'vocabulary': 'CC-BY-4.0'}, 'counts': counts,
                'files': [{'path': f, 'sha256': sums[f]} for f in files]}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=1))
    (out / 'SHA256SUMS').write_text(''.join(f'{sums[f]}  {f}\n' for f in files))
    print(f'{out}: {counts}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
