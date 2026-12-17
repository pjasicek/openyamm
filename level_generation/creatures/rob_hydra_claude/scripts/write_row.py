"""Merge a patch into a family's pending row (work/row.json) and write it atomically (temp file, then rename).
Patch keys replace the row's; "tiers" entries merge by "skin".

    write_row.py <row.json> <patch.json>"""
import json
import os
import sys

row_path, patch_path = sys.argv[1:3]
row = json.load(open(row_path))
patch = json.load(open(patch_path))
for k, v in patch.items():
    if k == 'tiers':
        by_skin = {t['skin']: t for t in row.get('tiers', [])}
        for t in v:
            by_skin.setdefault(t['skin'], {}).update(t)
            if t['skin'] not in [x['skin'] for x in row.get('tiers', [])]:
                row.setdefault('tiers', []).append(by_skin[t['skin']])
    else:
        row[k] = v
tmp = row_path + '.tmp'
with open(tmp, 'w') as f:
    json.dump(row, f, indent=1, ensure_ascii=False)
    f.write('\n')
os.replace(tmp, row_path)
print('WROTE', row_path)
