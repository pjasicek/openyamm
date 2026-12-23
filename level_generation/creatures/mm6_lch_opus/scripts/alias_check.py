"""alias_check.py [fix]: rows of other models that take their animation or clips from a lich row by a YAML alias (*id037) change with it, although their own text does not.
Compares every row of both actors.yml, as parsed, with the backup: lists rows with the same text but another content. fix (run through ../opus_wave/shared.sh): writes the backed-up
content into exactly those rows in place of the alias, so that they mean again what they meant before the install. Reads fresh, temporary file and rename."""
import os, re, sys, yaml; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s); bad = 0
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
name = lambda b: yaml.safe_load(b.split('\n')[0][2:])['descriptor']
for w in ('mm6', 'xeen'):
    F = R / f'assets_dev/worlds/{w}/models/actors.yml'; live, was = F.read_text(), (O / F.relative_to(R)).read_text(); a, b = rows(was), rows(live); tb, ta = cut(live), {name(x): x for x in cut(was)[1:]}
    hit = [i for i, x in enumerate(tb) if i and ta.get(name(x)) == x and a[name(x)] != b[name(x)]]; bad += len(hit); print(w, len(b), 'rows; same text, other content:', [name(tb[i]) for i in hit])
    if sys.argv[1:] != ['fix'] or not hit: continue
    for i in hit:
        for k, v in re.findall(r'(?m)^  (\w+): \*(\w+)$', tb[i]):
            m = re.search(rf'(?m)^  {k}: &{v}\n((?:    .*\n)+)', was); assert m, (k, v); tb[i] = tb[i].replace(f'  {k}: *{v}\n', f'  {k}:\n{m[1]}')
    new = ''.join(tb); c = rows(new); assert list(c) == list(b); mine = {name(tb[i]) for i in hit}; assert all(c[n] == (a[n] if n in mine else b[n]) for n in c), 'more than those rows changed'
    t = F.with_name(f'.actors.{os.getpid()}.tmp'); t.write_text(new); os.chmod(t, F.stat().st_mode & 0o777); assert F.read_text() == live; os.replace(t, F); print('fixed', sorted(mine)); bad -= len(hit)
raise SystemExit(bool(bad))
