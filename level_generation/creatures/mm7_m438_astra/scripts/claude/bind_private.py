"""The actor table of the private game: today's table with the three zombie rows of ready/actors_rows.patch."""
from pathlib import Path
import re
P = Path(__file__).resolve().parents[2]; raw = (P.parents[2] / 'assets_dev/worlds/mm7/models/actors.yml').read_text()
s = re.sub(r'- descriptor: Zombie [ABC]\n  model: worlds/mm7/models/mm7_m438.glb[\s\S]*?node: Sword', lambda m: m[0].replace('mm7_m438_forearm.glb', 'mm7_m438_forearm_astra.glb').replace('impact: 1.182', 'impact: 0.600'), raw); print('forearm rows', s.count('mm7_m438_forearm_astra.glb'), 'impact changed', s.count('impact: 0.600') - raw.count('impact: 0.600')); (P / 'work/cand/cooked/worlds/mm7/models/actors.yml').write_text(s)
