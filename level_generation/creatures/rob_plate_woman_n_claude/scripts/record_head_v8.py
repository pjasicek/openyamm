"""Records the cleared head_v8 masters (full sha256 per tier and view) in creature_3d_progress.json under
references_hd.head_v8, under the workspace's write lock. Args: <cleared-by note>"""
import fcntl
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
state = HERE / 'creature_3d_progress.json'
rec = {'folder': 'references_hd/head_v8', 'cleared': sys.argv[1], 'recorded_by': 'rob_L10b',
       'recorded_at': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'sha256': {}}
for t in 'abc':
    rec['sha256'][t] = {v: hashlib.sha256((HERE / f'references_hd/head_v8/{t}/{v}.png').read_bytes()).hexdigest()
                        for v in ('01_front', '02_back', '03_left', '04_right')}
with open(HERE / '.creature_3d_write.lock', 'w') as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    d = json.loads(state.read_text())
    d.setdefault('references_hd', {})['head_v8'] = rec
    tmp = state.with_suffix('.tmp'); tmp.write_text(json.dumps(d, indent=1) + '\n'); tmp.replace(state)
print('RECORDED head_v8', {t: {v: h[:8] for v, h in x.items()} for t, x in rec['sha256'].items()})
