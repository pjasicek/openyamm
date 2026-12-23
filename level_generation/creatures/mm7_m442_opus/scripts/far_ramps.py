"""ramps_all.json: the nine looks for the far materials as well (same ramps, their own masks)."""
import json
from geo import P
d = json.loads((P / 'work/maps/ramps.json').read_text()); m = d['materials'][0]; d['materials'] += [dict(base=f'M442Far{k}', prefix=f'M442Far{k}', mask=f'm442_lod{k}_region_mask.png', ramps=m['ramps']) for k in (2, 3)]; (P / 'work/maps/ramps_all.json').write_text(json.dumps(d))
