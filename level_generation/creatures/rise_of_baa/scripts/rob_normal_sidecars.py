#!/usr/bin/env python3
"""Proposed cook sidecars for the engine-installed Rise of Baa models (rob_POLISH, 2026-12-11; coordinator decision:
the normal-map settings the worlds/*/models creatures get from their class). Writes <out>/<name>.cook.yml for every
assets_source/engine/models/rob_*.glb with normal maps; an existing sidecar beside the source keeps its keys (rob_bat's
back_faces).
Writes only into <out>; putting the files beside the sources is a separate, approved step.
Usage: rob_normal_sidecars.py <out dir>"""
import json
import struct
import sys
from pathlib import Path

import yaml

ROOT = Path('/home/pjasicek/github/OpenYAMM')
MODELS = ROOT / 'assets_source/engine/models'
HEADER = ('# Rise of Baa, engine-installed: the normal maps cook as the worlds/*/models creatures\' do (full size on\n'
          '# desktop, weak relief lifted; tools/cook/model_textures.yml), rob_POLISH 2026-12-11.\n')
KEYS = 'normal_scale: {desktop: 1, android: 0.5}\nnormal_relief: {target: 0.25, max: 3}\n'

def has_normal_maps(glb):
    raw = glb.read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
    return any('normalTexture' in m for m in doc.get('materials', []))


out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for glb in sorted(MODELS.glob('rob_*.glb')):
    existing = glb.with_suffix('.cook.yml')
    if not has_normal_maps(glb):
        print(existing.name, 'skipped: no normal maps')
        continue
    text = ''
    if existing.exists():
        text = existing.read_text()
        data = yaml.safe_load(text) or {}
        if 'normal_scale' in data or 'normal_relief' in data or 'normal_strength' in data:
            raise SystemExit(f'{existing}: already sets normal keys, merge by hand')
        text = text.rstrip('\n') + '\n'
    (out / existing.name).write_text(text + HEADER + KEYS)
    print(existing.name, 'kept keys' if text else 'new')
