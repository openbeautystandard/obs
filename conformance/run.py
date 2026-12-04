"""OBS conformance: self-tests for an implementation, by level, with a machine-readable report.

    uv run --with jsonschema python conformance/run.py [--level 4] [--offerings FILE] [--impl MODULE:FUNCTION]
                                                           [--name NAME] [--report FILE]

Without --offerings the offerings are read from fixtures/menus/ by the reference reader; without --impl
the search is the reference implementation's. An implementation passes a level when every test of that
level and the ones below passes. A pass is a self-test, not a certification. Exit 0 only on a pass.

Levels (spec 13): 1 identification, 2 structured services, 3 evidence and pricing, 4 agent interoperability
(the MCP binding is tested with level 4 when the implementation claims it, --mcp).
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import importlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Optional

import yaml

HERE = Path(__file__).resolve().parent
OBS = HERE.parent
ROOT = OBS.parent
sys.path[:0] = [str(OBS / 'reference'), str(OBS / 'scripts')]
import codes as codes_mod  # noqa: E402
import obs_reference as ref  # noqa: E402

COMPARED = ref.COMPARED


class Report:
    def __init__(self) -> None:
        self.tests: list[dict[str, Any]] = []
        self.warnings: list[str] = []

    def add(self, level: int, test: str, ok: bool, detail: str = '') -> None:
        self.tests.append({'level': level, 'id': test, 'passed': bool(ok), **({'detail': detail} if detail else {})})

    def passed(self, level: int) -> bool:
        return all(t['passed'] for t in self.tests if t['level'] <= level)


def validator(name: str) -> Any:
    from jsonschema import Draft202012Validator, FormatChecker
    from referencing import Registry, Resource
    docs = {p.name: json.loads(p.read_text()) for p in (OBS / 'schema').glob('*.schema.json')}
    reg = Registry().with_resources(
        [(d['$id'], Resource.from_contents(d)) for d in docs.values()] + [(n, Resource.from_contents(d)) for n, d in docs.items()])
    return Draft202012Validator(docs[f'{name}.schema.json'], registry=reg, format_checker=FormatChecker())


def reference_offerings(reg: ref.Registry) -> list[dict[str, Any]]:
    out = []
    for path in sorted((HERE / 'fixtures' / 'menus').glob('*.yaml')):
        m = yaml.safe_load(path.read_text())
        out += ref.offerings_from_menu(reg, m['provider_id'], m['lines'], m['source_url'], m['observed_at'])
    return out


# ---- Level 1-3: checks on one set of offerings; each returns the failing test ids ----

def offering_failures(reg: ref.Registry, offerings: list[dict[str, Any]], warn: list[str]) -> dict[str, list[str]]:
    fails: dict[str, list[str]] = {}
    schema = validator('offering')

    def fail(test: str, why: str) -> None:
        fails.setdefault(test, []).append(why)
    seen_ext: dict[tuple[str, str, str], str] = {}
    for o in offerings:
        oid = f"{o.get('provider_id')}/{o.get('offering_id')}"
        for e in schema.iter_errors(o):
            fail('L2-schema', f'{oid}: {e.message}')
        code = o.get('service_code')
        for c in ([code] if code else []) + list(o.get('also_codes') or []):
            if not reg.key(c):
                fail('L1-code-active', f'{oid}: {c} is not an active code')
        if code and o.get('concept_uri') and o['concept_uri'] != ref.URI + code:
            fail('L1-concept-uri', f"{oid}: {o['concept_uri']} is not {ref.URI + code}")
        facets = o.get('facets') or {}
        if code and reg.key(code):
            for f in COMPARED:
                if f in facets and f not in reg.facets_for(code):
                    warn.append(f'{oid}: {f} stated for {code}, which has no {f} facet (spec 6, SHOULD)')
        ext = o.get('provider_extension')
        if ext:
            if not code or not reg.key(code):
                fail('L2-extension-base', f'{oid}: an extension needs a placed, active service_code')
            k = (ext.get('namespace', ''), code or '', ext.get('code', ''))
            if k in seen_ext and seen_ext[k] != o.get('offering_id'):
                fail('L2-extension-unique', f'{oid}: {k} already used by {seen_ext[k]}')
            seen_ext.setdefault(k, o.get('offering_id'))
        status = (o.get('classification') or {}).get('status')
        if status in ('unclassified', 'out_of_scope') and (code or o.get('price_group')):
            fail('L3-abstain', f'{oid}: {status} but has a code or a price group')
        price = o.get('price')
        if price:
            want = ref.price_group(reg, o)
            if o.get('price_group') != want:
                fail('L3-price-group', f"{oid}: price_group {o.get('price_group')!r}, the rule gives {want!r}")
        if not o.get('evidence'):
            fail('L3-evidence', f'{oid}: no evidence')
        for f_, v_ in facets.items():
            if f_ in reg.tax.facets and v_ not in reg.tax.facets[f_].values:
                warn.append(f'{oid}: {f_}: {v_} is not a known value; readers will ignore it')
        for ev in o.get('evidence') or []:
            if ev.get('scope') == 'professional' and not ev.get('professional_id'):
                fail('L3-evidence', f'{oid}: a professional-scope claim names no professional')
    return fails


def level_tests(r: Report, reg: ref.Registry, offerings: list[dict[str, Any]], level: int) -> None:
    # Registry
    bad = codes_mod.problems(codes_mod.load())
    r.add(1, 'L1-registry', not bad, '; '.join(bad[:5]))
    neg = yaml.safe_load((HERE / 'fixtures' / 'negative.yaml').read_text())
    for case in neg['registry']:
        with tempfile.TemporaryDirectory() as tmp:
            released = Path(tmp)
            if 'released' in case:
                (released / '1.0.0.yaml').write_text(yaml.safe_dump({'codes': case['released']}))
                rows = copy.deepcopy(codes_mod.load()['codes'])
                if 'change' in case:
                    rows = [dict(x, key=case['change']['key']) if x['code'] == case['change']['code'] else x for x in rows]
                if 'drop' in case:
                    rows = [x for x in rows if x['code'] != case['drop']]
            else:
                rows = case['rows']
            got = codes_mod.problems({'codes': rows, 'modules': codes_mod.load().get('modules')}, released)
        r.add(1, f"L1-rejects-{case['id']}", any(case['rejects'] in g for g in got), '' if got else 'not rejected')
    # The implementation's offerings
    fails = offering_failures(reg, offerings, r.warnings)
    for test, lvl in (('L1-code-active', 1), ('L1-concept-uri', 1), ('L2-schema', 2), ('L2-extension-base', 2),
                      ('L2-extension-unique', 2), ('L3-abstain', 3), ('L3-price-group', 3), ('L3-evidence', 3)):
        if lvl <= level:
            r.add(lvl, test, test not in fails, '; '.join(fails.get(test, [])[:3]))
    # Each check rejects what it should (negative offerings, built on a good one)
    base = next(o for o in reference_offerings(reg) if o['offering_id'] == 'j1')
    for case in neg['offerings']:
        lvl = int(case['rejects'][1])
        if lvl > level:
            continue
        bad_set = [copy.deepcopy(base)]
        if case.get('duplicate_extension'):
            a = dict(base, provider_extension={'namespace': 'https://juniper-row.example/obs', 'code': '01', 'label': 'One'})
            b = dict(base, offering_id='j1b', provider_extension={'namespace': 'https://juniper-row.example/obs', 'code': '01', 'label': 'Two'})
            bad_set = [a, b]
        else:
            bad_set[0].update(copy.deepcopy(case['patch']))
        got = offering_failures(reg, bad_set, [])
        r.add(lvl, f"{case['rejects']}-rejects-{case['id']}", case['rejects'] in got, '' if case['rejects'] in got else f'failed only {sorted(got)}')


# ---- A reader (optional): readings agree with the classification fixtures, whatever the method ----

def reader_tests(r: Report, read: Callable[..., dict[str, Any]]) -> None:
    cases = yaml.safe_load((HERE / 'fixtures' / 'classification.yaml').read_text())['cases']
    for case in cases:
        # the business's kind only where a case gives one, so a reader taking (text, heading) still runs (spec 8)
        got = read(case['text'], case.get('heading'), case['kind']) if case.get('kind') else read(
            case['text'], case.get('heading'))
        want = case['expect']
        bad = []
        if sorted(got.get('codes') or []) != sorted(want.get('codes') or []):
            bad.append(f"codes {got.get('codes')} (expected {want.get('codes')})")
        for f, v in (want.get('facets') or {}).items():
            said = (got.get('facets') or {}).get(f, 'unstated')     # a facet left out is unstated (Core 6)
            if said != v:
                bad.append(f"{f} {said!r} (expected {v!r})")
        r.add(2, f"R-{case['id']}", not bad, '; '.join(bad))


def reference_reader(reg: ref.Registry) -> Callable[..., dict[str, Any]]:
    def read(text: str, heading: Any, kind: Optional[str] = None) -> dict[str, Any]:
        o = ref.offerings_from_menu(reg, 'x', [{'id': 1, 'text': text, 'heading': heading}], 'https://x.example', '2026-11-30',
                                    kind=kind)[0]
        return {'codes': [o['service_code']] if o.get('service_code') else list(o.get('also_codes') or []), 'facets': o['facets']}
    return read


# ---- Level 4: the search contract ----

REF_REG: Any = None


def search_tests(r: Report, search: Callable[[dict[str, Any], list[dict[str, Any]]], dict[str, Any]],
                 offerings: list[dict[str, Any]], mcp: bool, reference: bool = True) -> None:
    req_v, resp_v = validator('search-request'), validator('search-response')
    cases = yaml.safe_load((HERE / 'fixtures' / 'search.yaml').read_text())['cases']
    for case in cases:
        tid = f"L4-search-{case['id']}"
        if 'error' not in case:
            errs = [e.message for e in req_v.iter_errors(case['request'])]
            if errs:
                r.add(4, tid, False, 'request fails the schema: ' + errs[0])
                continue
        if case.get('retired') and not reference:
            r.add(4, tid, True, 'skipped: needs the reference registry')
            continue
        if case.get('retired'):
            REF_REG.deprecated.update(case['retired'])
        resp = search(copy.deepcopy(case['request']), copy.deepcopy(offerings))
        for c_ in case.get('retired') or {}:
            REF_REG.deprecated.pop(c_, None)
        errs = [e.message for e in resp_v.iter_errors(resp)]
        if errs:
            r.add(4, tid, False, 'response fails the schema: ' + errs[0])
            continue
        if 'error' in case:
            got = (resp.get('error') or {}).get('code')
            r.add(4, tid, got == case['error'], f"error {got!r}, expected {case['error']!r}")
            continue
        want = case.get('expect') or {}
        got = {x['offering_id']: (x.get('relation', '') + '/' + x.get('fit', '') if '/' in str(next(iter(want.values()), '')) else x.get('relation'))
               for x in resp.get('results') or []}
        missing = [n for n in case.get('notes') or [] if not any(n in x for x in resp.get('notes') or [])]
        ok = got == want and sorted(resp.get('unsupported_facets') or []) == sorted(case.get('unsupported_facets') or []) and not missing
        r.add(4, tid, ok, '' if ok else f'got {got}, expected {want}' + (f'; notes missing {missing}' if missing else ''))
    if mcp:
        from jsonschema import Draft202012Validator
        tools = {t['name']: t for t in json.loads((OBS / 'schema' / 'mcp-tools.json').read_text())['tools']}
        ok = all(n in tools for n in ('obs_search_services', 'obs_capabilities'))
        for t in tools.values():
            Draft202012Validator.check_schema(t['inputSchema'])
            Draft202012Validator.check_schema(t['outputSchema'])
        sample = search(copy.deepcopy(cases[0]['request']), copy.deepcopy(offerings))
        errs = list(Draft202012Validator(tools['obs_search_services']['outputSchema']).iter_errors(sample))
        r.add(4, 'L4-mcp-binding', ok and not errs, errs[0].message if errs else '')


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument('--level', type=int, default=4, choices=[1, 2, 3, 4])
    p.add_argument('--offerings', help='a JSON list of offerings exported by the implementation')
    p.add_argument('--impl', help='module:function taking (request, offerings) and returning a response')
    p.add_argument('--mcp', action='store_true', help='also test the MCP binding (when the implementation claims it)')
    p.add_argument('--reader', help="module:function taking (text, heading[, kind]) and returning {codes, facets}; 'reference' for OBS's")
    p.add_argument('--name', default='OBS reference implementation')
    p.add_argument('--report', help='write the JSON report here')
    a = p.parse_args()
    reg = ref.Registry()
    global REF_REG
    REF_REG = reg
    offerings = json.loads(Path(a.offerings).read_text()) if a.offerings else reference_offerings(reg)
    if a.impl:
        mod, fn = a.impl.split(':')
        search = getattr(importlib.import_module(mod), fn)
    else:
        search = lambda req, offs: ref.search(reg, req, offs)  # noqa: E731
    r = Report()
    level_tests(r, reg, offerings, a.level)
    if a.reader:
        if a.reader == 'reference':
            read = reference_reader(reg)
        else:
            mod, fn = a.reader.split(':')
            read = getattr(importlib.import_module(mod), fn)
        reader_tests(r, read)
    if a.level >= 4:
        search_tests(r, search, offerings, a.mcp, reference=not a.impl)
    report = {'obs_version': ref.OBS_VERSION, 'registry_release': reg.release, 'profile': f'obs-0.9-l{a.level}',
              'implementation': a.name, 'tested_on': dt.date.today().isoformat(),
              'kind': 'self-test, not a certification', 'passed': r.passed(a.level),
              'counts': {'tests': len(r.tests), 'failed': sum(not t['passed'] for t in r.tests), 'warnings': len(r.warnings)},
              'tests': r.tests, 'warnings': r.warnings}
    if a.report:
        Path(a.report).write_text(json.dumps(report, indent=1))
    for t in r.tests:
        print(('ok   ' if t['passed'] else 'FAIL ') + t['id'] + (f"  {t['detail']}" if not t['passed'] and t.get('detail') else ''))
    for w in r.warnings:
        print('warn ' + w)
    print(f"{report['profile']}: {'PASS' if report['passed'] else 'FAIL'} ({report['counts']['tests']} tests, "
          f"{report['counts']['failed']} failed, {len(r.warnings)} warnings)")
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
