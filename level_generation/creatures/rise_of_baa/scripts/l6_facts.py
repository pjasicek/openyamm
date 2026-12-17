#!/usr/bin/env python3
"""Lane L6: the report numbers of a wave-1 R family's export: triangles per colour LOD, the body layout's texture
quality line (atlas, stretch, fragments), value ratios against Maestro (review/value_<t>.json), Meshy credits
(creature_3d_progress.json), gate log tails. Writes review/facts.json and prints it.
Usage: l6_facts.py <family>"""
import json
import re
import struct
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]
f = sys.argv[1]
P = C / f'rob_{f}_claude'
raw = (P / 'export' / f'rob_{f}.glb').read_bytes()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
tris = {}
for m in doc['meshes']:
    if 'Shadow' in m['name']:
        continue
    t = sum(doc['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
    tris[m['name']] = t
G = P / 'review' / 'gates' / 'final'
texq_lines = (G / 'texq.log').read_text().splitlines() if (G / 'texq.log').exists() else []
texq = texq_lines[0] if texq_lines else ''
mt = re.search(r'atlas ([\d.]+)%.*islands (\d+) \(fragments ([\d.]+)% .*stretch p90 ([\d.]+)', texq)
# the 1K head set (a second LOD0 primitive, <Mesh>Head_<T>): its first texture-quality line
head_line = next((x for x in texq_lines if re.search(r' \S+Head_[A-C] \d+px', x)), '')
mh = re.search(r'Head_[A-C] (\d+)px: atlas ([\d.]+)%.*islands (\d+) \(fragments ([\d.]+)% .*stretch p90 ([\d.]+)',
               head_line)
mb = re.search(r' (\d+)px:', texq)
values = {}
for v in sorted((P / 'review').glob('value_*.json')):
    d = json.loads(v.read_text())
    values[v.stem[-1]] = d.get('mean_ratio', d.get('ratio'))
credits = 0
jobs = []
head_jobs = []
prog = P / 'creature_3d_progress.json'
if prog.exists():
    text = prog.read_text()
    jobs = sorted(set(re.findall(r'retexture_body_[a-c]_v\d+', text)))
    head_jobs = sorted(set(re.findall(r'retexture_head_[a-c]_v\d+', text)))
    credits = 10 * (len(jobs) + len(head_jobs))
facts = {'triangles': tris, 'atlas_pct': mt and float(mt.group(1)), 'islands': mt and int(mt.group(2)),
         'fragments_pct': mt and float(mt.group(3)), 'stretch_p90': mt and float(mt.group(4)),
         'value_ratio_maestro_over_ours': values, 'meshy_jobs': jobs, 'credits': credits}
if mh:
    facts.update(body_px=mb and int(mb.group(1)), head_px=int(mh.group(1)), head_atlas_pct=float(mh.group(2)),
                 head_islands=int(mh.group(3)), head_fragments_pct=float(mh.group(4)),
                 head_stretch_p90=float(mh.group(5)), meshy_head_jobs=head_jobs)
for name in ('winding', 'lod_check', 'vs_base', 'check_viewer'):
    p = G / (name + ('.txt' if name == 'vs_base' else '.log'))
    if p.exists():
        lines = [x for x in p.read_text().splitlines() if x.strip()]
        facts[name] = lines[0] if name == 'vs_base' else lines[-1][:200]
(P / 'review' / 'facts.json').write_text(json.dumps(facts, indent=1) + '\n')
print(json.dumps(facts, indent=1))
