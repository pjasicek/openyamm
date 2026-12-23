"""bob_line.py <data.js old|new|both> <candidate.glb>: opus_wave/bob.py for this model: old, installed and candidate; then the head's up and side curve at 16 points."""
import json, sys; from pathlib import Path
C = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(C / 'opus_wave')); cand = Path(sys.argv[1]).resolve(); inst = Path(sys.argv[2]).resolve()
t = (C / 'opus_wave/viewer/data.js').read_text(); D = json.loads(t[t.index('DATA = ') + 7:].rstrip().rstrip(';')); e = next(c for c in D if c['id'] == 'mm7_m274'); R = C.parents[1]; L = []
for n, f in (('installed', inst), ('candidate', cand)): x = json.loads(json.dumps(e)); x['id'] = n; x['new']['url'] = '../' + str(f.relative_to(R)); L.append(x)
tmp = 'DATA = ' + json.dumps(L) + ';'; s = (C / 'opus_wave/bob.py').read_text(); a = "s=(C/'opus_wave/viewer/data.js').read_text()"; assert a in s; exec(s.replace(a, 's=tmp'))
import numpy as np
for n, f in (('installed', inst), ('candidate', cand)):
    Q, T = pose(f, 'Jog', 16); h = np.array([q['B_Head'] for q in Q])[:16]; H = h[:, 1].mean() / 100; print(n, 'up  ', ((h[:, 1] - h[:, 1].mean()) / H).round(1).tolist()); print(n, 'side', ((h[:, 0] - h[:, 0].mean()) / H).round(1).tolist())
