"""Right hand, after Review 2 at STOP A2: the hand slides along its palm toward the handle (crossbow and hand keep their directions), the wood comes to rest in the crook between palm and fingers, then fingers and
thumb close again. grip_shift.py <mm along the palm:place on the handle mm,...> [write] : tries the shifts, writes the last one with `write`. Start from the grip of STOP A2 (work/backup/grip_a2.json).
Result 2026-12-24: 20 mm does not work (the stock meets the root of the first finger; with the hand 20 mm further out on the handle the little finger closes past its end, 23 to 30 mm of air); 10 mm closes all
fingers, but the triangle between thumb and palm grows. The grip of STOP A2 stays."""
import sys, json
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import grip_right as GR
from grip_right import *
G0 = json.loads((P / 'work/backup/grip_a2.json').read_text())['R']; M0, p0 = np.array(G0['R']), np.array(G0['p'])
def place_(sh, gh=GH, *_):
    off = HC + HA * gh; at = p0 + M0 @ (HC + HA * GH) + np.array([sh, 0, 0]); at[2] = 0; return M0, off, at
GR.place = place_; GR.A0 = -12
def one(x):
    b = GR.fist((x[0] / 1e3, x[1] / 1e3, 0.), True); return b, (GR.thumb(b) if b[0] < 1e9 else None)
if __name__ == '__main__':
    S = [tuple(map(float, x.split(':'))) for x in ARGS[0].split(',')]
    with Pool(min(len(S), 9)) as Q: R_ = Q.map(one, S, 1)
    for s, (b, t) in zip(S, R_): print('shift', s, 'cost', round(b[0], 1), 'depth mm', round(1e3 * b[2], 1), 'was', round(1e3 * float((p0 + M0 @ (HC + HA * GH))[2]), 1), b[4], 'thumb', t)
    if 'write' in ARGS:
        b, t = R_[-1]; M, off, at = place_(*b[1]); ang = b[3]; ang[0] = t[1][3:]; J['R'] = dict(p=(at + m * b[2] - M @ off).tolist(), R=M.tolist(), curl=ang.tolist(), thumb=[float(x) for x in t[1][:3]]); OUT.write_text(json.dumps(J, indent=1))
