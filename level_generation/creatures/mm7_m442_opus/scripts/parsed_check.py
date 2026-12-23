"""parsed_check.py: every row of both actors.yml, as parsed (YAML aliases resolved), against the backup: only the nine rows of this model may differ, and only in the fields of the binding. Rows other agents bound since the backup are listed apart."""
from backup import *
import yaml
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
def flat(x, p=''): return {k2: v2 for k, v in x.items() for k2, v2 in (flat(v, p + k + '.') if isinstance(v, dict) else {p + k: v}).items()}
bad = 0
for n, f in BIND.items():
    a, b = rows((O / f).read_text()), rows((R / f).read_text()); mine = [k for k in b if 'mm7_m442.glb' in b[k]['model']]; seen = set(); assert len(mine) == 9
    for k in mine:
        x, y = flat(a[k]), flat(b[k]); seen.add(tuple((q, x.get(q), y.get(q)) for q in sorted(set(x) | set(y)) if x.get(q) != y.get(q)))
    other = [k for k in b if k not in mine and a.get(k) != b[k]] + [k for k in a if k not in b]; print(n, len(b), 'rows; mine differ in', seen); print('   other rows that differ from the backup:', other); bad += len(seen) != 1
raise SystemExit(bool(bad))
