"""Review viewer (review/viewer/): the shared three.js review page (kr_unicorn_claude's index.html and review.js), one
model per tier, optional attachments on named nodes, clip durations read from the GLB (after the winged priest's).
Usage: make_viewer.py <revision> <title> <header text> <id>=<glb>[@<attachment glb>:<node>[,<glb>:<node>]] ..."""
import hashlib
import os
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SRC = HERE.parent / 'kr_unicorn_claude/review/viewer'
OUT = HERE / 'review/viewer'
LOOPS = ('Standing', 'Walking', 'Walk2', 'Running', 'Jog', 'Sprint')


def atomic_write(path, data):
    path = Path(path)
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    if isinstance(data, str):
        tmp.write_text(data)
    else:
        tmp.write_bytes(data)
    os.replace(tmp, path)


def clips_of(path):
    raw = path.read_bytes()
    n = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + n])
    out = {}
    for a in doc['animations']:
        dur = max(doc['accessors'][s['input']]['max'][0] for s in a['samplers'])
        out[a['name']] = {'label': a['name'], 'duration': dur, 'anchors': [],
                          'provenance': 'base clip (unchanged body; new parts keyed per clip)',
                          'mode': 'loop' if a['name'] in LOOPS else 'once'}
    return out


rev, title, header = sys.argv[1:4]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'feedback').mkdir(exist_ok=True)
if not (OUT / 'feedback/user_feedback.json').exists():
    atomic_write(OUT / 'feedback/user_feedback.json', '{"findings": []}')
html = (SRC / 'index.html').read_text()
html = html.replace('<title>Kore Unicorn</title>', f'<title>{title}</title>')
html = html.replace('<header><h1>Kore · Unicorn</h1></header>', f'<header><h1>{title}</h1><p>{header}</p></header>')
atomic_write(OUT / 'index.html', html)
atomic_write(OUT / 'review.js', (SRC / 'review.js').read_text())
models, clips = [], None
for arg in sys.argv[4:]:
    mid, rest = arg.split('=', 1)
    glb, _, atts = rest.partition('@')
    name = f'{mid}.glb'
    atomic_write(OUT / name, Path(glb).read_bytes())
    sha = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
    entry = {'id': mid, 'label': mid, 'url': f'{name}?v={sha[:12]}', 'sha256': sha, 'revision': rev}
    if atts:
        entry['attachments'] = []
        for att in atts.split(','):
            path, node = att.rsplit(':', 1)
            an = Path(path).name
            atomic_write(OUT / an, Path(path).read_bytes())
            asha = hashlib.sha256((OUT / an).read_bytes()).hexdigest()
            entry['attachments'].append({'url': f'{an}?v={asha[:12]}', 'node': node})
    models.append(entry)
    clips = clips or clips_of(OUT / name)
manifest = {'revision': rev, 'creature': title, 'default_model': models[0]['id'], 'default_clip': 'Standing',
            'model': models[0]['url'], 'model_sha256': models[0]['sha256'], 'models': models, 'clips': clips,
            'focuses': {'body': [0, 1.6, 0, 6.4], 'head': [0, 1.5, 0.85, 1.5], 'arms': [0, 1.15, 0, 1.6],
                        'skirt': [-0.92, 1.9, -0.2, 1.6],   # the right wing's membrane where the dark squares were
                        'wings': [0, 1.6, -0.2, 2.6], 'robe': [0, 0.6, 0, 1.4], 'feet': [0, 0.12, 0, 1.0]},
            'issues': [], 'feedback': 'feedback/user_feedback.json'}
atomic_write(OUT / 'manifest.json', json.dumps(manifest, indent=1))
print('VIEWER', OUT, [m['id'] for m in models], list(clips))
