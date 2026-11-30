"""OBS Codes: the registry of permanent numeric codes (vocabulary/codes.yaml).

    uv run python scripts/codes.py check            # rules, and every released code unchanged
    uv run python scripts/codes.py assign [--yes]   # give the next free code to concepts that have none

Top-level codes belong to modules (`modules:` in the registry): OBS Core 01-07, the official extension OBS
Aesthetics 08-19, and ranges reserved for OBS Wellness (20-29), future industry categories (30-89) and
special-purpose use (90-99). An active top-level code must sit in a module that isn't reserved-only, and a
new top-level code is never assigned automatically: a new category is a registry decision. A row may also be
`reserved` (a label, no key) to hold one specific code.

A code is two ASCII digits per level, dot-separated, a string never a number: 01 (Hair), 01.04 (Hair
color), 01.04.06 (Balayage). 00 is reserved at every level. The registry is append-only: a code, once in
the file, is never changed, reused or removed; a retired concept keeps its row with `status: deprecated`
and its `replaced_by`. `assign` gives a new concept the next number under its parent that no row (active
or deprecated) has ever used; it never reads alphabetical order or a list index.

Released registries are frozen copies in codes/released/<release>.yaml; `check` fails if the current
registry changes or drops any code in any of them (run in CI).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obs_paths import OBS, VOCAB  # noqa: E402

REGISTRY = VOCAB / 'codes.yaml'
RELEASED = OBS / 'codes' / 'released'
SEGMENT = re.compile(r'^(0[1-9]|[1-9][0-9])$')
HEADER = """# OBS Codes: one permanent numeric code per service concept (category, service, technique), beside its
# key in services.yaml. Append-only: never edit or delete a row; retire one with status: deprecated and
# replaced_by. New rows come from `uv run python scripts/codes.py assign`. Rules and checks:
# scripts/codes.py, spec/obs-core-0.9.md section 3.
"""


def tree() -> list[tuple[str, str | None]]:
    """(key, parent key) for every concept, in the file's order."""
    out: list[tuple[str, str | None]] = []

    def walk(rows: list[dict[str, Any]], parent: str | None) -> None:
        for r in rows:
            out.append((r['key'], parent))
            walk(r.get('children') or [], r['key'])
    walk(yaml.safe_load((VOCAB / 'services.yaml').read_text()), None)
    return out


def load(path: Path = REGISTRY) -> dict[str, Any]:
    if not path.exists():
        return {'registry': 'obs-codes', 'status': 'proposed', 'codes': []}
    return yaml.safe_load(path.read_text())


def valid_code(code: Any) -> bool:
    return isinstance(code, str) and 1 <= len(code.split('.')) <= 3 and all(SEGMENT.match(s) for s in code.split('.'))


def module_of(code: str, modules: list[dict[str, Any]]) -> dict[str, Any] | None:
    top = int(code.split('.')[0])
    for m in modules:
        lo, hi = (int(x) for x in m['top'].split('-'))
        if lo <= top <= hi:
            return m
    return None


def problems(reg: dict[str, Any], released: Path = RELEASED) -> list[str]:
    out: list[str] = []
    modules = reg.get('modules') or []
    rows = reg['codes']
    concepts = dict(tree())
    by_code: dict[str, dict[str, Any]] = {}
    by_key: dict[str, list[str]] = {}
    for r in rows:
        c, k = r.get('code'), r.get('key')
        if not valid_code(c):
            out.append(f'{c!r}: not two digits per level (01-99, 00 reserved), one to three levels, as a string')
            continue
        if c in by_code:
            out.append(f'{c}: used twice')
        by_code[c] = r
        if r.get('status', 'active') == 'active':
            by_key.setdefault(k, []).append(c)
            m = module_of(c, modules) if modules else {'status': 'core'}
            if not m:
                out.append(f'{c}: in no module range')
            elif m['status'] == 'reserved':
                out.append(f"{c}: active in {m['title']}, which is reserved")
            if k not in concepts:
                out.append(f'{c}: active code for {k}, which is not in services.yaml')
        elif r.get('status') == 'reserved':
            if r.get('key') or not r.get('label'):
                out.append(f'{c}: a reserved code has a label and no key')
            if len(c.split('.')) != 1:
                out.append(f'{c}: only categories are reserved')
        elif r.get('status') != 'deprecated':
            out.append(f'{c}: status must be active, deprecated or reserved')
        for rep in r.get('replaced_by') or []:
            if not valid_code(rep):
                out.append(f'{c}: replaced_by {rep!r} is not a code')
    for k, parent in concepts.items():
        codes = by_key.get(k, [])
        if len(codes) != 1:
            out.append(f'{k}: has {len(codes)} active codes, needs exactly 1')
            continue
        # the code was assigned under its parent's code; a concept moved later keeps its code (spec 3)
        if parent and by_key.get(parent) and not codes[0].startswith(by_key[parent][0] + '.'):
            out.append(f'{k}: code {codes[0]} is not under its parent {parent} ({by_key[parent][0]}): moved? record it, never renumber')
    for path in sorted(released.glob('*.yaml')) if released.exists() else []:
        for old in yaml.safe_load(path.read_text())['codes']:
            now = by_code.get(old['code'])
            if not now:
                out.append(f"{old['code']} ({old['key']}): released in {path.stem}, missing now")
            elif now.get('key') != old.get('key') and now.get('status') != 'deprecated' and old.get('status') != 'reserved':
                out.append(f"{old['code']}: was {old['key']} in {path.stem}, now {now['key']}: a code never changes meaning")
    return out


def assign(reg: dict[str, Any]) -> list[dict[str, Any]]:
    """Rows for concepts with no active code: the next number under the parent never used before."""
    rows = reg['codes']
    used = {r['code'] for r in rows}
    active = {r['key']: r['code'] for r in rows if r.get('status', 'active') == 'active'}
    new: list[dict[str, Any]] = []
    for key, parent in tree():
        if key in active:
            continue
        if parent is None:
            raise SystemExit(f'{key}: a new category needs a top-level code chosen by the registry (a module range), never an automatic one')
        prefix = active[parent] + '.'
        n = next((i for i in range(1, 100) if f'{prefix}{i:02d}' not in used), None)
        if n is None:
            raise SystemExit(f'{key}: no free code under {parent or "the root"}; propose an extension (spec 3)')
        code = f'{prefix}{n:02d}'
        used.add(code)
        active[key] = code
        new.append({'code': code, 'key': key, 'status': 'active'})
    return new


def write(reg: dict[str, Any]) -> None:
    body = yaml.safe_dump({k: v for k, v in reg.items() if k not in ('codes', 'modules')}, sort_keys=False)
    if reg.get('modules'):
        body += 'modules:\n' + ''.join(f"- {{name: {m['name']}, title: {m['title']}, top: '{m['top']}', status: {m['status']}}}\n"
                                       for m in reg['modules'])
    lines = ''.join(f"- {{code: '{r['code']}', " + (f"key: {r['key']}" if r.get('key') else f"label: {r['label']}") + f", status: {r.get('status', 'active')}"
                    + (f", replaced_by: {r['replaced_by']}" if r.get('replaced_by') else '') + '}\n'
                    for r in reg['codes'])
    REGISTRY.write_text(HEADER + body + 'codes:\n' + lines)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument('what', choices=['check', 'assign'])
    p.add_argument('--yes', action='store_true')
    a = p.parse_args()
    reg = load()
    if a.what == 'assign':
        new = assign(reg)
        for r in new:
            print(f"{r['code']:10} {r['key']}")
        print(f'{len(new)} new codes' + ('' if a.yes else ' (dry run: --yes writes them)'))
        if a.yes and new:
            reg['codes'] += new
            write(reg)
        return 0
    bad = problems(reg)
    print('\n'.join(bad) if bad else f"ok: {len(reg['codes'])} codes, every concept has one, none changed")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
