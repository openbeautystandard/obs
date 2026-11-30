"""OBS reference implementation: menu lines to offerings, and the search contract (spec sections 7, 12, 13).

    from obs_reference import Registry, offerings_from_menu, search

Transport-independent: plain dicts in, plain dicts out, shaped by schema/. The reader is REVELLE's
the reference reader; the registry (codes, tree, facets) comes from the vocabulary files. Both are found by
scripts/obs_paths.py. Location,
distance and availability are a provider's own business and not decided here: an offering is what a menu
says, never an open appointment.
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Iterable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from obs_paths import VOCAB, voc  # noqa: E402

OBS_VERSION = '0.9'
SUPPORTED = ('0.9',)
URI = 'https://openbeautystandard.org/concepts/'
COMPARED = ('visit', 'extent', 'length', 'area')


class Registry:
    """Codes, the tree and the facets, from the one source."""

    def __init__(self, tax: Optional[voc.Taxonomy] = None, release: str = '0.9.0'):
        self.tax = tax or voc.load(VOCAB)
        self.release = release
        self.by_code = {t.code: t.key for t in self.tax.terms.values() if t.code}
        self.deprecated: dict[str, list[str]] = {}
        codes = VOCAB / 'codes.yaml'
        import yaml
        for row in (yaml.safe_load(codes.read_text()) or {}).get('codes') or []:
            if row.get('status') == 'deprecated':
                self.deprecated[row['code']] = list(row.get('replaced_by') or [])

    def code(self, key: str) -> str:
        return self.tax.terms[key].code

    def key(self, code: str) -> Optional[str]:
        return self.by_code.get(code)

    def facets_for(self, code: str) -> set[str]:
        key = self.key(code)
        return self.tax.facets_for(key) if key else set()

    def is_under(self, code: str, ancestor: str) -> bool:
        """By the registry's relationships, never by the codes' prefixes (spec 3)."""
        k, a = self.key(code), self.key(ancestor)
        return bool(k and a and self.tax.is_under(k, a))

    def default(self, facet: str) -> str:
        return self.tax.facets[facet].default


GROUPED_LINES = ('service', 'add_on', 'package')
GROUPED_BASIS = ('fixed', 'from', 'range', 'per_unit', 'hourly')


def price_group(reg: Registry, o: dict[str, Any]) -> Optional[str]:
    """What this offering's price may be compared with (spec 7), or None. Neutral: men's with men's, a
    master's with masters', a starting price with starting prices; a facet left out is `unstated`."""
    code, f, p = o.get('service_code'), o.get('facets') or {}, o.get('price') or {}
    if (o.get('classification') or {}).get('status') != 'placed' or not code or o.get('also_codes'):
        return None
    key = reg.key(code)
    if not key or reg.tax.terms[key].kind == 'category':
        return None
    line, basis = f.get('line', 'unstated'), p.get('basis', 'unstated')
    if line not in GROUPED_LINES or basis not in GROUPED_BASIS or not p.get('currency'):
        return None
    if line == 'package' and not p.get('quantity'):
        return None
    if basis == 'per_unit' and not p.get('unit'):
        return None
    means = reg.facets_for(code)
    parts = [code] + [f'{x}:{f.get(x, "unstated")}' for x in COMPARED if x in means]
    parts += [f'{x}:{f.get(x, "unstated")}' for x in ('audience', 'client', 'level')]
    parts += [f'line:{line}', f'basis:{basis}']
    if line == 'package':
        parts.append(f"quantity:{p['quantity']}")
    if basis in ('per_unit', 'hourly'):
        parts.append(f"unit:{p.get('unit') or 'hour'}")
    return '|'.join(parts)


def offerings_from_menu(reg: Registry, provider_id: str, menu: Iterable[dict[str, Any]], source_url: str,
                        observed_at: str, currency: str = 'USD') -> list[dict[str, Any]]:
    """Each line ({id, heading, text, price, price_type}) read into an offering, its words kept as written."""
    out = []
    via_word = {'name': 'line', 'section': 'heading', 'business': 'business'}
    for line in menu:
        c = voc.classify_line(line['text'], line.get('heading'), price_type=line.get('price_type'), tax=reg.tax)
        # stated facets only; `line` is always stated (the reader decides it from the words or the heading)
        facets = {f: getattr(c, f) for f in ('visit', 'audience', 'client', 'extent', 'length', 'area', 'level')
                  if getattr(c, f) != reg.default(f)}
        facets['line'] = c.line
        codes = c.codes(reg.tax)
        status = 'out_of_scope' if c.out_of_scope else ('placed' if codes else 'unclassified')
        code = codes[0] if len(codes) == 1 and status == 'placed' else None
        o: dict[str, Any] = {
            'obs_version': OBS_VERSION, 'registry_release': reg.release, 'provider_id': provider_id,
            'offering_id': str(line['id']), 'original_label': line['text'],
            'classification': {'status': status, **({'via': via_word[c.via]} if c.via else {})},
            'service_code': code, 'facets': facets,
            'evidence': [{'source_type': 'provider_menu', 'scope': 'business', 'source_url': source_url,
                          'observed_at': observed_at, 'text': line['text']}]}
        if line.get('heading'):
            o['heading'] = line['heading']
        if len(codes) > 1:
            o['also_codes'] = codes
        if code:
            o['concept_uri'] = URI + code
        if line.get('price') is not None:
            o['price'] = {'amount': line['price'], 'currency': currency,
                          'basis': c.basis if line.get('price_type') else 'unstated'}
            if line.get('quantity'):
                o['price']['quantity'] = line['quantity']
            o['price_group'] = price_group(reg, o)
        if line.get('extension'):
            o['provider_extension'] = line['extension']
        out.append(o)
    return out


def _error(code: str, message: str, **extra: Any) -> dict[str, Any]:
    return {'obs_version': OBS_VERSION, 'error': {'code': code, 'message': message, **extra}}


def search(reg: Registry, request: dict[str, Any], offerings: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """The search contract (spec 12): match by code (and, if asked, descendants), then facets, then price.

    exact       the code (or a provider extension under it), every asked facet stated and equal, the price
                within the limit on the asked basis
    descendant  as exact, for a concept under the asked one (include_descendants)
    uncertain   nothing contradicts the request, but something it asks isn't known: a facet the line
                doesn't state, or a starting price at or under the limit
    excluded    anything that contradicts it: another facet value, a package, a kids' price, a higher price,
                another currency, a price that isn't one visit's
    """
    if request.get('obs_version') not in SUPPORTED:
        return _error('unsupported_version', f"OBS {request.get('obs_version')} is not supported", supported_versions=list(SUPPORTED))
    code = request.get('service_code', '')
    if code in reg.deprecated:
        return _error('deprecated_code', f'{code} is deprecated', replaced_by=reg.deprecated[code])
    if not reg.key(code):
        return _error('unknown_code', f'{code} is not in registry {reg.release}')
    asked = request.get('facets') or {}
    for f, v in asked.items():
        if f not in reg.tax.facets or v not in reg.tax.facets[f].values:
            return _error('invalid_facet', f'{f}: {v} is not an OBS facet value')
    means = reg.facets_for(code)
    unsupported = sorted(f for f in asked if f in COMPARED and f not in means)
    price = request.get('price') or {}
    want_basis = price.get('basis', 'fixed')
    results = []
    for o in offerings:
        status, notes = _match(reg, code, request, asked, unsupported, price, want_basis, o)
        if status and (status != 'uncertain' or request.get('include_uncertain', True)):
            results.append({**o, 'match_status': status, 'match_notes': notes})
    order = {'exact': 0, 'descendant': 1, 'uncertain': 2}
    results.sort(key=lambda r: (order[r['match_status']], (r.get('price') or {}).get('amount', 0)))
    size = (request.get('page') or {}).get('size', 20)
    start = int((request.get('page') or {}).get('cursor') or 0)
    page = results[start:start + size]
    nxt = str(start + size) if start + size < len(results) else None
    return {'obs_version': OBS_VERSION, 'registry_release': reg.release, 'results': page,
            'unsupported_facets': unsupported, 'next_cursor': nxt, 'availability': 'not_included'}


def _match(reg: Registry, code: str, request: dict[str, Any], asked: dict[str, str], unsupported: list[str],
           price: dict[str, Any], want_basis: str, o: dict[str, Any]) -> tuple[Optional[str], list[str]]:
    notes: list[str] = []
    oc = o.get('service_code')
    if (o.get('classification') or {}).get('status') != 'placed' or not oc:
        return None, []
    if oc == code:
        status = 'exact'
    elif request.get('include_descendants') and reg.is_under(oc, code):
        status = 'descendant'
    else:
        return None, []
    f = o.get('facets') or {}
    # a price limit is a single visit's price unless the request asks for another kind of line
    if price and 'line' not in asked and f.get('line', 'service') != 'service':
        return None, []
    for name, want in asked.items():
        if name in unsupported:
            continue
        have = f.get(name, 'service' if name == 'line' else reg.default(name))
        if have == want:
            continue
        if have == reg.default(name) and name in COMPARED:
            notes.append(f'{name} not stated')
            status = 'uncertain'
            continue
        return None, []
    if price:
        p = o.get('price')
        if not p:
            notes.append('no price')
            status = 'uncertain'
        elif p['currency'] != price['currency']:
            return None, []
        elif p['basis'] not in ('fixed', 'from', 'range', 'unstated'):
            return None, []
        elif 'max' in price:
            if p['amount'] > price['max']:
                return None, []
            if p['basis'] != want_basis:
                notes.append(f"a {p['basis']} price: {p['amount']} is the lowest, not the price")
                status = 'uncertain'
    if o.get('provider_extension'):
        notes.append(f"provider extension {o['provider_extension']['code']} under {oc}")
    return status, notes
