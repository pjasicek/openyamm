"""Floor audit of the installed machine GLBs (claude_shared/floor/glb_pose.py): lowest visible point per clip in model
metres (y up; 0 = floor). -- <glb> [...]. Rules: living clips >= -tol, corpse min within tol of 0."""
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
import glb_pose

out = {}
for path in sys.argv[1:]:
    model = glb_pose.Model(glb_pose.Glb(Path(path)))
    rows = {}
    names = [a['name'] for a in model.glb.json['animations']]
    for clip in names:
        lows = [model.lowest(clip, t) for t in model.clip_times(clip)]
        rows[clip] = [round(min(lows), 4), round(lows[-1], 4)]
    out[Path(path).name] = rows
    print(Path(path).name, json.dumps(rows))
(PROJECT / 'review').mkdir(exist_ok=True)
prev = PROJECT / 'review/floor.json'
data = json.loads(prev.read_text()) if prev.exists() else {}
data.update(out)
prev.write_text(json.dumps(data, indent=1) + '\n')
