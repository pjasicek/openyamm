"""rows.py save|check: every parsed row of the MM6 and Xeen actors.yml (aliases resolved) before and after an install; other agents edit the files too, so differing rows are named, the liches' first."""
import json, sys, yaml; from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM'); O = Path(__file__).resolve().parents[1] / 'work/rows_before.json'
def find(n):
    if isinstance(n, dict) and 'descriptor' in n: return [n]
    return [r for v in (n.values() if isinstance(n, dict) else n if isinstance(n, list) else ()) for r in find(v)]
now = {w: {r['descriptor']: json.dumps(r, sort_keys=True, default=str) for r in find(yaml.load((R / f'assets_dev/worlds/{w}/models/actors.yml').read_text(), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)))} for w in ('mm6', 'xeen')}
if sys.argv[1] == 'save': O.write_text(json.dumps(now)); print('saved', {w: len(v) for w, v in now.items()})
else:
    b = json.loads(O.read_text())
    for w in now: d = sorted(k for k in set(now[w]) | set(b[w]) if now[w].get(k) != b[w].get(k)); l = [k for k in now[w] if 'Lich' in k]; print(w, len(now[w]), 'rows, lich rows', l, 'changed', [k for k in l if k in d], '; other changed rows', [k for k in d if k not in l])
