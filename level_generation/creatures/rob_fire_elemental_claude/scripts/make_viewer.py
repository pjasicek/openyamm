"""Review viewer (review/viewer/): the shared three.js review page (kr_unicorn_claude's index.html and review.js), one
model per tier (variant-resolved copies, viewer_variant.py), clip durations read from the GLB. Copied from
rob_winged_priest_claude and adapted.
Usage: make_viewer.py <revision> <id>=<glb>[@<attachment glb>] ..."""
import hashlib
import os
import json
import struct
import sys
from pathlib import Path

def atomic_write(path, data):
    """Temp file beside the target, then os.replace: the review page never reads a half-written file."""
    path = Path(path)
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    if isinstance(data, str):
        tmp.write_text(data)
    else:
        tmp.write_bytes(data)
    os.replace(tmp, path)


HERE = Path(__file__).resolve().parents[1]
SRC = HERE.parent / 'kr_unicorn_claude/review/viewer'
OUT = HERE / 'review/viewer'
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'feedback').mkdir(exist_ok=True)
html = (SRC / 'index.html').read_text()
html = html.replace('<title>Kore Unicorn</title>', '<title>Rise of Baa · fire elemental (N inside MM6 flames)</title>')
html = html.replace('<header><h1>Kore · Unicorn</h1></header>',
                    '<header><h1>Rise of Baa · fire elemental</h1><p>New body (Meshy Smart Topology of L1 master A, '
                    'three retextures as variants) inside the installed MM6 fire elemental (mm6_fie1): its flame cage, '
                    'fringe, fx, bones and clips. Emissive hair and cracks; engine bloom not shown.</p></header>')
atomic_write(OUT / 'index.html', html)
atomic_write(OUT / 'review.js', (SRC / 'review.js').read_text())


LABELS = {'a': 'Smoldering Elemental (808) · rob_a · installed', 'b': 'Flame Elemental (809) · rob_b · installed',
          'c': 'Energy Elemental (810) · rob_c · installed',
          'a_body': 'A without flames (review only)', 'b_body': 'B without flames (review only)',
          'c_body': 'C without flames (review only)'}


def clips_of(path):
    raw = path.read_bytes()
    n = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + n])
    out = {}
    for a in doc['animations']:
        dur = max(doc['accessors'][s['input']]['max'][0] for s in a['samplers'])
        loop = a['name'] in ('Standing', 'Walking', 'Running', 'Jog')
        out[a['name']] = {'label': a['name'], 'duration': dur, 'anchors': [],
                          'provenance': 'base mm6_fie1 clip (rotations unchanged)', 'mode': 'loop' if loop else 'once'}
    return out


models, clips = [], None
for arg in sys.argv[2:]:
    mid, rest = arg.split('=', 1)
    glb, _, att = rest.partition('@')
    name = f'rob_{mid}.glb'
    atomic_write(OUT / name, Path(glb).read_bytes())
    sha = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
    entry = {'id': f'rob_{mid}', 'label': LABELS.get(mid, mid), 'url': f'{name}?v={sha[:12]}', 'sha256': sha,
             'revision': sys.argv[1]}
    if att:
        an = Path(att).name
        atomic_write(OUT / an, Path(att).read_bytes())
        asha = hashlib.sha256((OUT / an).read_bytes()).hexdigest()
        entry['attachments'] = [{'url': f'{an}?v={asha[:12]}', 'node': 'Socket_Back'}]
    models.append(entry)
    clips = clips or clips_of(OUT / name)
manifest = {'revision': sys.argv[1], 'creature': 'Rise of Baa fire elemental', 'default_model': models[0]['id'],
            'default_clip': 'Standing', 'model': models[0]['url'], 'model_sha256': models[0]['sha256'],
            'models': models, 'clips': clips,
            'focuses': {'body': [0, 1.3, 0, 5.8], 'head': [0, 1.78, 0.03, 1.4], 'arms': [0, 1.5, 0, 2.8],
                        'shoulders': [0, 1.7, 0, 2.4], 'skirt': [0, 1.2, 0, 2.0], 'feet': [0, 0.45, 0, 1.8]},
            'issues': [], 'feedback': 'feedback/user_feedback.json'}
atomic_write(OUT / 'manifest.json', json.dumps(manifest, indent=1))     # last: names only complete GLBs
print('VIEWER', OUT, [m['id'] for m in models], list(clips))
