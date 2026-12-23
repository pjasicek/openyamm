"""bind_live.py [restore]: run through ../opus_wave/shared.sh. Reads both live actors.yml fresh (mm7 and the Rise of Baa layer), changes (or puts back from the backup) only the nine rows of this model in
each, writes a temporary file beside it and renames it. Stops before the rename if any other row would change."""
import difflib, os, subprocess, sys
from backup import *
full = lambda s: re.split(r'(?m)^(?=- descriptor: )', s); todo = []
for n, f in BIND.items():
    F = R / f; old = F.read_text(); t = F.with_name(f'.actors.{os.getpid()}.tmp')
    if sys.argv[1:] == ['restore']:
        src, b = cut((O / f'rows_{n}.yml').read_text()), full(old); k = [i for i, x in enumerate(b) if TAG in x]; assert len(k) == len(src) == 9
        for i, x in zip(k, src): b[i] = x
        t.write_text(''.join(b))
    else: subprocess.run([sys.executable, P / 'scripts/bind.py', F, t], check=True)
    new = t.read_text(); a, b = full(old), full(new); swap = lambda x: x.replace('simulated dress; no weapon, no attack.', 'takes the scissors from the apron pocket to attack.')      # the comment line above the first row belongs to the row before it
    assert len(a) == len(b) and all(x == y or TAG in x or swap(x) == y for x, y in zip(a, b)), 'a foreign row would change'; os.chmod(t, F.stat().st_mode & 0o777); todo.append((n, F, t, old, new, sum(x != y for x, y in zip(a, b))))
for n, F, t, old, new, k in todo:
    assert F.read_text() == old, F; os.replace(t, F); d = [x for x in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm='', n=0) if x[0] in '+-' and x[:3] not in ('+++', '---')]; print(n, 'blocks changed', k, 'lines', len(d)); [print('  ', c, x) for x in sorted(set(d)) for c in [d.count(x)]]
