#!/usr/bin/env python3
"""Write review/viewer/manifest.json for the Wolf Raider (after rob_horned_demon_claude make_viewer_manifest.py): the
runtime GLB and the scimitar prop on the 'Sword' socket, both copied into review/viewer/, clip durations from the GLB.
Usage: make_viewer_manifest.py <revision> <body glb> <scimitar glb>"""
import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
VIEWER = HERE / 'review' / 'viewer'
MODES = {'Standing': 'loop', 'Walking': 'loop', 'Running': 'loop', 'Dead': 'loop', 'Fidget': 'once'}
WOLF = {'Standing': 'MM9 WOLF stand', 'Walking': 'MM9 WOLF walk', 'Running': 'MM9 WOLF run',
        'Fidget': 'MM9 WOLF fidget', 'Hit': 'MM9 WOLF wince', 'AttackMelee': 'MM9 WOLF Hattack2, bite 0.414 s',
        'Death': 'MM9 WOLF die', 'Dead': 'MM9 WOLF die end pose'}
RIDER = ('rider solved per frame (scripts/rider_clips_solve.py): left hand on the saddle horn by IK, legs kept off the '
         'flank, trunk damped against the mount')
# three.js space (Y up, +Z forward); [x, y, z, distance]
FOCUSES = {'body': [0, 1.85, 0, 7.5], 'head': [0.006, 3.25, -0.3, 1.1], 'arms': [-0.75, 2.55, -0.3, 2.6],
           'shoulders': [0.26, 2.26, 0.16, 1.0], 'skirt': [0, 1.75, 1.35, 1.6], 'feet': [0, 1.5, -0.3, 2.6]}


def durations(path):
    data = path.read_bytes()
    doc = json.loads(data[20:20 + struct.unpack_from('<I', data, 12)[0]])
    return {a['name']: max(doc['accessors'][s['input']]['max'][0] for s in a['samplers'])
            for a in doc.get('animations', [])}


def copy(src, name):
    dst = VIEWER / name
    shutil.copyfile(src, dst)
    sha = hashlib.sha256(dst.read_bytes()).hexdigest()
    return dst, sha


def main():
    rev, body, prop = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    VIEWER.mkdir(parents=True, exist_ok=True)
    dst, sha = copy(body, 'wr_a.glb')
    _, psha = copy(prop, 'scimitar.glb')
    clips = durations(dst)
    model = {'id': 'wr_a', 'label': 'Wolf Raider (one tier: charcoal wolf, grey-olive rider)', 'revision': rev,
             'url': f'wr_a.glb?v={sha[:12]}', 'sha256': sha,
             'attachments': [{'node': 'Sword', 'url': f'scimitar.glb?v={psha[:12]}'}]}
    manifest = {'revision': rev, 'model': 'wr_a.glb', 'default_clip': 'Standing', 'default_model': 'wr_a',
                'feedback': 'feedback/user_feedback.json', 'models': [model], 'focuses': FOCUSES,
                'clips': {n: {'label': f'{n} ({WOLF.get(n, "")})', 'duration': d, 'mode': MODES.get(n, 'once'),
                              'provenance': f'wolf: {WOLF.get(n, "")}; {RIDER}.',
                              'anchors': [{'time': 0, 'label': n, 'phase': 'Start',
                                           'source_images': ['../../../rise_of_baa/native/xm1075/standing_views.png']}]}
                          for n, d in clips.items()}}
    (VIEWER / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    print('MANIFEST', rev, {k: round(v, 3) for k, v in clips.items()})


if __name__ == '__main__':
    main()
