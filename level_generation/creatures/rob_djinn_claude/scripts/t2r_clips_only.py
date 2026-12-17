"""T2R goatee split gate: clips_unchanged.py's comparison split by part, for a copy whose geometry changes by design:
clips (every channel's target, interpolation, input and output bytes), skin (joints, inverse bind matrices), and per
mesh whether POSITION/JOINTS_0/WEIGHTS_0 and triangles are byte-identical.
Usage: t2r_clips_only.py <base glb> <copy glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa' / 'scripts'))
import clips_unchanged as cu  # noqa: E402

a0, s0, m0 = cu.signature(sys.argv[1])
a1, s1, m1 = cu.signature(sys.argv[2])
same_clips = set(a0) == set(a1) and all(a0[k] == a1[k] for k in a0)
print(f'clips: {len(a0)} clips, {sum(len(v) for v in a0.values())} channels:', 'IDENTICAL' if same_clips else 'DIFFERENT')
print('skin joints and inverse bind matrices:', 'IDENTICAL' if s0 == s1 else 'DIFFERENT')
for name in m0:
    print(f'mesh {name}:', 'identical' if m0[name] == m1.get(name) else 'changed')
sys.exit(0 if same_clips and s0 == s1 else 1)
