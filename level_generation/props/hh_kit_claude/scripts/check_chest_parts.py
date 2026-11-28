#!/usr/bin/env python3
"""Measure the assembled chests' shared colour atlases and verify both endpoints of each rigid clip."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
SHARED = REPO/'level_generation/creatures/claude_shared'
sys.path[:0] = [str(SHARED), str(SHARED/'floor')]
from glb_pose import Glb, Model
from texture_quality import raster_union


def check(model_names):
    charts = defaultdict(list)
    materials = defaultdict(set)
    motions = {}
    for i, name in enumerate(model_names):
        glb = Glb(REPO/'assets_source/worlds/hesper/models'/(name+'.glb'))
        model = Model(glb)
        doc = glb.json
        if i:
            rest = model.world({})
            assert set(model.clips) >= {'open', 'close'}, name
            poses = {}
            for clip in ('open', 'close'):
                times = model.clip_times(clip)
                assert times[0] == 0 and times[-1] > 0, (name, clip, times)
                poses[clip] = [model.world(model.sample(clip, times[-1]*t)) for t in (0, .25, .5, .75, 1)]
            np.testing.assert_allclose(poses['open'][0], rest, atol=1e-5, err_msg=name)
            np.testing.assert_allclose(poses['close'][::-1], poses['open'], atol=1e-5, err_msg=name)
            assert not np.allclose(poses['open'][0], poses['open'][-1], atol=.001), name
            motions[name] = {clip: round(float(model.clip_times(clip)[-1]), 3) for clip in poses}
        else:
            assert not model.clips, name
        for node in doc['nodes']:
            if 'mesh' not in node:
                continue
            for prim in doc['meshes'][node['mesh']]['primitives']:
                material = doc['materials'][prim['material']]
                base = material.get('pbrMetallicRoughness', {}).get('baseColorTexture')
                if not base:
                    continue
                image = doc['images'][doc['textures'][base['index']]['source']]
                view = doc['bufferViews'][image['bufferView']]
                start = view.get('byteOffset', 0)
                image_key = sha256(glb.bin[start:start+view['byteLength']]).hexdigest()
                uv = glb.accessor(prim['attributes']['TEXCOORD_0'])
                indices = glb.accessor(prim['indices']).astype(np.intp).reshape(-1, 3)
                charts[image_key].append(uv[indices])
                materials[image_key].add(material['name'])
    assert charts
    result = []
    for key, buckets in charts.items():
        coverage = float(raster_union(np.concatenate(buckets)).mean())
        assert coverage >= .65, (sorted(materials[key]), coverage)
        result.append({'materials': sorted(materials[key]), 'occupied_pct': round(100*coverage, 1)})
    return {'combined_lod0_atlases': result, 'clip_seconds': motions}


if __name__ == '__main__':
    print(json.dumps({
        'Spoils Cage': check(['hh_spoils_cage', 'hh_spoils_cage_left', 'hh_spoils_cage_right']),
        'Breach Cache': check(['hh_breach_cache', 'hh_breach_cache_lid']),
    }, indent=2))
