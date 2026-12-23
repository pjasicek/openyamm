#!/usr/bin/env python3
"""step.py <source.glb> <level 1|2|3> <L3_1000: a choice of rd.py, or a step name in steps.json> <out.glb> [config]: rebuilds one far level (colour, own textures, shadow) of a finished GLB with other budgets; all other levels stay byte for byte."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; P = H.parents[1]; L = P.parent / 'lod_repair_claude'; PY = str(L / 'venv/bin/python'); src, level, name, out = sys.argv[1:5]; W = P / 'work/reduce/steps' / name; W.mkdir(parents=True, exist_ok=True)
pick = P / f'work/reduce/rd/{name}.json'; conf = H / (sys.argv[5] if len(sys.argv) > 5 else 'm170.json'); os.environ.update({'PICK': f'{conf}:{pick}'} if pick.exists() else {'BUDGET': json.dumps(json.loads((H / 'steps.json').read_text())[name])}); os.environ.update(TMPDIR=str(P / 'work/tmp'), LOD_CURVATURE_WEIGHT='0', OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2'); node = json.loads(conf.read_text())['node']; size = 512
log = open(W / 'log.txt', 'w')
def run(*c):
    r = subprocess.run([PY, *map(str, c)], stdout=log, stderr=subprocess.STDOUT); log.flush()
    if r.returncode: print((W / 'log.txt').read_text()[-2500:]); sys.exit(1)
if level == '1':      # LOD0's atlas and vertices; then the project's own lining repair (skirt, hem, floor and claws from LOD0, linings turned over)
    run(H / 'build_rd.py', src, node, W / 'built.glb', '1:0.4'); run(P / 'scripts/lining_fit.py', W / 'built.glb'); os.replace(W / 'built.glb', out); print(name, (W / 'log.txt').read_text().splitlines()[-1]); sys.exit()
run(H / ('build_rd.py' if pick.exists() else 'build_far_r.py'), src, node, W / 'built.glb', f'{level}:0.05'); run(H / 'unwrap_far_r.py', W / 'built.glb', node, W, f'{level}:{size}'); run(L / 'scripts/transfer_textures.py', W / 'built.glb', node, W); run(L / 'scripts/apply_bake.py', W / 'built.glb', node, W, out, level)
print(name, [x for x in (W / 'log.txt').read_text().splitlines() if x.startswith(('BUILT', 'BAKED'))][-1][-70:])
