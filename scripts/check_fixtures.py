"""Run the reference reader on OBS's fixtures and compare with what each expects.

    uv run python scripts/check_fixtures.py

Exit 0 when every line reads as its `expect` says. A line with `known_issue` is a misread kept on
purpose; when its issue is fixed the check fails until `expect` is updated to its `should`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obs_paths import OBS, VOCAB, voc as v  # noqa: E402

TAX = v.load(VOCAB)


def reading(line: dict) -> dict:  # type: ignore[type-arg]
    c = v.classify_line(line['text'], line.get('heading'), price_type=line.get('price_type'), tax=TAX)
    key = c.price_key(TAX)
    return {'services': list(c.services), 'line': c.line, 'visit': c.visit, 'audience': c.audience,
            'extent': c.extent, 'length': c.length, 'area': c.area, 'basis': c.basis, 'via': c.via,
            'price_group': '|'.join(key) if key else None}


def main() -> int:
    failed = 0
    for path in sorted((OBS / 'fixtures').glob('*.yaml')):
        data = yaml.safe_load(path.read_text())
        for line in data['lines']:
            got = reading(line)
            wrong = {k: (want, got[k]) for k, want in line['expect'].items() if got[k] != want}
            mark = f" ({line['known_issue']})" if line.get('known_issue') else ''
            if wrong:
                failed += 1
                print(f"FAIL {path.name} {line['n']} {line['text']}{mark}: " +
                      ', '.join(f'{k} expected {w!r}, got {g!r}' for k, (w, g) in wrong.items()))
            else:
                print(f"ok   {path.name} {line['n']} {line['text']}{mark}")
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
