"""One clip's FAIL/UNVERIFIED rows of a shared-gates run, worst per (asset, gate, region), finger and helper rows
folded into one line each, plus the spear's blow rows. Usage: clip_gate_summary.py <gates.json> <clip> [<other gates.json>]"""
import collections
import json
import sys


def worst(path, clip):
    d = json.load(open(path))
    agg = collections.OrderedDict()
    for g in d['gates']:
        if g['clip'] != clip or g['status'] not in ('FAIL', 'UNVERIFIED'):
            continue
        if g['lod'] not in ('Guard/colour0', 'colour0', 'rig'):
            continue
        region = g['region'] or ''
        if g['gate'] == 'rotation_step_deg' and any(k in region for k in ('Finger', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb')):
            region = region.split(' ')[0] + ' ' + region.split(' ')[1] + ' fingers' if ' ' in region else region
        k = (g['asset'], g['gate'], region)
        w = g['worst'] if isinstance(g['worst'], (int, float)) else 0
        if k not in agg or abs(w) > abs(agg[k][0]):
            agg[k] = (w, g['time_s'], g['threshold'], g['status'])
    blow = {g['gate']: (g['status'], g['worst'], g['time_s']) for g in d['gates']
            if g['clip'] == clip and g['asset'].startswith('spear') and g['lod'] == 'colour0'}
    return agg, blow


a, blow = worst(sys.argv[1], sys.argv[2])
b = worst(sys.argv[3], sys.argv[2])[0] if len(sys.argv) > 3 else {}
for k, (w, t, thr, st) in a.items():
    other = b.get(k)
    print(f'{st:10} {k[0][:14]:14} {k[1]:30} {k[2][:28]:28} {w:10.2f} @ {t if t is None else round(t, 3)} thr {thr}'
          + (f' | other {other[0]:.2f}' if other else (' | other ok' if b else '')))
print('blow', blow)
