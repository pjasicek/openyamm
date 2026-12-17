"""Marker json (Blender coords) from a fit json: every joint except fingers, toes and hand sockets, short labels.
Args: <fit json> <out json>"""
import sys, json
f = json.load(open(sys.argv[1]))['joints']
out = {}
for n, v in f.items():
    if any(k in n for k in ('Finger', 'Toe', 'Hand1', 'Scene', 'Ponytail')) and not n.endswith('Finger2') \
            and not n.endswith('Toe1'):
        continue
    out[n.replace('Bip01 ', '')] = v['world_blender']
json.dump(out, open(sys.argv[2], 'w'))
print('MARKERS', len(out))
