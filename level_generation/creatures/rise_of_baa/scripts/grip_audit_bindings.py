#!/usr/bin/env python3
"""Grip audit: list the bindings draft's descriptors with their rob_ model, skin and attachments (model, node)."""
import sys
from pathlib import Path

import yaml

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'bindings_draft.yml'
docs = yaml.safe_load(path.read_text())
rows = docs if isinstance(docs, list) else docs.get('actors', docs)
for row in rows:
    if not isinstance(row, dict):
        continue
    att = row.get('attachments') or []
    sa = '; '.join(f"{a.get('model')}@{a.get('node')}" for a in att)
    print(f"{row.get('descriptor')!s:32s} {row.get('model')!s:45s} {row.get('skin')!s:18s} {sa}")
