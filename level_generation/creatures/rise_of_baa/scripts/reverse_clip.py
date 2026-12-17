#!/usr/bin/env python3
"""Rise of Baa (lane L8, ORCHESTRATOR.md 4.7): add a clip that plays an existing clip backwards, without Blender, so
the copy keeps every mesh, LOD, variant and clip byte for byte. The zombies' and ghouls' "Rise" is their Death
(Mixamo Standing React Death Backward, retargeted and floor-passed in the base's project) played backwards: the
corpse lies still, twitches (the landing bounces reversed) and gets up onto its feet, ending in Death's first pose.

The keys stay the source's keys (same poses); only their times change: output time runs backwards through the
source, and `--slow t0:t1:factor` (repeatable) stretches the source span t0..t1 by `factor`, blended over `--blend`
seconds at both ends, so a reversed fall (fast at the ground, since a fall accelerates) becomes a laboured rise.
LINEAR channels are reversed key by key; STEP channels hold each value over the reversed span it held before.
CUBICSPLINE is refused.

    reverse_clip.py <in.glb> <out.glb> --src Death --name Rise [--slow 1.1:2.15:1.8] [--blend 0.15] [--hold-end 0.2]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

TYPES = {1: 'SCALAR', 3: 'VEC3', 4: 'VEC4'}


def slowness(t, spans, blend):
    k = np.ones_like(t)
    for t0, t1, f in spans:
        ramp_in = np.clip((t - (t0 - blend)) / max(blend, 1e-6), 0, 1)
        ramp_out = np.clip(((t1 + blend) - t) / max(blend, 1e-6), 0, 1)
        k = np.maximum(k, 1 + (f - 1) * np.minimum(ramp_in, ramp_out))
    return k


def warp(times, total, spans, blend):
    """Output time of each source time: the integral of slowness from the source end back to t."""
    grid = np.linspace(0, total, 4001)
    k = slowness(grid, spans, blend)
    seg = (k[1:] + k[:-1]) / 2 * np.diff(grid)
    from_end = np.concatenate([np.cumsum(seg[::-1])[::-1], [0.0]])     # integral t..total
    return np.interp(times, grid, from_end)


def add_accessor(doc, binary, array, kind, minmax=False):
    data = np.ascontiguousarray(array, dtype=np.float32).tobytes()
    binary.extend(b'\0' * (-len(binary) % 4))
    doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(data)})
    binary.extend(data)
    acc = {'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5126,
           'count': int(len(array)), 'type': kind}
    if minmax:
        acc['min'] = [float(np.min(array))]
        acc['max'] = [float(np.max(array))]
    doc['accessors'].append(acc)
    return len(doc['accessors']) - 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src_glb')
    ap.add_argument('out_glb')
    ap.add_argument('--src', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--slow', action='append', default=[])
    ap.add_argument('--blend', type=float, default=0.15)
    ap.add_argument('--hold-end', type=float, default=0.0, help='seconds to hold the last pose (Death frame 0)')
    a = ap.parse_args()
    doc, binary = xt.read(a.src_glb)
    binary = bytearray(binary)
    if any(x['name'] == a.name for x in doc['animations']):
        raise SystemExit(f'{a.name} exists already')
    src = next(x for x in doc['animations'] if x['name'] == a.src)
    spans = [tuple(float(v) for v in s.split(':')) for s in a.slow]
    total = max(float(ar.accessor(doc, bytes(binary), src['samplers'][c['sampler']]['input']).max())
                for c in src['channels'])
    new = {'name': a.name, 'channels': [], 'samplers': []}
    input_cache = {}
    end_time = float(warp(np.array([0.0]), total, spans, a.blend)[0])
    for ch in src['channels']:
        sm = src['samplers'][ch['sampler']]
        interp = sm.get('interpolation', 'LINEAR')
        if interp == 'CUBICSPLINE':
            raise SystemExit('CUBICSPLINE channels cannot be reversed by this tool')
        t = ar.accessor(doc, bytes(binary), sm['input']).reshape(-1).astype(np.float64)
        v = ar.accessor(doc, bytes(binary), sm['output']).astype(np.float32)
        v = v.reshape(len(t), -1)
        if interp == 'LINEAR':
            s = warp(t, total, spans, a.blend)[::-1]
            vals = v[::-1]
        else:
            # STEP: value i held over [t_i, t_{i+1}) -> over (s(t_{i+1}), s(t_i)]; key it at s(t_{i+1})
            # A key exactly at the clip end has no interval. Reversing it would key time zero twice.
            if len(t) > 1 and t[-1] == total:
                t, v = t[:-1], v[:-1]
            nxt = np.append(t[1:], total)
            s = warp(nxt, total, spans, a.blend)[::-1]
            vals = v[::-1]
            s[0] = 0.0
        if a.hold_end > 0:
            s = np.append(s, end_time + a.hold_end)
            vals = np.vstack([vals, vals[-1:]])
        key = (interp, tuple(np.round(s, 6)))
        if key not in input_cache:
            input_cache[key] = add_accessor(doc, binary, s, 'SCALAR', minmax=True)
        out_acc = add_accessor(doc, binary, vals, TYPES[vals.shape[1]])
        new['samplers'].append({'input': input_cache[key], 'output': out_acc, 'interpolation': interp})
        new['channels'].append({'sampler': len(new['samplers']) - 1, 'target': dict(ch['target'])})
    doc['animations'].append(new)
    doc['buffers'][0]['byteLength'] = len(binary)
    xt.write(a.out_glb, doc, bytes(binary))
    print(f'{a.name}: {a.src} reversed, {len(new["channels"])} channels, {total:.3f} s -> '
          f'{end_time + a.hold_end:.3f} s; WROTE {a.out_glb}')


if __name__ == '__main__':
    main()
