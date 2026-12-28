"""reduce.py in.npz : quadric reduction (pymeshlab, run with claude_shared/meshlab_venv) of several meshes; arrays <name>|v, <name>|f, <name>|q (vertex quality, bigger = keep), <name>|n (target, boundary weight) -> in place as <name>|rv, <name>|rf"""
import sys, numpy as np, pymeshlab as ml
d = dict(np.load(sys.argv[1])); 
for n in sorted({k.split('|')[0] for k in d}):
    s = ml.MeshSet(); s.add_mesh(ml.Mesh(d[n + '|v'] * 1000., d[n + '|f'], v_scalar_array=d[n + '|q'].astype(float))); s.meshing_remove_duplicate_vertices(); t, b = d[n + '|n']
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(t), qualitythr=.35, preserveboundary=b < 0, boundaryweight=max(abs(float(b)), .1), preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=bool(np.ptp(d[n + '|q']) > 1e-6), autoclean=True); m = s.current_mesh(); d[n + '|rv'], d[n + '|rf'] = m.vertex_matrix() / 1000., m.face_matrix(); print(n, len(d[n + '|f']), '->', m.face_number())
np.savez(sys.argv[1], **d)
