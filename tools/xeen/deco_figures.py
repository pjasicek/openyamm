#!/usr/bin/env python3
"""Figure decorations whose words name another figure (D-201, D4 p10: "A mermaid of grey stone ... 'Mirabeth, who
waited.'" was drawn as MM7's horned dwarf, 7dec54, whose decoration_data hint says only "statue").

For every Xeen map with an installed .odm/.blv and an L4 project, each placement of a figure decoration (the rows of
deco_figures.yml) is read from the L4 sources: outdoors a sketch.yml `structures` entry (its `title`, `effects` and
`else_effects`, and any sketch `events` whose `source` is it), indoors an objects.yml `decorations` entry (its `title`)
and the wiring.yml events whose `source` names it (`title`, `text`, effects). Player-visible strings only: titles,
texts, status lines and the string literals of `lua` effects; `notes` are never read. A quest `hook` effect is not
followed (its text lives in the quest files).

`figure.mismatch` (error): a word of the table's `lexicon` (mermaid, woman, she, elf, dragon ...) in that text which
the model's own word list does not hold, unless deco_figures.yml `kept` lists the site with a reason (the word names
something else: X8's rhymes speak of the Clerics of Yak). Fix by giving the site a figure that fits, or text that fits the figure; a
new model only as D-201 did.

  python3 tools/xeen/deco_figures.py                  # every map; exit 1 on an error
  python3 tools/xeen/deco_figures.py --maps d4 dd12   # some maps (project keys)
  python3 tools/xeen/deco_figures.py --sketch <file>  # one sketch or objects file (with its wiring.yml beside it)
  python3 tools/xeen/deco_figures.py --self-test
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BRIEFS = ROOT / 'devdocs' / 'xeen' / 'briefs'
MAPS = ROOT / 'assets_dev' / 'worlds' / 'xeen' / 'maps'
TABLE = Path(__file__).with_suffix('.yml')
TEXT_KEYS = ('title', 'text', 'status', 'question', 'message', 'answer', 'prompt')
LUA_STRING = re.compile(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'')


def strings(node) -> list[str]:
    """Player-visible strings under an effects tree (notes left out)."""
    out = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == 'notes':
                continue
            if key == 'lua' and isinstance(value, str):
                out += [a or b for a, b in LUA_STRING.findall(value)]
            elif key in TEXT_KEYS and isinstance(value, str):
                out.append(value)
            else:
                out += strings(value)
    elif isinstance(node, list):
        for item in node:
            out += strings(item)
    return out


def sources_of(event: dict) -> list[str]:
    source = event.get('source')
    return source if isinstance(source, list) else [source] if source else []


def event_text(event: dict) -> list[str]:
    return strings({k: v for k, v in event.items() if k in TEXT_KEYS or k in ('effects', 'else_effects')})


def placements(path: Path, figures: dict) -> list[tuple[str, str, str]]:
    """(id, decoration, player-visible text) of each figure placement in a sketch.yml or objects.yml."""
    doc = yaml.safe_load(path.read_text()) or {}
    events = list(doc.get('events') or [])
    wiring = path.parent / 'wiring.yml'
    outdoor = 'structures' in doc
    if not outdoor and wiring.exists():
        events += (yaml.safe_load(wiring.read_text()) or {}).get('events') or []
    entries = doc.get('structures') if outdoor else doc.get('decorations')
    out = []
    for entry in entries or []:
        if not isinstance(entry, dict) or entry.get('decoration') not in figures:
            continue
        text = strings({k: v for k, v in entry.items() if k in TEXT_KEYS or k in ('effects', 'else_effects')})
        for event in events:
            if isinstance(event, dict) and entry.get('id') in sources_of(event):
                text += event_text(event)
        out.append((entry.get('id', '?'), entry['decoration'], ' / '.join(text)))
    return out


def mismatches(decoration: str, text: str, table: dict) -> list[str]:
    allowed = {w.lower() for w in table['figures'][decoration]}
    found = {w.lower() for w in re.findall(r"[A-Za-z]+", text)}
    return sorted(w for w in table['lexicon'] if w in found and w not in allowed)


def check_file(path: Path, table: dict, label: str) -> tuple[int, int]:
    errors = sites = 0
    kept = {(k['map'], k['id']): k['reason'] for k in table.get('kept') or []}
    for pid, decoration, text in placements(path, table['figures']):
        sites += 1
        words = mismatches(decoration, text, table)
        if words and (label, pid) in kept:
            print(f'kept figure.mismatch {label} {pid}: {", ".join(words)} ({kept[(label, pid)]})')
        elif words:
            errors += 1
            print(f'error figure.mismatch {label} {pid}: {decoration} ({", ".join(table["figures"][decoration])}) '
                  f'is named {", ".join(words)}: "{text}"')
    return errors, sites


def project_files(key: str) -> list[Path]:
    l4 = BRIEFS / key / 'L4'
    return [p for p in (l4 / 'sketch.yml', l4 / 'objects.yml') if p.exists()]


def installed(key: str) -> bool:
    return any((MAPS / f'xeen_{key}.{ext}').exists() for ext in ('odm', 'blv'))


def self_test(table: dict) -> int:
    text = "Mirabeth's statue / A mermaid of grey stone, looking at the water. The plaque: 'Mirabeth, who waited.'"
    assert mismatches('7dec54', text, table) == ['mermaid'], mismatches('7dec54', text, table)
    assert mismatches('xeen_statue_mermaid', text, table) == []
    assert mismatches('7dec55', 'Statue / The statue reads: I am saying this now for all to hear', table) == []
    assert strings({'lua': 'evt.SimpleMessage("She waits.")', 'notes': 'a mermaid'}) == ['She waits.']
    print('self-test ok')
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--maps', nargs='*', help='project keys (default: every installed map with an L4)')
    parser.add_argument('--sketch', type=Path, help='check one sketch.yml or objects.yml')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    table = yaml.safe_load(TABLE.read_text())
    if args.self_test:
        return self_test(table)
    if args.sketch:
        errors, sites = check_file(args.sketch, table, str(args.sketch))
    else:
        keys = args.maps or sorted(p.parent.parent.name for p in BRIEFS.glob('*/L4/project.yml'))
        errors = sites = 0
        for key in keys:
            if not installed(key):
                continue
            for path in project_files(key):
                e, s = check_file(path, table, key)
                errors += e; sites += s
    print(f'deco_figures: {sites} figure placements, {errors} figure.mismatch')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
