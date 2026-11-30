"""OBS Schema: JSON Schemas (draft 2020-12) for exchanging offerings and searching them, generated from
the facets (vocabulary/facets.yaml) so their values are never typed twice.

    uv run python scripts/build_schemas.py      # writes schema/*.schema.json

offering         one menu line as OBS reads it: code, provider extension, facets, price, evidence
search-request   a transport-independent search by code and facets
search-response  results with a match status, or an error
capabilities     what an implementation supports (version negotiation)
mcp-tools        the optional MCP binding: tool definitions using the schemas above
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from obs_paths import OBS, VOCAB  # noqa: E402

OUT = OBS / 'schema'
BASE = 'https://openbeautystandard.org/schema/0.9/'
OBS_VERSION = '0.9'
SEG = '(0[1-9]|[1-9][0-9])'
CODE = f'^{SEG}(\\.{SEG}){{0,2}}$'
COMPARED_FACETS = ('visit', 'extent', 'length', 'area')    # the ones a price group is made of (spec 7)


def facets() -> dict[str, Any]:
    return yaml.safe_load((VOCAB / 'facets.yaml').read_text())


def common(f: dict[str, Any]) -> dict[str, Any]:
    basis = list(f['basis']['values']) + ['unstated']
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': BASE + 'common.schema.json',
        'title': 'OBS common definitions',
        '$defs': {
            'obs_version': {'type': 'string', 'description': f'informational: the OBS version the sender speaks ({OBS_VERSION}); any value is accepted'},
            'code': {'type': 'string', 'pattern': CODE, 'description': 'An OBS code: two digits per level, 00 reserved; a string, never a number.'},
            'local_code': {'type': 'string', 'pattern': f'^{SEG}$'},
            'facets': {'type': 'object', 'additionalProperties': {'type': 'string'},
                       'description': 'Facet values the line states. A facet left out is unstated, never a wildcard. '
                                      'Unknown facets or values are ignored, never an error.',
                       'properties': {k: {'type': 'string', 'description': f"{v['label']}; known values: {', '.join(v['values'])}"}
                                      for k, v in f.items()}},
            'currency': {'type': 'string', 'pattern': '^[A-Z]{3}$', 'description': 'ISO 4217'},
            'price': {'type': 'object', 'additionalProperties': False, 'required': ['currency'],
                      'properties': {'amount': {'type': 'number', 'minimum': 0, 'description': 'fixed: the price; from: the lowest; per_unit / hourly: per unit or hour'},
                                     'max': {'type': 'number', 'minimum': 0, 'description': 'range: the highest'},
                                     'currency': {'$ref': '#/$defs/currency'}, 'basis': {'enum': basis},
                                     'unit': {'type': 'string', 'description': 'per_unit: what one unit is (unit, strand, area, syringe...); hourly: hour'},
                                     'quantity': {'type': 'integer', 'minimum': 1, 'description': 'package: how many visits or sessions'},
                                     'promotional': {'type': 'boolean', 'description': 'a promotional or introductory price'},
                                     'additional_charges': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                                         'required': ['label', 'amount'], 'properties': {'label': {'type': 'string'}, 'amount': {'type': 'number', 'minimum': 0},
                                         'mandatory': {'type': 'boolean'}}}}}},
            'provider_extension': {
                'type': 'object', 'additionalProperties': False, 'required': ['namespace', 'code', 'label'],
                'description': "A provider's own offering under a canonical code. Its identity is (namespace, service_code, code); it never redefines the concept, and a client that doesn't know it uses service_code.",
                'properties': {'namespace': {'type': 'string', 'format': 'uri', 'pattern': '^https://[^/]+',
                                             'description': 'An https address on a domain the provider controls'},
                               'code': {'$ref': '#/$defs/local_code'}, 'label': {'type': 'string', 'minLength': 1}}},
            'evidence': {'type': 'object', 'additionalProperties': False, 'required': ['source_type', 'scope', 'observed_at'],
                         'properties': {'source_type': {'enum': ['provider_menu', 'booking_page', 'professional_page', 'salon_page',
                                                                 'professional_statement', 'provider_api', 'other']},
                                        'scope': {'enum': ['business', 'professional'],
                                                  'description': "business: what the business offers; professional: a named person's own claim"},
                                        'professional_id': {'type': 'string'},
                                        'source_url': {'type': 'string', 'format': 'uri'},
                                        'observed_at': {'type': 'string', 'format': 'date'},
                                        'text': {'type': 'string', 'description': 'the words as written'},
                                        'claim': {'type': 'string', 'description': 'explicit (the source says it) or inferred (read from context, such as a heading)'}}},
            'error': {'type': 'object', 'additionalProperties': False, 'required': ['code', 'message'],
                      'properties': {'code': {'type': 'string', 'description': 'invalid_request (no usable service_code) or internal; anything else is a note, not an error'},
                                     'message': {'type': 'string'},
                                     'replaced_by': {'type': 'array', 'items': {'$ref': '#/$defs/code'}},
                                     'supported_versions': {'type': 'array', 'items': {'type': 'string'}}}},
        }}


def offering() -> dict[str, Any]:
    ref = 'common.schema.json#/$defs/'
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': BASE + 'offering.schema.json',
        'title': 'OBS offering', 'description': 'One menu line, kept as written, with its OBS reading.',
        'type': 'object', 'additionalProperties': False,
        'required': ['provider_id', 'offering_id', 'original_label'],
        'properties': {
            'obs_version': {'$ref': ref + 'obs_version'},
            'registry_release': {'type': 'string'},
            'provider_id': {'type': 'string', 'minLength': 1}, 'offering_id': {'type': 'string', 'minLength': 1},
            'original_label': {'type': 'string', 'minLength': 1}, 'heading': {'type': 'string'},
            'classification': {'type': 'object', 'additionalProperties': False, 'required': ['status'],
                               'properties': {'status': {'enum': ['placed', 'unclassified', 'reserved_domain', 'out_of_scope']},
                                              'via': {'enum': ['line', 'heading', 'business', 'provider']}}},
            'service_code': {'oneOf': [{'$ref': ref + 'code'}, {'type': 'null'}],
                             'description': 'null when unclassified, out of scope, or a combination (then see also_codes)'},
            'also_codes': {'type': 'array', 'items': {'$ref': ref + 'code'}, 'description': 'a combination: every service the line names'},
            'concept_uri': {'type': 'string', 'format': 'uri'},
            'provider_extension': {'$ref': ref + 'provider_extension'},
            'facets': {'$ref': ref + 'facets'},
            'price': {'$ref': ref + 'price'},
            'duration': {'type': 'object', 'additionalProperties': False,
                         'properties': {'minutes': {'type': 'integer', 'minimum': 1}, 'processing_minutes': {'type': 'integer', 'minimum': 0}}},
            'requires': {'type': 'array', 'items': {'enum': ['consultation', 'patch_test', 'prior_visit']}},
            'delivery': {'type': 'array', 'items': {'enum': ['in_salon', 'mobile', 'at_home', 'online']}},
            'includes': {'type': 'array', 'items': {'$ref': ref + 'code'}, 'description': 'concepts the offering explicitly includes (a toner with highlights)'},
            'charged_separately': {'type': 'array', 'items': {'$ref': ref + 'code'}},
            'price_group': {'oneOf': [{'type': 'string'}, {'type': 'null'}],
                            'description': 'code|facet:value|...; null when the price is never compared'},
            'evidence': {'type': 'array', 'items': {'$ref': ref + 'evidence'}},
        }}


def request() -> dict[str, Any]:
    ref = 'common.schema.json#/$defs/'
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': BASE + 'search-request.schema.json',
        'title': 'OBS search request', 'type': 'object', 'additionalProperties': False,
        'required': ['service_code'],
        'properties': {
            'obs_version': {'$ref': ref + 'obs_version'},
            'service_code': {'$ref': ref + 'code'},
            'expand': {'type': 'string', 'default': 'nearby',
                       'description': 'how far to look: exact | narrower | nearby (exact, narrower, broader, sibling) | category; unknown values are read as nearby'},
            'include_descendants': {'type': 'boolean', 'description': '0.9.0: true reads as expand narrower, false as exact; still accepted'},
            'facets': {'$ref': ref + 'facets'},
            'location': {'type': 'object', 'additionalProperties': False,
                         'properties': {'query': {'type': 'string'}, 'lat': {'type': 'number'}, 'lng': {'type': 'number'},
                                        'radius_km': {'type': 'number', 'exclusiveMinimum': 0}}},
            'price': {'type': 'object', 'additionalProperties': False, 'required': ['currency'],
                      'properties': {'max': {'type': 'number', 'minimum': 0}, 'currency': {'$ref': ref + 'currency'},
                                     'basis': {'enum': ['fixed', 'from', 'range'], 'default': 'fixed'}}},
            'include_uncertain': {'type': 'boolean', 'default': True},
            'page': {'type': 'object', 'additionalProperties': False,
                     'properties': {'size': {'type': 'integer', 'minimum': 1, 'maximum': 100, 'default': 20}, 'cursor': {'type': 'string'}}},
        }}


def response() -> dict[str, Any]:
    ref = 'common.schema.json#/$defs/'
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': BASE + 'search-response.schema.json',
        'title': 'OBS search response', 'type': 'object', 'additionalProperties': False,
        'required': [],
        'properties': {
            'obs_version': {'$ref': ref + 'obs_version'}, 'registry_release': {'type': 'string'},
            'results': {'type': 'array', 'items': {'allOf': [
                {'$ref': 'offering.schema.json'},
                {'required': ['match_status', 'service_code']}]},
                'description': 'each an offering plus match_status and match_notes'},
            'answered_as': {'oneOf': [{'$ref': ref + 'code'}, {'type': 'null'}], 'description': 'the code the search used (a retired or unknown code answers as its replacement or nearest known parent)'},
            'expand': {'type': 'string'},
            'notes': {'type': 'array', 'items': {'type': 'string'}, 'description': 'what was ignored, assumed or answered differently'},
            'unsupported_facets': {'type': 'array', 'items': {'type': 'string'},
                                   'description': 'facets asked for that the concept does not have; ignored'},
            'next_cursor': {'oneOf': [{'type': 'string'}, {'type': 'null'}]},
            'availability': {'const': 'not_included', 'description': 'an offering is not an open appointment'},
            'error': {'$ref': ref + 'error'},
        },
        'oneOf': [{'required': ['results']}, {'required': ['error']}],
        '$defs': {}}


def response_result_props() -> dict[str, Any]:
    return {'relation': {'type': 'string', 'description': 'exact | narrower | broader | sibling | same_category; read an unknown value as same_category'},
            'fit': {'type': 'string', 'description': 'full (every asked facet and the price known and met) | partial'},
            'match_status': {'type': 'string', 'description': '0.9.0: exact | descendant | uncertain | related; kept for older clients'},
            'match_notes': {'type': 'array', 'items': {'type': 'string'}}}


def capabilities() -> dict[str, Any]:
    return {
        '$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': BASE + 'capabilities.schema.json',
        'title': 'OBS capabilities', 'type': 'object', 'additionalProperties': False,
        'required': ['obs_core', 'registry_release', 'profiles'],
        'properties': {'obs_core': {'type': 'string', 'description': 'the OBS Core release implemented, e.g. 0.9.0'},
                       'extensions': {'type': 'object', 'additionalProperties': {'type': 'string'},
                                      'propertyNames': {'enum': ['aesthetics', 'wellness']},
                                      'description': 'official extensions implemented and their releases, e.g. {"aesthetics": "0.1.0"}'},
                       'obs_versions': {'type': 'array', 'items': {'type': 'string'}, 'minItems': 1},
                       'registry_release': {'type': 'string'},
                       'profiles': {'type': 'array', 'items': {'enum': ['obs-0.9-l1', 'obs-0.9-l2', 'obs-0.9-l3', 'obs-0.9-l4']}},
                       'facets': {'type': 'array', 'items': {'type': 'string'}},
                       'include_descendants': {'type': 'boolean'}, 'currencies': {'type': 'array', 'items': {'type': 'string'}},
                       'live_availability': {'type': 'boolean', 'description': 'true only when backed by the provider'},
                       'self_test': {'type': 'string', 'format': 'uri', 'description': 'the published self-test report'}}}


def mcp_tools(req: dict[str, Any], resp: dict[str, Any], caps: dict[str, Any]) -> dict[str, Any]:
    strip = lambda s: {k: v for k, v in s.items() if k not in ('$schema', '$id', 'title')}  # noqa: E731
    return {'binding': 'mcp', 'obs_version': OBS_VERSION, 'mcp_revisions': '2025-06-18 or later (outputSchema, structuredContent)',
            'tools': [
                {'name': 'obs_search_services', 'title': 'Search beauty services (OBS)',
                 'description': 'Find offerings by OBS code and facets. Returns offerings with a match status and evidence; not appointment availability.',
                 'inputSchema': strip(req), 'outputSchema': strip(resp),
                 'annotations': {'readOnlyHint': True, 'openWorldHint': True}},
                {'name': 'obs_capabilities', 'title': 'OBS capabilities',
                 'description': 'Which OBS versions, registry release, profiles and facets this server supports.',
                 'inputSchema': {'type': 'object', 'additionalProperties': False, 'properties': {}},
                 'outputSchema': strip(caps), 'annotations': {'readOnlyHint': True}}]}


def bundle(node: Any, docs: dict[str, Any], here: str = '') -> Any:
    """Inline every $ref to the other files (and refs inside them): MCP tool schemas must stand alone."""
    if isinstance(node, dict):
        if '$ref' in node and (here or not node['$ref'].startswith('#')):
            file, _, frag = node['$ref'].partition('#')
            name = file.replace('.schema.json', '') if file else here
            target = docs[name]
            for part in [p for p in frag.split('/') if p]:
                target = target[part]
            rest = {k: v for k, v in node.items() if k != '$ref'}
            body = {k: v for k, v in target.items() if k not in ('$schema', '$id', 'title', '$defs')}
            return {**bundle(body, docs, name), **rest}
        return {k: bundle(v, docs, here) for k, v in node.items()}
    if isinstance(node, list):
        return [bundle(v, docs, here) for v in node]
    return node


def relax(node: Any) -> Any:
    """Forward and backward compatible: an object never refuses a field it doesn't know."""
    if isinstance(node, dict):
        return {k: relax(v) for k, v in node.items() if not (k == 'additionalProperties' and v is False)}
    if isinstance(node, list):
        return [relax(v) for v in node]
    return node


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    f = facets()
    resp = response()
    resp['properties']['results']['items']['allOf'].append({'properties': response_result_props()})
    # offering.schema.json forbids extra properties; a result is an offering plus two fields
    res_offering = offering()
    res_offering['$id'] = BASE + 'result.schema.json'
    res_offering['title'] = 'OBS search result'
    res_offering['properties'].update(response_result_props())
    res_offering['required'] = res_offering['required'] + ['relation', 'service_code']
    resp['properties']['results']['items'] = {'$ref': 'result.schema.json'}
    docs = {'common': common(f), 'offering': offering(), 'result': res_offering, 'search-request': request(),
            'search-response': resp, 'capabilities': capabilities()}
    docs = {k: relax(v) for k, v in docs.items()}
    resp = docs['search-response']
    for name, doc in docs.items():
        (OUT / f'{name}.schema.json').write_text(json.dumps(doc, indent=1) + '\n')
    (OUT / 'mcp-tools.json').write_text(json.dumps(mcp_tools(bundle(docs['search-request'], docs), bundle(resp, docs), bundle(docs['capabilities'], docs)), indent=1) + '\n')
    print(f'{OUT}: ' + ', '.join(f'{n}.schema.json' for n in docs) + ', mcp-tools.json')


if __name__ == '__main__':
    main()
