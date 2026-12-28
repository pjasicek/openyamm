"""arrow_over.py: how far the live arrow stands past the bow's grip at full draw, and its length"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from ren import *
g = G('', P / 'work/cand/mm7_m214.glb'); v, f, n, j, w = geom(g); nm = [g.n[i]['name'] for i in g.j['skins'][0]['joints']]; ib = g.acc(g.j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); t, W = g.world('Attack'); k = np.array(j)[np.arange(len(v)), w.argmax(1)] == nm.index('Arrow')
for q in (24, 28, 31, 32):
    A = np.array([W[x][q] for x in nm]) @ ib; m = np.einsum('vk,vkab->vab', w[k], A[j[k]]); x = np.einsum('vab,vb->va', m[:, :3], np.c_[v[k], np.ones(k.sum())]); c = x.mean(0); d = np.linalg.svd(x - c, full_matrices=False)[2][0]; s = (x - c) @ d; b = (W['Bow'][q][:3, 3] - c) @ d; nk = (W['BowNock'][q][:3, 3] - c) @ d; tip = s.max() if abs(s.max() - nk) > abs(s.min() - nk) else s.min(); print('frame', q, 'length cm', round(np.ptp(s) * 100, 1), 'tip past the bow bone cm', round(abs(tip - b) * 100 * np.sign((tip - b) * (b - nk)), 1))
