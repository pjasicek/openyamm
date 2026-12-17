"""Drop the review-only GroundStand role (donor Stand on the ground) from roles_v4.json and tail_keys_v4.json."""
import json
from pathlib import Path
N = Path(__file__).resolve().parents[1]
r = json.load(open(N / 'roles_v4.json')); r['roles'].pop('GroundStand', None)
json.dump(r, open(N / 'roles_v4.json', 'w'), indent=1)
t = json.load(open(N / 'tail_keys_v4.json'))
for k in ('loops', 'loop'):
    if k in t and isinstance(t[k], list):
        t[k] = [c for c in t[k] if c != 'GroundStand']
json.dump(t, open(N / 'tail_keys_v4.json', 'w'), indent=1)
print('ROLES', list(r['roles']), 'TAIL', {k: v for k, v in t.items() if 'loop' in k})
