import json
import sys

for p in sys.argv[1:]:
    d = json.load(open(p))
    print('==', p.split('creatures/')[-1])
    for v in d['views']:
        c = v.get('conform', {})
        w = c.get('warp', {})
        bands = {k: (b['out_px'], b['in_px']) for k, b in v.get('bands', {}).items()}
        print(' ', v['view'], 'iou', v.get('iou'), 'pass', v.get('pass'), 'gated', v.get('gated'),
              'tf', v.get('transform', {}).get('scale'), 'added', c.get('added_pct'), 'dropped', c.get('dropped_pct'),
              'maxshift', w.get('max_shift_px'), 'fill', c.get('fill_px'), 'flags', c.get('flags'))
        print('    bands', bands)
