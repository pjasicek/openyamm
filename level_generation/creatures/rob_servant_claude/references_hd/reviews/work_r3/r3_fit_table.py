"""Compact table of outline_fit.json files. Usage: r3_fit_table.py <json>..."""
import json
import sys

for p in sys.argv[1:]:
    d = json.load(open(p))
    print('==', p.split('creatures/')[-1], 'kind', d.get('kind'), 'v_from', d.get('v_from'))
    for v in d['views']:
        bands = ' '.join(f"{k[:5]}:{b['out_px']}/{b['in_px']}" for k, b in v.get('bands', {}).items())
        tr = v.get('transform')
        trs = f" T(s={tr['scale']},dx={tr['dx']},dy={tr['dy']},before={tr['iou_before']})" if tr else ''
        print(f"  {v['view']:22s} iou={v['iou']} full={v.get('iou_full')} pass={v['pass']}{trs} | {bands}")
