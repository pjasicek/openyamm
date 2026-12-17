#!/usr/bin/env python3
"""Dry run of the model cook's normal-map decisions for the installed Rise of Baa models (rob_POLISH, 2026-12-11).
For every assets_source/engine/models/rob_*.glb, plan_model() of tools/cook_models.py (no cooker, nothing written)
gives each normal texture's cooked size per profile and each material's cooked normalTexture.scale.
With --sidecars <dir>, the plan reads <dir>/<name>.cook.yml instead of the sidecar beside the source (a scratch root
of links to the sources plus the proposed sidecars), so proposed sidecars are checked before they are put in place.
Usage: rob_normal_cook_check.py [--sidecars DIR] [--only GLOB] [--json OUT]"""
import argparse
import fnmatch
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path('/home/pjasicek/github/OpenYAMM')
sys.path.insert(0, str(ROOT / 'tools'))
import cook_models  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument('--sidecars', type=Path)
parser.add_argument('--only', default='rob_*.glb')
parser.add_argument('--json', type=Path)
args = parser.parse_args()

rules = cook_models.Rules(ROOT / 'tools/cook/model_textures.yml')
source_root = ROOT / 'assets_source'
models = sorted(p for p in (source_root / 'engine/models').glob('*.glb') if fnmatch.fnmatch(p.name, args.only))
scratch = None
if args.sidecars:
    scratch = tempfile.TemporaryDirectory(prefix='rob_cook_check_', dir='/tmp/claude-1000')
    root = Path(scratch.name)
    (root / 'engine/models').mkdir(parents=True)
    for p in models:
        (root / 'engine/models' / p.name).symlink_to(p)
        side = args.sidecars / (p.stem + '.cook.yml')
        if side.exists():
            (root / 'engine/models' / side.name).symlink_to(side.resolve())
    source_root = root
    models = [root / 'engine/models' / p.name for p in models]

report = {}
for path in models:
    plan = cook_models.plan_model(rules, source_root, path, ['desktop', 'android'])
    doc = plan['document']
    normals = [t for t in plan['textures'] if t['role'] == 'normal']
    scales = sorted({round(m['normalTexture'].get('scale', 1.0), 3) for m in doc.get('materials', [])
                     if 'normalTexture' in m})
    rows = [dict(name=t['name'], source=list(t['size']), desktop=t['decisions']['desktop'][1],
                 android=t['decisions']['android'][1]) for t in normals]
    report[path.name] = dict(normals=rows, scales=scales)
    sizes = ', '.join(f"{r['name'][:22]} {r['source'][0]}->{r['desktop']}/{r['android']}" for r in rows)
    print(f"{path.name:<36} scale {scales}  {sizes}")
if args.json:
    args.json.write_text(json.dumps(report, indent=1))
if scratch:
    scratch.cleanup()
