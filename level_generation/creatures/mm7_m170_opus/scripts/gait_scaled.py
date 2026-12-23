"""gait_scaled.py <glb> [walk stride] [run stride] [scale]: the shared gait_gate.py with the new scale (it reads the scale from the installed rows; the new body is drawn in larger metres)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared/postprocess')); import gait_gate as G
glb, w, r, s = (sys.argv[1:] + [None] * 4)[:4]; w, r, s = w or '1.46', r or '1.87', float(s or 97.0); plain = G.bindings
def bindings(*a):
    actors, mine = plain(*a)
    for x in mine: x['scale'] = s
    return actors, mine
G.bindings = bindings; sys.argv = ['gait_gate.py', '--world', 'mm7', '--model', 'mm7_m170.glb', '--candidate', glb, '--set', 'walking=Walk', '--set', 'run=Run', '--set', f'stride_length={w}', '--set', f'run_stride_length={r}']; sys.exit(G.main())
