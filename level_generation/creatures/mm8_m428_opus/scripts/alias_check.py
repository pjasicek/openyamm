"""alias_check.py: every row of MM8's actors.yml, as parsed, against the backup: which changed, and whether any changed although its own text did not (YAML aliases such as *id037 point at other rows)."""
import re, yaml; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; F = 'assets_dev/worlds/mm8/models/actors.yml'; cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s)[1:]
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
name = lambda b: yaml.safe_load(b.split('\n')[0][2:])['descriptor']; was, now = (P / 'work/before_install' / F).read_text(), (R / F).read_text(); a, b = rows(was), rows(now); ta, tb = ({name(x): x for x in cut(s)} for s in (was, now)); ch = [k for k in b if a.get(k) != b[k]]
print('rows', len(a), len(b), 'gone', [k for k in a if k not in b], '| changed as parsed:', ch, '| same text, other content:', [k for k in ch if ta.get(k) == tb[k]])
mine = [k for k in ch if k.startswith('Dark Elf Pesant Female')]; assert len(mine) == 3
for k in mine: print(k, {q: (a[k].get(q), b[k][q]) for q in b[k] if a[k].get(q) != b[k][q]})
