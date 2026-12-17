"""Confirm the approved coif geometry, unchanged clips and the v8 animation checks."""
from pathlib import Path
import json
import sys
import numpy as np

from glb import Glb


def attributes(model, mesh):
    rows = []
    for prim in model.doc['meshes'][mesh]['primitives']:
        indices = model.accessor(prim['indices']).reshape(-1, 3)
        rows.append(np.concatenate([model.accessor(prim['attributes'][key])[indices]
                                    for key in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')], axis=2))
    return np.concatenate(rows)


def channels(model):
    result = {}
    for anim in model.doc['animations']:
        for channel in anim['channels']:
            target = channel['target']
            sampler = anim['samplers'][channel['sampler']]
            key = anim['name'], model.doc['nodes'][target['node']]['name'], target['path']
            keys = model.accessor(sampler['input']).ravel()
            assert np.all(np.diff(keys) > 0), key
            assert key not in result, key
            result[key] = (keys.tobytes(), model.accessor(sampler['output']).tobytes(),
                           sampler.get('interpolation', 'LINEAR'))
    return result


def main(body, checks):
    before = Glb(body.parent / 'rob_soldier_v6.glb')
    packed = Glb(body.parent / 'rob_soldier_v7.glb')
    edited = Glb(body)
    for key in ['skins', 'nodes']:
        assert before.doc[key] == packed.doc[key] == edited.doc[key]
    for key in ['meshes', 'materials', 'textures', 'images']:
        assert packed.doc[key] == edited.doc[key], key
    assert len(edited.doc['meshes']) == 8
    for level in range(8):
        original = attributes(before, level)
        assert np.array_equal(original, attributes(packed, level))
        assert np.array_equal(original, attributes(edited, level))
        print(edited.doc['meshes'][level]['name'], len(original), 'faces matched v6')
    original = channels(before)
    assert original == channels(packed)
    final = channels(edited)
    assert final.keys() == original.keys()
    for (clip, bone, path), values in final.items():
        if original[clip, bone, path] == values:
            continue
        assert path == 'rotation'
        if clip != 'AttackThrust':
            assert bone.startswith(('Bip01 R Index', 'Bip01 R Middle', 'Bip01 R Ring', 'Bip01 R Pinky'))
    print('Animation key times strictly increasing. Outside AttackThrust only right fingers change.')
    arms = json.loads((checks / 'arms.json').read_text())['clips']['AttackThrust']
    for side in ['L', 'R']:
        assert arms[side]['hand_in_body_cm'] == 0
        assert arms[side]['forearm_in_body_cm'] == 0
    assert 'PASS lock frames failing 0/28' in (checks / 'locked.log').read_text()
    assert 'TOUCH PASS' in (checks / 'free.log').read_text()
    for tag in ['spear', 'glaive']:
        assert 'GRIPAUDIT PASS' in (checks / (tag + '.log')).read_text()
    print('No hand or forearm contacts with the body in AttackThrust. Hand checks passed.')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

