"""Record the completed Meshy jobs and enforce the fitted pair's LOD, density, light and hinge requirements."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT.parents[1] / 'creatures/claude_shared/floor'))
from glb_pose import Glb, Model

name = 'hh_breach_cache'
history = json.loads((KIT / 'meshy/creature_3d_progress.json').read_text())['meshy']['jobs']
jobs = {key: {field: job[field] for field in ('task_id', 'status', 'consumed_credits')}
        for key, job in history.items() if key.startswith(name+'_') and key.endswith('_v1')}
assert len(jobs) == 4 and all(job['status'] == 'SUCCEEDED' for job in jobs.values())
receipt = {'generation': jobs, 'credits': sum(job['consumed_credits'] for job in jobs.values()),
           'front_gltf': [0,0,1], 'rear_hinge_gltf_m': [0,.59,-.4518345181942991], 'open_degrees_x': -93,
           'body_binding_height_units': 47.25, 'parts': {}}
for part in (name, name + '_lid'):
    path = KIT / 'export' / (part + '.glb')
    glb = Glb(path)
    doc = glb.json
    material, = doc['materials']
    model = Model(glb)
    master = json.loads((KIT / 'work' / name / part / 'quality.json').read_text())[0]['materials'][0]
    assert (master['atlas_pct'] >= 65 and abs(master['atlas_pct'] - master['uv_sum_pct']) < .3 and
            master['stretch_p90'] <= 1.5 and master['spread'] <= 1.3 and master['fragment_surface_pct'] <= 3), master
    prim, = doc['meshes'][0]['primitives']
    verts = glb.accessor(prim['attributes']['POSITION'])
    lods = [0] + doc['meshes'][0]['extras']['openyamm_lods']
    counts = [sum(doc['accessors'][p['indices']]['count'] // 3 for p in doc['meshes'][i]['primitives']) for i in lods]
    assert len(counts) == 4 and all(a > b for a, b in zip(counts, counts[1:]))
    bound = np.round(np.ptp(verts, axis=0).astype(float), 5)
    record = {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'lod_triangles': counts,
              'closed_dimensions_gltf_xyz_m': bound.tolist(), 'median_texels_per_m': round(master['density_p50'] / max(bound)),
              'surface': master}
    if part == name:
        assert not model.clips and 'emissiveTexture' in material
    else:
        assert set(model.clips) == {'open', 'close'} and 'emissiveTexture' not in material
        t = model.clip_times('open')
        np.testing.assert_allclose(t, model.clip_times('close'), atol=1e-7)
        opening = np.stack([model.world(model.sample('open', time))[0] for time in t])
        closing = np.stack([model.world(model.sample('close', time))[0] for time in t])
        pivot = np.r_[receipt['rear_hinge_gltf_m'], 1]
        drift = np.abs(opening @ pivot - pivot).max()
        np.testing.assert_allclose(opening, closing[::-1], atol=1e-6)
        np.testing.assert_allclose(opening[0], np.eye(4), atol=1e-6)
        assert drift < 1e-6
        record['motion'] = {'seconds_each': round(float(t[-1]), 2), 'keys_per_channel': len(t),
                            'max_hinge_drift_m': float(drift)}
    receipt['parts'][part] = record

target = KIT / 'review/hh_breach_cache_production.json'
target.write_text(json.dumps(receipt, indent=2) + '\n')
print('Production receipt:', target)
