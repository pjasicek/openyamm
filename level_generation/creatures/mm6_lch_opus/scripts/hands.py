"""Both hands of a clip followed from two sides: hands.py <clip> <out.png> <times...>. Rows: left hand from its outer side and from the front, right hand the same."""
import sys, subprocess
from pathlib import Path
P = Path(__file__).resolve().parents[1]; cl, out, *t = sys.argv[1:]; sp = []
for j, vs in (('B_L_Hand', ('70/10', '10/10')), ('B_R_Hand', ('-70/10', '-10/10'))):
    for v in vs: sp += [f'{cl}:{x}:{v}:{j}:.55' for x in t]
subprocess.run([sys.executable, str(P / 'scripts/strip.py'), str(P / 'review' / out), *sp, f'cols={len(t)}', 'res=260'], check=True)
