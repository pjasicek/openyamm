"""bind_live.py [restore]: run through ../opus_wave/shared.sh. Reads assets_dev/worlds/mm7/models/actors.yml fresh, changes (or puts back) only the three goblin blocks, writes a
temporary file beside it and renames it; then checks that nothing but these blocks differs from the file as read."""
import difflib, os, re, subprocess, sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; F = R / 'assets_dev/worlds/mm7/models/actors.yml'; O = P / 'work/before_install'; M = 'model: worlds/mm7/models/mm7_m246.glb'; cut = lambda s: re.split(r'(?m)^(?=- descriptor: )', s); old = F.read_text(); t = F.with_name(f'.actors.{os.getpid()}.tmp')
if sys.argv[1:] == ['restore']:
    src = [b for b in cut((O / 'goblin_blocks.yml').read_text()) if M in b]; b = cut(old); k = [i for i, x in enumerate(b) if M in x]; assert len(k) == len(src) == 3
    for i, x in zip(k, src): b[i] = x
    t.write_text(''.join(b))
else: subprocess.run([sys.executable, P / 'scripts/bind.py', F, t], check=True)
new = t.read_text(); a, b = cut(old), cut(new); assert len(a) == len(b) and all(x == y or M in x for x, y in zip(a, b)), 'a foreign block changed'
os.chmod(t, F.stat().st_mode & 0o777); assert F.read_text() == old; os.replace(t, F); d = [x for x in difflib.unified_diff((O / 'assets_dev/worlds/mm7/models/actors.yml').read_text().splitlines(), new.splitlines(), 'backup', 'live', lineterm='', n=0)]; print('\n'.join(d)); print('changed lines against the backup:', sum(x[0] == '+' and x[:3] != '+++' for x in d))
