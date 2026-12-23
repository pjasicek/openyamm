"""bob_cand.py: opus_wave/bob.py and sway.py on original, installed and candidate (viewer_cand/data.js), then the head's up and side curve at 16 points in cm."""
import sys; from pathlib import Path; P = Path(__file__).resolve().parents[1]; W = P.parent / 'opus_wave'; sys.path.insert(0, str(W)); s = (W / 'bob.py').read_text(); a = "(C/'opus_wave/viewer/data.js')"; assert s.count(a) == 1; exec(compile(s.replace(a, "(C/'mm7_m246_opus/viewer_cand/data.js')"), 'bob', 'exec'))
P = Path(__file__).resolve().parents[1]; F = {'original': P / 'work/before_install/assets_source/worlds/mm7/models/mm7_m246.glb', 'installed': P / 'work/before_install_3/assets_source/worlds/mm7/models/mm7_m246.glb', 'candidate': P / 'work/cand3/mm7_m246.glb'}
for t, p in F.items(): rep(t, p, ['Standing', 'Walking', 'Jog', 'Sprint', 'Attack'])
for k in ('Walking', 'Jog', 'Sprint'):
    for t, p in F.items():
        q, T = pose(p, k, 16); h = np.array([f['B_Head'] for f in q])[:16] * 100
        for n, i in (('up', 1), ('side', 0)): c = h[:, i] - h[:, i].mean(); print(f'{k:8s}{t:10s}{n:5s}', ' '.join(f'{x:5.1f}' for x in c))
