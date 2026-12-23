"""bind_live.py [restore]: run through ../opus_wave/shared.sh. Both actors.yml (MM6, Xeen), one after the other: reads fresh, changes (or puts back) only the three lich rows, writes a temporary
file beside it and renames it; stops if any foreign row would change, and prints the difference to the file as read."""
import difflib, os, re, subprocess, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = P / 'work/before_install'; M = re.compile(r'(?m)^  model: worlds/mm6/models/mm6_lch\.glb$'); cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s)
for w in ('mm6', 'xeen'):
    F = R / f'assets_dev/worlds/{w}/models/actors.yml'; old = F.read_text(); t = F.with_name(f'.actors.{os.getpid()}.tmp')
    if sys.argv[1:] == ['restore']:
        src = [b for b in cut((O / F.relative_to(R)).read_text()) if M.search(b)]; b = cut(old); k = [i for i, x in enumerate(b) if M.search(x)]; assert len(k) == len(src) == 3
        for i, x in zip(k, src): assert b[i].split('\n')[0] == x.split('\n')[0]; b[i] = x
        t.write_text(''.join(b))
    else: subprocess.run([sys.executable, P / 'scripts/bind.py', F, t], check=True)
    new = t.read_text(); a, b = cut(old), cut(new); assert len(a) == len(b) and all(x == y or M.search(x) for x, y in zip(a, b)), 'a foreign row changed'; assert sum(x != y for x, y in zip(a, b)) == 3
    os.chmod(t, F.stat().st_mode & 0o777); assert F.read_text() == old; os.replace(t, F); print(w, '\n'.join(difflib.unified_diff(old.splitlines(), new.splitlines(), 'before', 'after', lineterm='', n=0)))
