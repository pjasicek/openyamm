"""src.py: LOD0 as the far levels read it: V, W (rig), FC faces, FN piece names, with uv, corner normals and sheet (Body or Head) of every face; from work/frozen, nothing else."""
import sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path[:0] = [str(H), str(H.parent)]
_g = np.load(P / 'work/frozen/rig.npz'); V, W = _g['v'].astype(float), _g['w'].astype(float); NM = [str(x) for x in _g['names']]; ix = {n: i for i, n in enumerate(NM)}; Bp, BR = _g['pos'].astype(float), _g['R'].astype(float); _pt = np.array([str(x) for x in _g['parts']])[_g['part']]
_t = np.argsort(-W, 1)[:, :4]; _w = np.take_along_axis(W, _t, 1); W = np.zeros_like(W); np.put_along_axis(W, _t, _w / _w.sum(1, keepdims=True), 1)
_b, _h = (np.load(P / f'work/frozen/geo_{k}.npz') for k in ('Body', 'Head')); _u = np.load(P / 'work/frozen/tuftuv.npz')
FC = np.concatenate([_b['f'], _u['f'], _h['f']]).astype(int); UV = np.concatenate([_b['uv'].reshape(-1, 3, 2), _u['uv'].reshape(-1, 3, 2), _h['uv'].reshape(-1, 3, 2)]); NR = np.concatenate([_b['n'].reshape(-1, 3, 3), _u['n'].reshape(-1, 3, 3), _h['n'].reshape(-1, 3, 3)]); SHEET = np.repeat(['Body', 'Head'], [len(_b['f']) + len(_u['f']), len(_h['f'])]); FN = np.concatenate([_b['lab'].astype(str), _pt[_u['f'][:, 0]], _h['lab'].astype(str)]).astype('U12')
CLP = np.load(P / 'work/frozen/clips.npz'); CLP = {k: CLP[k] for k in CLP.files}
_c = V[FC].mean(1); _k = (FN == 'Head') & (_c[:, 2] > 1.71) & (_c[:, 2] < 1.87) & (np.abs(_c[:, 0]) > np.where(_c[:, 2] < 1.8, .0865, .0865 - (_c[:, 2] - 1.8) * .2)); FN[_k & (_c[:, 0] > 0)] = 'Ear.L'; FN[_k & (_c[:, 0] < 0)] = 'Ear.R'      # the ears by themselves, they are the first to go otherwise
