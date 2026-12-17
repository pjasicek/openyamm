"""tools/build_actor_lods.generate with own LOD ratios (its CLI has none): the feathered wings stop collapsing near 2,900
triangles, so the default 0.18/0.06 tail gives equal LOD2/LOD3. On failure prints the counts from the failing frame.
Args: <lod0 glb> <out glb> <mesh node> [r1 r2 r3]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/tools')
from pathlib import Path
import build_actor_lods as B
a = sys.argv[sys.argv.index('--') + 1:]
r = tuple(float(x) for x in a[3:6]) if len(a) > 3 else (0.5, 0.18, 0.06)
try:
    B.generate(Path(a[0]), Path(a[1]), a[2], ratios=r, max_influences=4)
    print('LODOK')
except ValueError as e:
    tb = e.__traceback__
    while tb.tb_next: tb = tb.tb_next
    print('LODFAIL', e, 'counts', tb.tb_frame.f_locals.get('counts'))
