"""far_line.py <glb> [write]: which faces of the far levels are seen from behind through a rim (same rays as far_gate.py, every second frame). With `write`: the list that glb.py gives a lining (the same face the other way round)
-> work/claude/lod/line_<i>.npy"""
import sys, os
GLB = sys.argv[1]; WRITE = 'write' in sys.argv; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'far_gate.py')).read().split("if __name__=='__main__':")[0]
sys.argv = [sys.argv[0], GLB]; exec(compile(src.replace("bad+=[(az,el,(o[k]+d*z[k,2]).round(3).tolist()) for k in back[m]]", "bad+=h[back[m]].tolist()"), os.path.abspath(__file__), 'exec'))
def one(a): n, c, i = a; r, b = look(posed(ME[n], c, i), ME[n]['f']); return r, b
if __name__ == '__main__':
    for l in (1, 2, 3):
        n = f'Goblin_LOD{l}'; J = [(n, c, i) for c in CLIPS for i in range(0, len(POSE[c]), 2)]
        with get_context('fork').Pool(8) as p: R = p.map(one, J, chunksize=4)
        rays = sum(r for r, _ in R); h = np.bincount([k for _, b in R for k in b], minlength=len(ME[n]['f'])); o = np.argsort(-h); left = h.sum() - np.cumsum(h[o]); k = int(np.argmax(left <= rays * 1.1e-5)) + 1; q = np.load(W / f'lod/lod{l}.npz'); from collections import Counter
        print(n, 'rays', rays, 'through', h.sum(), 'faces hit', (h > 0).sum(), 'lining needed', k, dict(Counter(q['part'][o[:k]].tolist()).most_common(12)) if h.max() and o[:k].max() < len(q['f']) else '', flush=True)
        if WRITE: np.save(W / f'lod/line_{l}.npy', np.sort(o[:k]))
