"""Which weights keep the face when the skin is reduced: low_try.py. Every setting is reduced and measured against the detailed skin: angle between the shading normals over face and ears, distance, by region."""
import subprocess, os, json, sys
from geo import *
S = Mesh.load(P / 'work/skin.npz').p['Skin']; v, f = S[0], tri(S[1]); n = vnorm(v, f); ax = np.abs(v[:, 0]); fr = (n[:, 1] < .2)
REG = dict(face=fr & (v[:, 1] < -.07) & (v[:, 2] > 1.48) & (v[:, 2] < 1.63), brow=fr & (v[:, 1] < -.10) & (v[:, 2] > 1.585) & (v[:, 2] < 1.615) & (ax < .06), nose=fr & (ax < .026) & (v[:, 1] < -.11) & (v[:, 2] > 1.535) & (v[:, 2] < 1.585), mouth=fr & (ax < .036) & (v[:, 1] < -.11) & (v[:, 2] > 1.498) & (v[:, 2] < 1.532), ear=(ax > .078) & (v[:, 2] > 1.53) & (v[:, 2] < 1.595), skull=(v[:, 2] > 1.62))
hd_ = np.flatnonzero(v[:, 2] > 1.47); T_ = Tree(v, f); vis = np.zeros(len(v), bool)
for d in ((0, -1, 0), (.6, -.8, 0), (-.6, -.8, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0)): vis[hd_] |= ((n[hd_] @ np.array(d, float)) > .15) & ~np.isfinite(T_.ray(v[hd_] + n[hd_] * 5e-4, un(np.array(d, float)), .5)[0])
REG = {k: m & vis for k, m in REG.items()}
def measure(path):
    q = Mesh.load(path).p['Skin']; lv, lf = q[0], tri(q[1]); ln = vnorm(lv, lf); T = Tree(lv, lf); o = {}
    for k, m in REG.items():
        i = np.flatnonzero(m)[::3]; dd, j, p, _, _ = T.near(v[i], .05); t = lf[j]; a, b, c = lv[t[:, 0]], lv[t[:, 1]], lv[t[:, 2]]; ar = lambda x, y, z: np.linalg.norm(np.cross(y - x, z - x), axis=1); w = np.c_[ar(p, b, c), ar(p, c, a), ar(p, a, b)]; w /= w.sum(1)[:, None]; nn = un((ln[t] * w[..., None]).sum(1)); o[k] = (round(float(np.degrees(np.arccos(np.clip((nn * n[i]).sum(1), -1, 1))).mean()), 1), round(1e3 * float(dd.mean()), 2))
    return len(lf), o
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1); BASE_ = dict(hd=10., fc=26., brow=46., eye=60., mo=110., no=100., ear=28., tip=110.); QS = [{}] + [{k: round(float(x * np.exp(rng.normal(0, .18))), 1) for k, x in BASE_.items()} for _ in range(60)] if len(sys.argv) > 3 else [{}] + [dict(hd=round(float(rng.uniform(5, 12)), 1), fc=round(float(rng.uniform(8, 30)), 1), brow=round(float(rng.uniform(8, 60)), 1), eye=round(float(rng.uniform(40, 110)), 1), mo=round(float(rng.uniform(25, 80)), 1), no=round(float(rng.uniform(20, 70)), 1), ear=round(float(rng.uniform(10, 40)), 1), tip=round(float(rng.uniform(8, 14)), 1)) for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 40)]
    def one(a):
        i, q = a; z = f'work/tmp/low_try{i}.npz'; subprocess.run([sys.executable, str(P / 'scripts/low.py')], env=os.environ | dict(KQ=json.dumps(q), LOW=z, RED=f'work/tmp/red{i}.npz'), check=True, capture_output=True); c, o = measure(P / z); (P / z).unlink(); (P / f'work/tmp/red{i}.npz').unlink(); return 2 * o['face'][0] + o['brow'][0] + o['nose'][0] + 3. * o['mouth'][0] + .7 * o['ear'][0] + .5 * o['skull'][0], c, o, q
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, enumerate(QS)))
    for sc, c, o, q in [res[0]] + sorted(res[1:], key=lambda x: x[0])[:8]: print(round(sc, 1), c, o, json.dumps(q))
