"""head_thin.py (claude_shared/meshlab_venv) <in.npz v f w tris> <out.npz>: quadric thinning with weights per vertex (more = keep), normals protected"""
import sys, numpy as np, pymeshlab as ml
z = np.load(sys.argv[1]); s = ml.MeshSet(); s.add_mesh(ml.Mesh(z['v'].astype(float), z['f'].astype('i4'), v_scalar_array=z['w'].astype(float)))
s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(z['tris']), qualitythr=.35, preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=True, autoclean=False)
m = s.current_mesh(); v, f = m.vertex_matrix(), m.face_matrix(); u, i = np.unique(f, return_inverse=True); np.savez(sys.argv[2], v=v[u], f=i.reshape(-1, 3)); print('thin', len(z['f']), '->', len(f))
