"""backup_check.py: directly before the install. Every file in work/before_install/ against its original as it is now; actors.yml by our three PARSED rows only (other agents change the rest of it)."""
import hashlib, json, sys, yaml
from pathlib import Path
B = Path(__file__).resolve().parents[1] / 'work/before_install'; sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest(); bad = 0
def rows(p): t = yaml.safe_load(open(p)); return {x['descriptor']: x for v in (t.values() if isinstance(t, dict) else [t]) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0] for x in v}
for n, e in json.loads((B / 'sha256.json').read_text()).items():
    if n.startswith('actors'):
        a, b = rows(B / n), rows(e['original']); k = [f'Vampire Female Peasant {x}' for x in 'ABC']; ok = all(a[x] == b[x] for x in k); print('rows equal' if ok else 'ROWS DIFFER', k, '| other rows changed since the backup:', sorted(x for x in set(a) | set(b) if a.get(x) != b.get(x)))
    else: ok = sha(B / n) == e['sha256'] == sha(e['original']); print('equal ' if ok else 'DIFFERS', n)
    bad += not ok
print('BACKUP', 'FAIL' if bad else 'OK'); sys.exit(bool(bad))
