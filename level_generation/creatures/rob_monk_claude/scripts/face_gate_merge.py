"""T2R face graft: merge face_gate.py partial results (several --out json files, disjoint clips) into one
review/face_graft/gate_clips.json with the overall summary.
Usage: face_gate_merge.py <out json> <part json> [...]"""
import json
import sys

out, parts = sys.argv[1], sys.argv[2:]
rows, per_clip = [], {}
for p in parts:
    d = json.load(open(p))
    rows += d['frames']
    per_clip.update(d['per_clip'])
worst = min(rows, key=lambda r: r['face_body_mm'])
worst_hood = min(rows, key=lambda r: r['face_hood_mm'])
total = {'frames': len(rows), 'clips': sorted(per_clip),
         'min_face_hood_mm': worst_hood['face_hood_mm'],
         'worst_hood': {'clip': worst_hood['clip'], 't': worst_hood['t']},
         'min_hood_face_mm': min(r['hood_face_mm'] for r in rows),
         'min_face_body_mm': worst['face_body_mm'], 'worst_body': {'clip': worst['clip'], 't': worst['t'],
                                                                    'piece': worst.get('closest_piece')},
         'max_crossings': max(r['crossings'] for r in rows), 'max_outside': max(r['outside'] for r in rows),
         'min_face_plate_mm': min(r['face_plate_mm'] for r in rows)}
json.dump({'summary': total, 'per_clip': per_clip, 'frames': rows}, open(out, 'w'), indent=1)
print('TOTAL', json.dumps(total))
for k in sorted(per_clip):
    print(k, json.dumps(per_clip[k]))
