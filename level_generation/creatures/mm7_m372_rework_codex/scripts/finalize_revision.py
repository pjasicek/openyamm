"""Reapply the reviewed gown and wrist weights and the fitted ground-plane Jog curves."""
import argparse
import hashlib
from pathlib import Path

from common import Glb, P, np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=['record', 'apply'])
parser.add_argument('input', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
bank = P / 'export/revision1-fit.npz'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def primitives(model):
    return [pr for mesh in model.j['meshes'] for pr in mesh['primitives']]


def track_map(model, anim):
    result = {}
    for channel in anim['channels']:
        node = channel['target']['node']
        path = channel['target']['path']
        sampler = anim['samplers'][channel['sampler']]
        result[f'{node}_{path}'] = sampler
    return result


body = Glb(args.input)
if args.mode == 'record':
    final = Glb(args.output)
    assert final.j['nodes'] == body.j['nodes']
    assert [a['name'] for a in final.j['animations']] == [a['name'] for a in body.j['animations']]
    arrays = {}
    for i, (orig, fitted) in enumerate(zip(primitives(body), primitives(final), strict=True)):
        for name, old_accessor in orig['attributes'].items():
            values = final.acc(fitted['attributes'][name])
            if name in ('JOINTS_0', 'WEIGHTS_0'):
                arrays[f'{i}_{name}'] = values
            else:
                assert np.array_equal(body.acc(old_accessor), values), (i, name)
        assert np.array_equal(body.acc(orig['indices']), final.acc(fitted['indices']))
    for orig, fitted in zip(body.j['animations'], final.j['animations'], strict=True):
        tracks = track_map(body, orig)
        updated = track_map(final, fitted)
        assert tracks.keys() == updated.keys()
        for key, old in tracks.items():
            new = updated[key]
            assert old['interpolation'] == new['interpolation']
            assert np.array_equal(body.acc(old['input']), final.acc(new['input']))
            values = final.acc(new['output'])
            if not np.array_equal(body.acc(old['output']), values):
                assert orig['name'] == 'Jog'
                arrays['jog_'+key] = values
    np.savez_compressed(bank, source=digest(args.input), final=digest(args.output), **arrays)
else:
    with np.load(bank) as fit:
        assert digest(args.input) == str(fit['source'])
        for i, pr in enumerate(primitives(body)):
            for name, component in [('JOINTS_0', 5123), ('WEIGHTS_0', 5126)]:
                pr['attributes'][name] = body.add(fit[f'{i}_{name}'], component, 'VEC4', 34962)
        body.compact()
        jog = next(a for a in body.j['animations'] if a['name'] == 'Jog')
        for key, sampler in track_map(body, jog).items():
            if 'jog_'+key in fit:
                body.put(sampler['output'], fit['jog_'+key])
        body.save(args.output)
        assert digest(args.output) == str(fit['final']), (digest(args.output), str(fit['final']))
print(digest(args.output))
