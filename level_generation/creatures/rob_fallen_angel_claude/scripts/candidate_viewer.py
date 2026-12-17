"""Candidate review viewer of a family, built by rise_of_baa/scripts/rob_review_viewer.py from a scratch project dir so
the project's own review/viewer (the installed model) stays as it is. The scratch dir gets export/<stem>.glb as a
hard link to the given GLB. Usage: candidate_viewer.py <family id> <glb> <scratch dir under creatures/>"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
import rob_review_viewer as rv  # noqa: E402

fid, glb, scratch = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
rows = {r['id']: r for r in json.loads((rv.ROB / 'viewer/families.json').read_text())['families']}
row = dict(rows[fid])
row['installed'] = False
row['dir'] = scratch
export = rv.CREATURES / scratch / 'export' / f'{row["stem"]}.glb'
export.parent.mkdir(parents=True, exist_ok=True)
if export.exists():
    export.unlink()
os.link(glb, export)
rv.build(row)
print('VIEWER', rv.CREATURES / scratch / 'review/viewer/index.html')
