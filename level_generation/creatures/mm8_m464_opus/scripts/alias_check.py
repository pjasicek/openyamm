"""alias_check.py <actors.yml before> <actors.yml after>: compares every row as PARSED (a YAML alias changes other rows without changing their text). Only the three Vampire Female Peasant rows may differ. After mm6_lch_opus/scripts/alias_check.py."""
import re, sys, yaml
def rows(p): t = yaml.safe_load(open(p)); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
a, b = map(rows, sys.argv[1:3]); diff = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n)); s = open(sys.argv[2]).read(); print('aliases in the file', len(re.findall(r'(?m)[:\-] \*\w+', s)), 'rows', len(b), 'changed:', diff)
for n in diff: print(n, {k: v for k, v in b[n].items() if a[n].get(k) != v})
raise SystemExit(diff != [f'Vampire Female Peasant {x}' for x in 'ABC'])
