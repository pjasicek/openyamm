"""actors_rows.patch: the three rows of the ether knight with the new strides, hit time and sword socket, as a diff against the live actors.yml (read only)."""
import re, subprocess
import gearlib as SW
from geo import *
A = P.parents[2] / 'assets_dev/worlds/mm8/models/actors.yml'; L = A.read_text().splitlines(True); N = list(L); V = np.vstack([v for k, (v, f, c) in SW.LO.p.items()]); b = V[V[:, 1] > .16]; m = [0., round(float((b[:, 1].min() + b[:, 1].max()) / 2), 4), 0.]; print('blade', b.min(0).round(4), b.max(0).round(4), 'socket', m)
SUB = [(r'(\s+max_yaw_degrees: ).*', '25'), (r'(\s+max_pitch_degrees: ).*', '10'), (r'(\s+stride_length: ).*', '1.8213'), (r'(\s+run_stride_length: ).*', '2.876'), (r'(\s+sprint_stride_length: ).*', '4.4051'), (r'(\s+impact: )1\.06$', '0.70'), (r'(\s+attack_ranged: \{impact: )1\.06', '0.70'), (r'(\s+sword: \{node: Sword, offset: )\[[^]]*\]', str(m)), (r'(.*worlds/mm8/models/)mm8_m604_sword\.glb', 'mm8_m604_sword_opus.glb')]
st = [i for i, x in enumerate(L) if x.startswith('- descriptor: Ether Knight')] ; n = 0
for a in st:
    e = next((i for i in range(a + 1, len(L)) if L[i].startswith('- descriptor')), len(L))
    for i in range(a, e):
        for p, r in SUB:
            q = re.sub('^' + p, lambda k: k.group(1) + r, N[i].rstrip('\n')) + '\n'
            if q != N[i]: N[i] = q; n += 1
for a in reversed(st):      # the look goes less far down than up (look_sweep.py: the jaw met the left shoulder in Attack)
    e = next((i for i in range(a + 1, len(L)) if L[i].startswith('- descriptor')), len(L)); i = next(i for i in range(a, e) if 'max_pitch_degrees' in N[i]); assert not any('min_pitch' in x for x in N[a:e]); N[i] += re.match(r'\s+', N[i]).group(0) + 'min_pitch_degrees: -4\n'; n += 1
rel = 'assets_dev/worlds/mm8/models/actors.yml'; o = P / 'actors_rows.patch'; T = P / 'work/tmp/actors_new.yml'; T.write_text(''.join(N)); o.write_text(subprocess.run(['diff', '-u', '--label', 'a/' + rel, '--label', 'b/' + rel, str(A), str(T)], capture_output=True, text=True).stdout); print(len(st), 'rows', n, 'lines changed', o)
