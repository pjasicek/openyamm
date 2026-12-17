#!/usr/bin/env python3
"""Write review/viewer/manifest.json for the bear viewer GLB (copied into review/viewer/; after the spider lane's
make_viewer_manifest.py). Writes the manifest to a temporary file and renames it (atomic rebuild).

Usage: make_viewer_manifest.py <revision> <id>=<label>=<glb> [...]
Clip durations come from each GLB's animation samplers (max input time).
"""
import hashlib
import json
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
VIEWER = HERE / 'review' / 'viewer'
MODES = {'Standing': 'loop', 'Walking': 'loop', 'Running': 'loop', 'Dead': 'loop'}
PROVENANCE = ('Own quadruped rig (quadruped playbook) with custom weights; every clip procedural (scripts/anim_bear.py): '
              'paws planted by IK on footholds, floor rules every frame.')
SOURCES = {'Standing': 'breathing, 3 s', 'Fidget': 'sniffs the air, looks aside',
           'Walking': 'four-beat lateral-sequence amble, 0.671 m a cycle',
           'Running': 'bounding rotary gallop, 1.054 m a cycle', 'AttackMelee': 'rise, right-paw swipe, impact 0.45 s',
           'Hit': 'flinch back, head up and aside', 'Death': 'rears, falls onto its left side',
           'Dead': 'Death end pose'}


def clip_durations(path):
    data = path.read_bytes()
    doc = json.loads(data[20:20 + struct.unpack_from('<I', data, 12)[0]])
    out = {}
    for anim in doc.get('animations', []):
        out[anim['name']] = max(doc['accessors'][s['input']]['max'][0] for s in anim['samplers'])
    return out


def main():
    revision = sys.argv[1]
    models, clips = [], None
    for spec in sys.argv[2:]:
        mid, label, glb = spec.split('=', 2)
        src, dst = Path(glb), VIEWER / f'{mid}.glb'
        if src.resolve() != dst.resolve():
            tmp = dst.with_suffix('.glb.tmp')
            shutil.copyfile(src, tmp)
            os.replace(tmp, dst)
        sha = hashlib.sha256(dst.read_bytes()).hexdigest()
        models.append({'id': mid, 'label': label, 'revision': revision, 'url': f'{mid}.glb?v={sha[:12]}',
                       'sha256': sha})
        if clips is None:
            clips = clip_durations(dst)
    manifest = {'revision': revision, 'model': models[0]['url'].split('?')[0], 'default_clip': 'Standing',
                'default_model': models[0]['id'], 'feedback': 'feedback/user_feedback.json', 'models': models,
                'clips': {name: {'label': f'{name} ({SOURCES.get(name, "")})', 'duration': d,
                                 'mode': MODES.get(name, 'once'), 'provenance': PROVENANCE,
                                 'anchors': [{'time': 0, 'label': name, 'phase': 'Start',
                                              'source_images': ['../../references_hd/00_three_quarter.png']}]}
                          for name, d in clips.items()}}
    tmp = VIEWER / 'manifest.json.tmp'
    tmp.write_text(json.dumps(manifest, indent=2))
    os.replace(tmp, VIEWER / 'manifest.json')
    print('MANIFEST', {k: round(v, 4) for k, v in clips.items()})


if __name__ == '__main__':
    main()
