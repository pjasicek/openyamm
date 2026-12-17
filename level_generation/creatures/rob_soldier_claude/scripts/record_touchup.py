"""Record the round-3 touch-up in creature_3d_progress.json: sha256 of each round-3 original (raw/round3_pre_touchup/)
and of the touched master, per tier, under references_hd.touchup_round3.

Usage: record_touchup.py <project dir>"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

proj = Path(sys.argv[1])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


rec = {'date': datetime.now(timezone.utc).isoformat(timespec='seconds'),
       'script': 'scripts/touchup_masters.py (ring_band.py)',
       'notes': ['boot tops per tier to the median: A 1128, B 1166 (01-04)',
                 'turned-down cuffs painted on A 02 (from A 01) and B 01 (from B 02)',
                 'B 02 left-leg stripe straightened, boots matched to B 01 brown-red',
                 "A 01's upper-arm ring kept and painted on A 02-04 (orchestrator option b)",
                 'alpha unchanged (asserted)'],
       'tiers': {}}
for tier, folder in (('a', proj / 'references_hd'), ('b', proj / 'references_hd' / 'tier_b')):
    rec['tiers'][tier] = {
        v: {'original': sha(folder / 'raw' / 'round3_pre_touchup' / f'{v}.png'), 'touched': sha(folder / f'{v}.png')}
        for v in ('01_front', '02_back', '03_left', '04_right')}
p = proj / 'creature_3d_progress.json'
d = json.loads(p.read_text())
d.setdefault('references_hd', {})['touchup_round3'] = rec
tmp = p.with_suffix('.json.tmp')
tmp.write_text(json.dumps(d, indent=1) + '\n')
tmp.replace(p)
print(json.dumps(rec['tiers'], indent=1))
