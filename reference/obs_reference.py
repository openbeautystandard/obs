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

import re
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
    if f.get('area') == 'multiple':                 # two areas or more: never one area's price
        return None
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
                        observed_at: str, currency: str = 'USD', kind: Optional[str] = None) -> list[dict[str, Any]]:
    """Each line ({id, heading, text, price, price_type}) read into an offering, its words kept as written.
    kind: the business's kind or the professional's trade, when known (spec 8: read with the line)."""
    out = []
    via_word = {'name': 'line', 'section': 'heading', 'business': 'business'}
    for line in menu:
        c = voc.classify_line(line['text'], line.get('heading'), kind=line.get('kind') or kind,
                              price_type=line.get('price_type'), tax=reg.tax)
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
                          'observed_at': observed_at, 'text': line['text'],
                          'claim': 'explicit' if c.via == 'name' else 'inferred'}]}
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


RELATIONS = ('exact', 'narrower', 'broader', 'sibling', 'same_category')
EXPAND = {'exact': ('exact',), 'narrower': ('exact', 'narrower'),
          'nearby': ('exact', 'narrower', 'broader', 'sibling'),
          'category': ('exact', 'narrower', 'broader', 'sibling', 'same_category')}
DISTANCE = {'exact': 0, 'narrower': 1, 'broader': 1, 'sibling': 2, 'same_category': 3}
CODE_SHAPE = re.compile(r'^\d{2}(\.\d{2}){0,2}$')


def relation(reg: Registry, asked: str, offered: str) -> Optional[str]:
    """How an offered concept relates to the asked one, by the registry (never by the digits)."""
    a, o = reg.key(asked), reg.key(offered)
    if not a or not o:
        return None
    if a == o:
        return 'exact'
    if reg.tax.is_under(o, a):
        return 'narrower'
    if reg.tax.is_under(a, o):
        return 'broader'
    if reg.tax.terms[a].parent and reg.tax.terms[a].parent == reg.tax.terms[o].parent:
        return 'sibling'
    if reg.tax.terms[a].category == reg.tax.terms[o].category:
        return 'same_category'
    return None


def resolve(reg: Registry, code: str, notes: list[str]) -> Optional[str]:
    """Tolerant: a retired code answers as its replacement; an unknown one as its nearest known parent."""
    if code in reg.deprecated:
        rep = reg.deprecated[code]
        if rep:
            notes.append(f"{code} is retired; answered as {rep[0]}" + (f" (also replaced by {', '.join(rep[1:])})" if rep[1:] else ''))
            return rep[0]
    if reg.key(code):
        return code
    parts = code.split('.')
    while len(parts) > 1:
        parts.pop()
        if reg.key('.'.join(parts)):
            notes.append(f"{code} isn't in this registry; answered as {'.'.join(parts)}")
            return '.'.join(parts)
    notes.append(f"{code} isn't in this registry")
    return None


def search(reg: Registry, request: dict[str, Any], offerings: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """The search contract (agent spec): tolerant in what it accepts, labelled in what it returns.

    Every result says how its concept relates to the asked one (`relation`: exact, narrower, broader, sibling,
    same_category) and how well it fits the asked facets and price (`fit`: full or partial). The client decides
    what to show. `expand` sets how far to look: exact, narrower, nearby (the default: exact, narrower, broader,
    sibling) or category. Unknown fields, versions, codes and facet values never fail a request: they are
    ignored or answered as best as possible, with a note. Only a request with no usable code is an error.
    """
    if not isinstance(request, dict) or not isinstance(request.get('service_code'), str) \
            or not CODE_SHAPE.match(request['service_code']):
        return _error('invalid_request', 'a request needs a service_code like "01.04.06"')
    notes: list[str] = []
    v = str(request.get('obs_version') or OBS_VERSION)
    if v.split('.')[:2] != OBS_VERSION.split('.')[:2]:
        notes.append(f'request says OBS {v}; answered as OBS {OBS_VERSION}')
    code = resolve(reg, request['service_code'], notes)
    asked: dict[str, str] = {}
    for f, val in (request.get('facets') or {}).items():
        if f in reg.tax.facets and isinstance(val, str) and val in reg.tax.facets[f].values:
            asked[f] = val
        else:
            notes.append(f'ignored facet {f}: {val}')
    expand = request.get('expand')
    if expand is None:
        legacy = request.get('include_descendants')                     # 0.9.0's switch, still understood
        expand = 'nearby' if legacy is None else ('narrower' if legacy else 'exact')
    if expand not in EXPAND:
        notes.append(f'expand {expand!r} not known; used nearby')
        expand = 'nearby'
    means = reg.facets_for(code) if code else set()
    unsupported = sorted(f for f in asked if f in COMPARED and f not in means)
    price = request.get('price') or {}
    results = []
    for o in offerings if code else []:
        r = _match(reg, code, asked, unsupported, price, EXPAND[expand], o)
        if r and (r['fit'] == 'full' or request.get('include_uncertain', True)):
            results.append({**o, **r})
    results.sort(key=lambda x: (DISTANCE[x['relation']], x['fit'] != 'full', (x.get('price') or {}).get('amount', 0)))
    size = (request.get('page') or {}).get('size', 20)
    start = int((request.get('page') or {}).get('cursor') or 0)
    nxt = str(start + size) if start + size < len(results) else None
    return {'obs_version': OBS_VERSION, 'registry_release': reg.release, 'answered_as': code, 'expand': expand,
            'results': results[start:start + size], 'unsupported_facets': unsupported, 'notes': notes,
            'next_cursor': nxt, 'availability': 'not_included'}


def _match(reg: Registry, code: str, asked: dict[str, str], unsupported: list[str], price: dict[str, Any],
           allowed: tuple[str, ...], o: dict[str, Any]) -> Optional[dict[str, Any]]:
    oc = o.get('service_code')
    if (o.get('classification') or {}).get('status') != 'placed' or not oc:
        return None
    rel = relation(reg, code, oc)
    if rel not in allowed:
        return None
    notes: list[str] = []
    partial = False
    f = o.get('facets') or {}
    strict = rel in ('exact', 'narrower')
    for name, want in asked.items():
        if name in unsupported:
            continue
        if name in COMPARED and name not in reg.facets_for(oc):
            continue
        have = f.get(name, 'service' if name == 'line' else reg.default(name))
        if have == want:
            continue
        if have == reg.default(name) and name in COMPARED:
            notes.append(f'{name} not stated')
            partial = True
        elif strict:
            return None                     # the same service, but not the variant asked for
        else:
            notes.append(f'{name}: {have}, not {want}')
            partial = True
    if price:
        p = o.get('price')
        if 'line' not in asked and f.get('line', 'service') != 'service':
            return None                     # a price limit is one visit's price unless another line is asked
        if not p:
            notes.append('no price')
            partial = True
        elif p.get('currency') != price.get('currency'):
            return None
        elif p.get('basis') not in ('fixed', 'from', 'range', 'unstated'):
            return None
        elif 'max' in price:
            if p['amount'] > price['max']:
                return None
            if p['basis'] != price.get('basis', 'fixed'):
                notes.append(f"a {p['basis']} price: {p['amount']} is the lowest, not the price")
                partial = True
    if rel not in ('exact', 'narrower'):
        notes.append(f'{rel}: {reg.tax.terms[reg.key(oc)].label} ({oc}), not {reg.tax.terms[reg.key(code)].label} ({code})')
    if o.get('provider_extension'):
        notes.append(f"provider extension {o['provider_extension']['code']} under {oc}")
    fit = 'partial' if partial else 'full'
    legacy = {'exact': 'exact', 'narrower': 'descendant'}.get(rel, 'related') if fit == 'full' or rel not in ('exact', 'narrower') else 'uncertain'
    return {'relation': rel, 'fit': fit, 'match_status': legacy, 'match_notes': notes}
