"""bind_live.py: the approved binding into BArcher A, B, C of the live MM6 actors.yml (bind.py's edits, and the comment above the rows). Run through ../opus_wave/shared.sh. Reads fresh, changes only these three
blocks, temporary file and rename. bind_live.py check: every row of MM6 and Xeen as parsed against the backup."""
import os, re, subprocess, sys, yaml; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; F = R / 'assets_dev/worlds/mm6/models/actors.yml'; O = P / 'work/before_install'; MINE = ['BArcher A', 'BArcher B', 'BArcher C']
def rows(s): t = yaml.safe_load(s); return {x['descriptor']: x for x in next(v for v in ([t] if isinstance(t, list) else t.values()) if isinstance(v, list) and v and isinstance(v[0], dict) and 'descriptor' in v[0])}
if sys.argv[1:] == ['check']:
    for w in ('mm6', 'xeen'):
        k = f'assets_dev/worlds/{w}/models/actors.yml'; a, b = rows((O / k).read_text()), rows((R / k).read_text()); print(w, len(a), '->', len(b), 'rows, changed:', [n for n in b if a.get(n) != b[n]], 'gone:', [n for n in a if n not in b])
    for n in MINE:
        a, b = rows((O / 'assets_dev/worlds/mm6/models/actors.yml').read_text())[n], rows(F.read_text())[n]; flat = lambda d, p='': {q: v for k, x in d.items() for q, v in (flat(x, p + k + '.') if isinstance(x, dict) else {p + k: x}).items()}; fa, fb = flat(a), flat(b); print(n, {k: (fa.get(k), fb.get(k)) for k in sorted(fa | fb) if fa.get(k) != fb.get(k)})
    sys.exit()
live = F.read_text(); t = F.with_name(f'.actors.{os.getpid()}.tmp')
try:
    subprocess.run([sys.executable, '-B', str(P / 'scripts/bind.py'), str(F), str(t)], check=True); new = t.read_text(); assert new.count('mm6_arc1_codex/HANDOFF.md') == 1 and 'Codex batch (mm6_arc1_codex/HANDOFF.md)' in new; new = new.replace('Codex batch (mm6_arc1_codex/HANDOFF.md)', 'Opus wave (mm6_arc1_opus/HANDOFF.md)')
    a, b = rows(live), rows(new); assert list(a) == list(b) and [n for n in b if a[n] != b[n]] == MINE, 'other rows changed'; t.write_text(new); os.chmod(t, F.stat().st_mode & 0o777); assert F.read_text() == live, 'the file changed meanwhile'; os.replace(t, F); print('installed the rows', MINE)
finally: t.unlink(missing_ok=True)
