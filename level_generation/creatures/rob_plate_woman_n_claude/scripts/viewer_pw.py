"""Review viewer for the plate woman (after rob_witch_claude/scripts/viewer_wi.py): one LOD0-only GLB per tier, built
from that tier's runtime GLB before the sword split (work/pw<t>_floor_<tag>.glb), so the sword shows; then
review/viewer/manifest.json for the shared guard viewer (index.html, review.js copied from rob_witch_claude).
Usage (gltf venv python): viewer_pw.py <tag> <revision> [<stage>: floor (default) or an earlier work stage, e.g. fist]"""
import copy, hashlib, json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb  # noqa: E402
V = HERE / 'review/viewer'; V.mkdir(parents=True, exist_ok=True)
for f in ('index.html', 'review.js'):
    if not (V / f).exists():
        shutil.copy(HERE.parent / 'rob_witch_claude/review/viewer' / f, V / f)
(V / 'feedback').mkdir(exist_ok=True)
tag, rev = sys.argv[1], sys.argv[2]; stage = sys.argv[3] if len(sys.argv) > 3 else 'floor'
TIERS = {'a': 'Tier A (row 718 Veteran of Baa, xm1055: kettle helm, blond, curved sabre)',
         'b': 'Tier B (row 719 Zealot of Baa, xm1056: bareheaded, grey hair, blue scale, wavy sword)',
         'c': 'Tier C (row 723 Executioner of Baa, xm1057: closed helm, spiked pauldrons, straight sword)'}
SRC = {'Standing': 'EBORA stand x2', 'Walking': 'EBORA walk', 'Running': 'EBORA run (a real run)',
       'Fidget': 'EBORA fidget1', 'AttackMelee': 'humanoid set 1Hand SwordAttackR2, retargeted (retarget_sword.py)',
       'AttackRanged': 'the same swing', 'Hit': 'EBORA wince1', 'Death': 'EBORA die2 (legs solved)',
       'Dead': 'die2 end pose'}
models, first = [], None
for t, label in TIERS.items():
    src = HERE / f'work/pw{t}_{stage}_{tag}.glb'
    if not src.exists():
        print('SKIP', src.name); continue
    doc, binary = read_glb(src)
    first = first or doc
    for node in doc['nodes']:
        if 'mesh' in node and any(k in doc['meshes'][node['mesh']].get('name', '') for k in ('LOD', 'Shadow')):
            node.pop('mesh')
    out = V / f'pw_{t}_{tag}.glb'; write_glb(out, doc, bytes(binary))
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    models.append({'id': f'pw_{t}_{tag}', 'label': f'{label} · {tag}', 'url': f'{out.name}?v={h[:12]}', 'sha256': h,
                   'revision': rev})
    print('VIEWER', out.name)
clips = {}
for anim in first['animations']:
    n = anim['name']; d = 0.0
    for s in anim['samplers']:
        d = max(d, float(first['accessors'][s['input']]['max'][0]))
    clips[n] = {'label': n, 'duration': d, 'mode': 'loop' if n in ('Standing', 'Walking', 'Running', 'Dead') else 'once',
                'provenance': SRC.get(n, ''), 'anchors': []}
man = {'revision': rev, 'default_model': models[0]['id'], 'default_clip': 'Standing', 'models': models, 'clips': clips,
       'issues': [], 'feedback': 'feedback/user_feedback.json', 'model': models[0]['url'],
       'model_sha256': models[0]['sha256']}
(V / 'manifest.json').write_text(json.dumps(man, indent=1) + '\n'); print('MANIFEST', tag, len(models), list(clips))
