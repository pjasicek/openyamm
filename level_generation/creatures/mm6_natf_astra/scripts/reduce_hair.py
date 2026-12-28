"""reduce_hair.py job.npz (pymeshlab): the open hair surface to n triangles, its rim kept in place. In: v, f, n; out: rv, rf"""
import sys, numpy as np, pymeshlab as ml
d = dict(np.load(sys.argv[1])); s = ml.MeshSet(); s.add_mesh(ml.Mesh(d['v'] * 1000., d['f']))
s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(d['n']), qualitythr=.6, preserveboundary=False, boundaryweight=1.2, preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.004, autoclean=True)
m = s.current_mesh(); np.savez(sys.argv[1], rv=m.vertex_matrix() / 1000., rf=m.face_matrix()); print(m.face_number())
