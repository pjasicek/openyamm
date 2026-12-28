"""detailed.png: the mesh for the bake beside the game mesh, plain grey, Standing 0"""
import sys
sys.argv = sys.argv[:1]
from posed import *
def main():
    G = {k: dict(np.load(P / f'work/c/{n}.npz')) for k, n in (('detailed', 'high'), ('game', 'M440'))}; p, r = clip('Standing'); H = p[0][J.index('B_Head')] * 1000; rows = []
    jobs = [(0, [0, 740, 100], 1650), (45, [0, 740, 100], 1650), (90, [0, 740, 100], 1650), (180, [0, 740, 100], 1650)]; near = [(35, H + [0, 0, 60], 520), (90, H + [0, -20, 0], 620), (20, p[0][J.index('B_R_Hand')] * 1000, 420), (60, p[0][J.index('B_L_Hand')] * 1000 + [0, -40, 0], 420), (-60, p[0][J.index('B_R_Foot')] * 1000 + [0, 120, 0], 620), (20, [0, 900, 100], 800), (180, [0, 760, 0], 800), (20, [150, 1230, 150], 520)]
    for jj, sz in ((jobs, (620, 640)), (near[:4], (620, 560)), (near[4:], (620, 560))):
        for k in ('detailed', 'game'):
            d = G[k]; v = pose(d, 'Standing', 0); n = fit.turned(d['n'], d['j'], d['w'], r[0]) if 'n' in d else None; ims = []
            for az, c, w in jj: im = draw(v, d['f'], az, A(c, float), w, sz, nrm=n); ImageDraw.Draw(im).text((8, 6), f'{k}, {len(d["f"]):,} triangles', fill=(40, 40, 40)); ims.append(im)
            rows.append(ims)
    s = Image.new('RGB', (620 * 4, sum(q[0].height for q in rows))); y = 0
    for q in rows:
        for x, im in enumerate(q): s.paste(im, (620 * x, y))
        y += q[0].height
    s.save(P / 'review/claude/detailed.png'); print(s.size)
main()
