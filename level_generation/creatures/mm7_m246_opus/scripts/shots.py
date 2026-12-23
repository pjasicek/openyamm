"""shots.py <blend> "<out.png> <shot.py arguments>" ...: several clay views from one process."""
import sys
from pathlib import Path
A = sys.argv[sys.argv.index('--') + 1:]; src = Path(__file__).with_name('shot.py').read_text(); base = sys.argv[:sys.argv.index('--') + 1]
for spec in A[1:]:
    q = spec.split(); sys.argv = base + [A[0], q[0]] + q[1:]
    try: exec(compile(src, 'shot', 'exec'), {'__name__': 'shot', '__file__': __file__}); print('SHOT', q[0])
    except Exception as e: print('SHOT FAILED', q[0], repr(e))
