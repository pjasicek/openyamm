"""Repair the intact pod and the burst husk at their respective visible poses, then restore the full actor."""
import json
import os
from pathlib import Path
import subprocess
import sys

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
REPAIR = REPO / 'level_generation/creatures/lod_repair_claude'
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import read_glb, write_glb


def repair_pose(source, output, hide, pose):
    doc, binary = read_glb(source)
    i, node = next((i, n) for i, n in enumerate(doc['nodes']) if n['name'] == hide)
    rig = next(n for n in doc['nodes'] if i in n.get('children', []))
    children = rig['children'][:]
    rig['children'].remove(i)
    skin = node.pop('skin')
    # The standard distance audit renders Standing. Make the requested pose first for Blender's mesh and rig tracks.
    order = [a['name'] for a in doc['animations']]
    animations = {a['name']: a for a in doc['animations']}
    if pose != 'Standing':
        animations['Standing']['name'], animations[pose]['name'] = pose, 'Standing'
    doc['animations'] = [animations[pose]] + [a for n, a in animations.items() if n != pose]
    stem = 'hh_brood_heart_' + pose.lower()
    staged = source.parent / (stem + '.glb')
    write_glb(staged, doc, binary)
    run = 'hesper_hive'
    env = {**os.environ, 'LOD_REPAIR_RUN': run, 'LOD_RENDER_CULL': '1', 'LOD_REPAIR_PYTHON': sys.executable}
    # The intact pod's thin roots passed the native outline gate at the 35% curvature-weighted level.
    ladder = ['--ladder', 'c0.35/0.20,c0.40/0.25,c0.45/0.30'] if pose == 'Standing' else []
    subprocess.run([sys.executable, REPAIR/'scripts/repair.py', '--world', 'hesper', '--source', staged, *ladder, stem],
                   env=env, check=True)
    work = REPAIR/'work'/run/stem
    result = json.loads((work/'result.json').read_text())
    if not result['accepted']:
        raise RuntimeError(f'{pose} failed the far LOD gate: {work}')
    repaired = work / (result['chosen'] + '.glb')
    subprocess.run([sys.executable, REPAIR/'scripts/verify_far_only.py', staged, repaired], check=True)
    doc, binary = read_glb(repaired)
    doc['nodes'][i]['skin'] = skin
    next(n for n in doc['nodes'] if n['name'] == rig['name'])['children'] = children
    animations = {a['name']: a for a in doc['animations']}
    if pose != 'Standing':
        animations['Standing']['name'], animations[pose]['name'] = pose, 'Standing'
    restored = {a['name']: a for a in animations.values()}
    doc['animations'] = [restored[n] for n in order]
    write_glb(output, doc, binary)


if __name__ == '__main__':
    source, output = map(Path, sys.argv[1:])
    intermediate = source.with_name('heart_repaired.glb')
    repair_pose(source, intermediate, 'HuskMesh', 'Standing')
    repair_pose(intermediate, output, 'PodMesh', 'Dead')
