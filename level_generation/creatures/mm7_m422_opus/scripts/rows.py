"""rows.py (through ../opus_wave/shared.sh): his three rows (Vampire A, B, C) in MM7's actors.yml, read fresh, by bind.py; temporary file and rename. rows.py dry: the same without writing. rows.py check: every row of the live file, as PARSED, against the backup, and that the Xeen copy is untouched."""
import os, re, subprocess, sys, yaml
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; F = R / 'assets_dev/worlds/mm7/models/actors.yml'; B = O / F.relative_to(R)
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
def diff(a, b, at=''):
    if isinstance(a, dict) and isinstance(b, dict): return [y for k in a.keys() | b.keys() for y in diff(a.get(k), b.get(k), f'{at}.{k}')]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b): return [y for i, (x, z) in enumerate(zip(a, b)) for y in diff(x, z, f'{at}[{i}]')]
    return [] if a == b else [f'{at}: {a} -> {b}']
def put(live, t):                                         # restore: his three blocks as text from the backup
    cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s); M = 'model: worlds/mm7/models/mm7_m422.glb'; src = [x for x in cut(B.read_text()) if M in x]; b = cut(live); k = [i for i, x in enumerate(b) if M in x]; assert len(k) == len(src) == 3
    for i, x in zip(k, src): b[i] = x
    t.write_text(''.join(b))
DRY = sys.argv[1:] == ['dry']
if sys.argv[1:] != ['check']:
    live = F.read_text(); t = F.with_name(f'.actors.{os.getpid()}.tmp'); put(live, t) if sys.argv[1:] == ['restore'] else subprocess.run([sys.executable, str(P / 'scripts/bind.py'), str(F), str(t)], check=True); a, b = rows(live), rows(t.read_text()); ch = [k for k in b if a.get(k) != b[k]]; print('changes rows', ch); ok = list(a) == list(b) and len(ch) == 3 and all(b[k]['model'].endswith('/mm7_m422.glb') for k in ch)
    if not ok or F.read_text() != live: t.unlink(); raise SystemExit('not written')
    if DRY: print('\n'.join(f'{k}: ' + '; '.join(diff(a[k], b[k])) for k in ch)); t.unlink(); raise SystemExit('dry run, nothing written')
    os.chmod(t, F.stat().st_mode & 0o777); os.replace(t, F); print('written')
a, b = rows(B.read_text()), rows(F.read_text()); print(len(a), 'rows before,', len(b), 'now')
for k in b:
    if a.get(k) != b[k]: print(k, b[k]['model']); print('   ', '; '.join(diff(a.get(k, {}), b[k]))[:900] if 'm422' in b[k]['model'] else '(not mine)')
