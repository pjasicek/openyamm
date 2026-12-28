"""reduce_two.py job.npz (pymeshlab): head and body of the skin half, one after the other, each with its own budget and its own weights (the filter stretches the weights of a run to one range, so one run for both starves whichever part has the smaller ones). In: v, f, q, split (height), nb, nh; out: rv, rf"""
import sys, numpy as np, pymeshlab as ml
d = dict(np.load(sys.argv[1])); v, f, q = d['v'], d['f'], d['q'].astype(float); cut = float(d['split'])
for part, n in (('body', int(d['nb'])), ('head', int(d['nh']))):
    s = ml.MeshSet(); z = v[f].mean(1)[:, 2]; mine = (z > cut) if part == 'head' else (z <= cut); w = q.copy(); s.add_mesh(ml.Mesh(v * 1000., f, v_scalar_array=w, f_scalar_array=mine.astype(float))); s.compute_selection_by_condition_per_face(condselect='fq > 0.5')
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=n, qualitythr=.35, preserveboundary=False, boundaryweight=6., preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=True, autoclean=False, selected=True)
    m = s.current_mesh(); print(part, mine.sum(), '->', n, 'mesh', m.face_number(), flush=True); nv = m.vertex_matrix() / 1000.; f = m.face_matrix(); q = m.vertex_scalar_array().copy(); v = nv
np.savez(sys.argv[1], rv=v, rf=f)
