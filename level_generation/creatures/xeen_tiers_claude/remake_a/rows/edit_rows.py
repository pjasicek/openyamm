#!/usr/bin/env python3
"""Targeted text edits of assets_dev/worlds/xeen/source/monsters.yml (remake_a): each edit is an exact old -> new
replacement that must match once (or already be applied). Usage: edit_rows.py <edits.json>
edits.json: [["old text", "new text"], ...]"""
import json
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parents[5] / 'assets_dev/worlds/xeen/source/monsters.yml'
text = TARGET.read_text()
for old, new in json.load(open(sys.argv[1])):
    if text.count(old) == 1:
        text = text.replace(old, new)
    elif text.count(new) == 1:
        print('already applied:', new.splitlines()[0][:80])
    else:
        raise SystemExit(f'no single match for: {old[:120]!r}')
tmp = TARGET.with_name(TARGET.name + '.tmp')
tmp.write_text(text)
tmp.chmod(0o644)
tmp.replace(TARGET)
print('EDITED', TARGET)
