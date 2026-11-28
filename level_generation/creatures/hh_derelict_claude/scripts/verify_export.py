"""Compare installed Derelict rigs to their accepted sources and verify their native animation bindings and LOD tables."""

import json
from pathlib import Path
import sys

import numpy as np
import yaml
from scipy.spatial.transform import Rotation, Slerp

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'hh_overseer_claude/scripts'))
from glb import Glb
from finish import mounted_barrel_rotations

MODELS = {
    'custodian': ('hes_custodian_lod0', 'hh_custodian_grafted', 'Custodian'),
    'drone': ('hes_drone', 'hh_drone_corrupt', 'HDR'),
    'sentinel': ('hes_sentinel_lod0', 'hh_sentinel_corrupt', 'Sentinel'),
}


def clips(model):
    return {
        anim['name']: max(float(model.accessor(s['input']).max()) for s in anim['samplers'])
        for anim in model.doc['animations']
    }


def sample_channels(model, animation, sample_times):
    sampled = {}
    for channel in animation['channels']:
        target = channel['target']
        name = model.doc['nodes'][target['node']]['name']
        path = target['path']
        sampler = animation['samplers'][channel['sampler']]
        interpolation = sampler.get('interpolation', 'LINEAR')
        if interpolation not in ('STEP', 'LINEAR'):
            raise ValueError(f'{name} uses an unsupported interpolation on {path}')
        times = model.accessor(sampler['input']).ravel()
        values = model.accessor(sampler['output']).astype(np.float64)
        if len(times) == 1 or interpolation == 'STEP':
            key = (np.searchsorted(times, sample_times, 'right') - 1).clip(0, len(times) - 1)
            sampled[name, path] = values[key]
            continue
        if path == 'rotation':
            interpolate = Slerp(times, Rotation.from_quat(values))
            sampled[name, path] = interpolate(sample_times.clip(times[0], times[-1])).as_quat()
            continue
        high = np.searchsorted(times, sample_times, 'right').clip(1, len(times) - 1)
        low = high - 1
        amount = np.clip((sample_times - times[low]) / (times[high] - times[low]), 0, 1)[:, None]
        sampled[name, path] = values[low] * (1 - amount) + values[high] * amount
    return sampled


def check_motion(source, target, durations, model):
    defaults = {'translation': [0, 0, 0], 'scale': [1, 1, 1], 'rotation': [0, 0, 0, 1]}
    targets = {a['name']: a for a in target.doc['animations']}
    nodes = {n['name']: n for n in target.doc['nodes'] if 'name' in n}
    reports = {}
    for clip in source.doc['animations']:
        name = clip['name']
        length = durations[name]
        grid = np.linspace(0, length, round(length * 24) + 1)
        expected = sample_channels(source, clip, grid)
        actual = sample_channels(target, targets[name], grid)
        worst = dict.fromkeys(defaults, 0.0)
        for (joint, path), values in expected.items():
            # Blender can fold a constant channel into the bone's bind transform.
            other = actual.get((joint, path))
            if other is None:
                other = np.broadcast_to(nodes[joint].get(path, defaults[path]), values.shape)
            if path == 'rotation':
                if model == 'sentinel' and joint == 'B_Barrel' and name in ('Death', 'Dead'):
                    values = mounted_barrel_rotations(nodes[joint]['rotation'], values)
                dot = np.abs((values * other).sum(axis=1)).clip(0, 1)
                delta = float(np.degrees(2 * np.arccos(dot)).max())
            else:
                delta = float(np.linalg.norm(values - other, axis=1).max())
            if delta > (1.0 if path == 'rotation' else 0.001):
                raise ValueError(f'{name}: {joint} {path} differs from its source pose by {delta:.5f}')
            worst[path] = max(worst[path], delta)
        reports[name] = {key: round(value, 6) for key, value in worst.items()}
    return reports


def rig(model):
    return {model.doc['nodes'][i]['name'] for skin in model.doc['skins'] for i in skin['joints']}


def triangles(model, index):
    return sum(
        model.doc['accessors'][p['indices']]['count'] // 3 for p in model.doc['meshes'][index]['primitives']
    )


def isolated_face_centres(model, mesh):
    corners = []
    for primitive in model.doc['meshes'][mesh]['primitives']:
        positions = model.accessor(primitive['attributes']['POSITION'])
        corners.append(positions[model.accessor(primitive['indices']).ravel()])
    points = np.concatenate(corners)
    tolerance = np.ptp(points, axis=0).max() * 1e-6
    coordinates, ids = np.unique(np.rint(points / tolerance).astype(np.int64), axis=0, return_inverse=True)
    faces = np.unique(np.sort(ids.reshape(-1, 3), axis=1), axis=0)
    counts = np.bincount(faces.ravel())
    return coordinates[faces[(counts[faces] == 1).all(axis=1)]].mean(axis=1) * tolerance


bindings = yaml.safe_load((P / 'binding.yml').read_text())['actors']
for key in sys.argv[1:] or MODELS:
    old, stem, node = MODELS[key]
    source = Glb(P / 'source' / (old + '.glb'))
    target = Glb(P / 'export' / (stem + '.glb'))
    expected = clips(source)
    actual = clips(target)
    if set(expected) != set(actual):
        raise ValueError((stem, 'clips', set(expected) ^ set(actual)))
    for clip, duration in expected.items():
        if abs(duration - actual[clip]) > 1 / 24 + 1e-5:
            raise ValueError((stem, clip, 'duration', duration, actual[clip]))
    missing = rig(source) - rig(target)
    if missing:
        raise ValueError((stem, 'missing source joints', missing))
    nodes = {n['name']: n for n in target.doc['nodes'] if 'name' in n}
    base = nodes[node]['mesh']
    original_mesh = next(n['mesh'] for n in source.doc['nodes'] if n.get('name') == node)
    original_faces = isolated_face_centres(source, original_mesh)
    exported_faces = isolated_face_centres(target, base)
    if len(exported_faces) != len(original_faces) or any(
        np.min(np.linalg.norm(original_faces - centre, axis=1)) > 0.00005 for centre in exported_faces
    ):
        raise ValueError(f'{stem} has an isolated triangle that differs from the accepted machine')
    extra = target.doc['meshes'][base]['extras']
    lods = [base] + extra['openyamm_lods']
    shadows = extra['openyamm_shadow_lods']
    counts = [triangles(target, i) for i in lods]
    if len(lods) != 4 or len(shadows) != 4 or any(a <= b for a, b in zip(counts, counts[1:])):
        raise ValueError((stem, 'LOD chain', counts, shadows))
    variants = {
        v['name']
        for v in target.doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])
    }
    descriptors = []
    for row in bindings:
        if Path(row['model']).stem != stem:
            continue
        descriptors.append(row['descriptor'])
        if row.get('skin') and row['skin'] not in variants:
            raise ValueError((stem, 'binding skin', row['skin'], variants))
        animation = row['animation']
        references = [*row['clips'].values(), *row.get('script_clips', {}).values()]
        references.extend(animation[key] for key in ('cast', 'run') if key in animation)
        if 'hold_clip' in animation.get('look', {}):
            references.append(animation['look']['hold_clip'])
        for clip in references:
            if clip not in actual:
                raise ValueError((stem, 'bound animation', clip))
        sockets = animation.get('sockets', {})
        for socket in sockets.values():
            if socket not in nodes:
                raise ValueError((stem, 'socket', socket))
        for event in animation.get('events', {}).values():
            uses = list(event.get('glow', []))
            if 'release' in event:
                uses.append(event['release'])
            if not set(uses) <= sockets.keys():
                raise ValueError((stem, 'unmapped effect socket', set(uses) - sockets.keys()))
    if not descriptors:
        raise ValueError(stem + ' has no native monster descriptor')
    result = {
        'model': stem,
        'descriptors': descriptors,
        'runtime_clips': actual,
        'source_clips': expected,
        'max_source_pose_error': check_motion(source, target, expected, key),
        'source_joint_count': len(rig(source)),
        'original_isolated_triangles': len(original_faces),
        'runtime_joint_count': len(rig(target)),
        'variants': sorted(variants),
        'triangles': counts,
        'shadow_triangles': [triangles(target, i) for i in shadows],
    }
    (P / 'review' / (key + '_runtime.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(stem, counts, descriptors, 'original clip and joint gates passed')
