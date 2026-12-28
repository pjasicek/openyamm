"""actors_rows.patch: the proposed change of the three rows in assets_dev/worlds/mm8/models/actors.yml (nothing is applied): rows_patch.py <walk> <run> <sprint> <hit>"""
import subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; f = 'assets_dev/worlds/mm8/models/actors.yml'; a = (P.parents[2] / f).read_text().splitlines(True); b = a[:]; w, r, s, h = sys.argv[1:5]; mine = False; n = 0
for i, x in enumerate(a):
    if x.startswith('- descriptor:'): mine = a[i + 1].strip() == 'model: worlds/mm8/models/mm8_ratman.glb'
    if not mine: continue
    for k, v in (('stride_length: 1.867', 'stride_length: ' + w), ('run_stride_length: 3.438', 'run_stride_length: ' + r), ('sprint_stride_length: 4.3509', 'sprint_stride_length: ' + s), ('impact: 1.231', 'impact: ' + h), ('max_yaw_degrees: 45', 'max_yaw_degrees: 35'), ('max_pitch_degrees: 30', 'max_pitch_degrees: 20\n' + x[:len(x) - len(x.lstrip())] + 'min_pitch_degrees: -8'), ('- model: worlds/mm8/models/mm8_ratman_sword.glb', '- model: worlds/mm8/models/mm8_ratman_sword_opus.glb')):
        if x.strip() == k: b[i] = x.replace(k, v); n += 1
assert n == 21, n
t = P / 'work/tmp/actors_new.yml'; t.write_text(''.join(b)); d = subprocess.run(['diff', '-U1', '--label', 'a/' + f, '--label', 'b/' + f, str(P.parents[2] / f), str(t)], capture_output=True, text=True).stdout; (Path(sys.argv[5]).write_text(''.join(b)) if len(sys.argv) > 5 else 0); t.unlink()
(P / 'actors_rows.patch').write_text(d); print('rows patch:', n, 'lines')
