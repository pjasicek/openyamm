"""alias_check.py: every row of MM8's actors.yml, as parsed, against the backup: lists the rows whose content differs, and any whose content differs although their text does not (YAML alias)."""
import re, yaml; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; F = R / 'assets_dev/worlds/mm8/models/actors.yml'; O = P / 'work/before_install' / F.relative_to(R); cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s)
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
name = lambda b: yaml.safe_load(b.split('\n')[0][2:])['descriptor']; live, was = F.read_text(), O.read_text(); a, b = rows(was), rows(live); ta, tb = ({name(x): x for x in cut(s)[1:]} for s in (was, live))
print(len(a), 'rows before,', len(b), 'now; gone', sorted(set(a) - set(b)), 'new', sorted(set(b) - set(a))); print('content differs:', [n for n in b if n in a and a[n] != b[n]]); hit = [n for n in b if n in a and a[n] != b[n] and ta[n] == tb[n]]; print('same text, other content (alias):', hit); raise SystemExit(bool(hit))
