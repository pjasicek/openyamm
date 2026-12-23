"""Several shot.py jobs in one Blender: shots.py <job> + <job> + ... (saves waiting for a heavy slot)."""
import sys
from pathlib import Path
a = ' '.join(sys.argv[sys.argv.index('--') + 1:]).split(' + '); f = Path(__file__).with_name('shot.py'); src = f.read_text()
for j in a: sys.argv = ['x', '--'] + j.split(); exec(compile(src, str(f), 'exec'), {'__file__': str(f), '__name__': '__main__'}); print('SHOT', j.split()[1])
