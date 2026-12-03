"""Verify the files used for the private handoff and identify the binary and assets each tour used."""
from pathlib import Path
import hashlib
import json
import re
from PIL import Image

project = Path(__file__).resolve().parents[1]
review = project / 'review'
contracts = json.loads((review / 'contracts.json').read_text())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

for side in ('before', 'after'):
    audit = review / side
    root = project / 'work/roots' / side
    assert sha(root / 'worlds/mm8/models/mm8_wolf.glb') == contracts['cooked'][side]
    lines = [f"Private staged model SHA-256 {contracts['cooked'][side]}"]
    for world, count in [('mm8', '198 descriptors on 61 models'), ('xeen', '342 descriptors on 95 models')]:
        assert count + ', 0 refused' in (audit / f'validate-{world}.log').read_text()
        lines.append(f'{world} validated {count}, 0 refused')
    for case in ('mm6_mm7_mm8_actor_models_build_every_binding', 'mm8_wolf_actor_models_keep_native_sizes_and_roles'):
        log = (audit / f'{case}.log').read_text()
        assert f'[PASS] {case}' in log and 'passed=1 failed=0' in log
        lines.append(f'{case} passed')
    assert '0 differ, 0 stale' in (audit / 'xeen-check.txt').read_text()
    for sub in ('mm8', 'xeen', 'mm8/shadow-1', 'mm8/shadow-3'):
        folder = review / 'game' / side / sub
        stage = (folder / 'engine.log').read_text()
        launch = (folder / 'launch.log').read_text()
        run = Path(re.search(r'^Isolated run: (.+)$', launch, re.M)[1]); record = json.loads((run / 'run.json').read_text())
        assert record['status'] == 'completed' and record['exit_code'] == 0 and Path(record['request']['assets']) == root
        frames = re.findall(r'Menu tour: saved screenshot: (.*\.png)', stage)
        assert len(frames) == len(set(frames)) == (10 if 'shadow' in sub else 8)
        assert 'Lua failed' not in stage and 'time set' not in stage
        if sub == 'xeen' or 'shadow' in sub:
            counts = re.findall(r'actor_ai_frames=(\d+)', stage[stage.index('Menu tour: 1 '):]); assert counts and all(int(v)>0 for v in counts)
        for frame in frames:
            f = Path(frame); assert f.parent == folder and f.stat().st_mtime >= (folder / 'tour.yml').stat().st_mtime
            with Image.open(f) as im: assert im.size == (1600, 900); im.verify()
        lines.append(f"{sub} captured {len(frames)} engine PNGs, engine SHA-256 {record['binary_sha256']}")
    (audit / 'runtime-status.txt').write_text('\n'.join(lines)+'\n')

viewer = json.loads((review / 'viewer-check.json').read_text())
assert viewer['ready'] == 'true' and viewer['switched'] == 48 and not viewer['failed'] and not viewer['consoleErrors']
assert len(list((review/'matched').glob('*.png'))) == 28
assert (review/'before/shadow.json').read_bytes() == (review/'after/shadow.json').read_bytes()
assert sha(project/'export/mm8_wolf.glb') == contracts['after']
for world in ('mm8', 'xeen'):
    name = f'{world}-actors.yml'; assert (project/'integration'/name).read_bytes() == (project/'work/before_rework'/name).read_bytes()
print('Two staged models, four unchanged actor rows, 72 native PNGs, 28 matched viewer frames and 48 viewer switches verified.')
