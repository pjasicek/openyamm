"""T2R repaint gate after far repair. Check clips against the base, geometry against the staged mesh.

The ordinary whole-file gates reject the intended changes to UVs, variant names, material slots and far
triangle counts. At LOD0/1 compare every indexed corner so vertex splits at UV seams are harmless.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

family = sys.argv[1]
lane = Path(__file__).resolve().parent
project = lane.parents[2] / f'rob_{family}_claude'
sys.path.insert(0, str(lane.parents[1] / 'scripts'))
sys.path.insert(0, str(project / 'scripts'))
import clips_unchanged  # noqa: E402
import tp  # noqa: E402
from glb import Glb  # noqa: E402

export = project / f'export/rob_{family}.glb'
base, = (project / 'base').glob('*.glb')
clips, skins, _ = clips_unchanged.signature(base)
assert clips_unchanged.signature(export)[:2] == (clips, skins), 'clips, skin joints or inverse binds differ'
original = Glb(tp.before_glb())
repaint = Glb(export)
doc = repaint.doc
assert doc['nodes'] == original.doc['nodes'], 'node list or transforms changed'
variants = doc['extensions']['KHR_materials_variants']['variants']
assert [v['name'] for v in variants] == [f'rob_{family}_{s}' for s in 'abc']
lods = [0] + doc['meshes'][0]['extras']['openyamm_lods']
assert len(lods) == 4
ramps = {}
counts = []
for level, index in enumerate(lods):
    prims = doc['meshes'][index]['primitives']
    staged = original.doc['meshes'][index]['primitives']
    assert len(prims) == len(staged)
    count = 0
    for pi, prim in enumerate(prims):
        indices = repaint.accessor(prim['indices'])
        count += len(indices) // 3
        if level < 2:
            before = staged[pi]
            old_indices = original.accessor(before['indices'])
            for tag, accessor in before['attributes'].items():
                if tag == 'TEXCOORD_0':
                    continue
                old = original.accessor(accessor)[old_indices]
                new = repaint.accessor(prim['attributes'][tag])[indices]
                assert np.array_equal(old, new), (level, pi, tag)
        mappings = prim['extensions']['KHR_materials_variants']['mappings']
        assert sorted(v for mp in mappings for v in mp['variants']) == [0, 1, 2]
        for mp in mappings:
            mat = doc['materials'][mp['material']]
            maps = tp.material_images(doc, mp['material'])
            assert set(maps) >= {'basecolor', 'metal_rough', 'normal', 'region_mask'}, (level, pi, maps)
            if family == 'bat':
                assert mat['doubleSided']
            for v in mp['variants']:
                r = mat['extras']['openyamm_region_ramps']
                if level == 0:
                    ramps[pi, v] = r
                assert r == ramps[pi, v], (level, pi, v)
                if family == 'hydra':
                    assert r == ramps[0, v]
                if family == 'serpentfly':
                    assert len(r) == (1 if pi or v == 2 else 3)
    counts.append(count)
print(f'{family} {counts}: {len(clips)} clips, skins, LOD0/1 triangle attributes except UVs unchanged. '
      'All tiers mapped and ramps consistent across LODs.', flush=True)

# The wing and body raster caches have independent layouts. detail_ratio.py expects a one-based face index.
for config in project.glob('texpass*.json'):
    wing = config.name == 'texpass_wing.json'
    if not wing and config.name != 'texpass.json':
        continue
    layout = Path(json.loads(config.read_text())['layout']).stem
    raster = project / 'work' / f'raster2048_{layout}.npz'
    with tempfile.TemporaryDirectory() as tmp:
        coverage = Path(tmp) / 'coverage.npz'
        np.savez(coverage, fid=np.load(raster)['tri_id'] + 1)
        for tier in ('a' if family == 'hydra' else 'ac'):
            paint = 'w' + tier if wing else tier
            prefix = project / 'textures' / f'rob_{paint}'
            job = json.loads(Path(f'{prefix}_compose.json').read_text())['job']
            raw = project / job / 'texture_urls_0_base_color.png'
            print(f'Paint {paint} against {job}', flush=True)
            subprocess.run([sys.executable, lane.parents[1] / 'scripts/detail_ratio.py', raw,
                            f'{prefix}_final_basecolor.png', coverage], check=True)
