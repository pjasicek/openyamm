#!/usr/bin/env python3
"""Manifest for the 2026-12-02 re-audit viewer: the compare viewer's page showing the installed model on both sides,
for the models the bestiary does not photograph (peasants, pets). Shots: node sweep.mjs (beside this file)."""
import json
import pathlib
import sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'compare_viewer'))
import build as cv  # noqa: E402

STEMS = sys.argv[1:]
ROOT = '../../../../../'
entries = []
for world in ('mm6', 'mm7', 'mm8'):
    new = cv.bindings((cv.REPO / f'assets_dev/worlds/{world}/models/actors.yml').read_text())
    for model, binds in sorted(new.items()):
        stem = pathlib.Path(model).stem
        if stem not in STEMS or any(e['stem'] == stem for e in entries):
            continue
        url = ROOT + 'assets_source/' + model
        tiers = []
        for b in binds:
            side = {'skin': b['skin'], 'scale': b['scale'], 'yaw': b['yaw'],
                    'attachments': [{'url': ROOT + 'assets_source/' + a['model'], 'node': a['node']}
                                    for a in b['attachments']], 'clips': b['clips']}
            tiers.append({'descriptor': b['descriptor'], 'before': side, 'after': side})
        entries.append({'stem': stem, 'worlds': [world], 'name': binds[0]['descriptor'], 'before': url, 'after': url,
                        'notes': [], 'tiers': tiers, 'streams': ['other']})
(HERE / 'manifest.json').write_text(json.dumps({'models': entries}, indent=1))
print(len(entries), 'models')
