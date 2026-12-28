"""look_turn.py [glb]: head turned to every corner of the look limits (yaw 20, pitch 8, neck and head share the turn as in game/fx/ActorModelAim.h) in the middle of the clips, read from the GLB -> review/stopB/clay/look_<clip>.png and numbers.
claude_shared/look_check.py is not used: it shows the first picture of a clip only, and in Blender 5.3 all clips gave the same file."""
import sys, os; YAW = int(os.environ.get("YAW", 20))
from oldglb import *
from scipy.spatial import cKDTree
from pathlib import Path
import rast
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = Glb(sys.argv[1] if len(sys.argv) > 1 else P / 'export/clay.glb'); N = [G.N[i]['name'] for i in G.sk['joints']]; g = np.load(P / 'work/rig.npz'); Y = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); Y0 = Y(G.V); q = cKDTree(g['v']).query(Y0)[1]; part = np.array([str(x) for x in g['parts']])[g['part'][q]]; col = np.array(g['col'])[g['part'][q]][G.F[:, 0]]; own = np.array(N)[G.J[np.arange(len(G.V)), G.W.argmax(1)]]
kids = lambda i: [i] + [k for c in G.N[i].get('children', []) for k in kids(c)]; ID = {x.get('name'): i for i, x in enumerate(G.N)}; S = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)      # Z up -> glTF
H = np.c_[G.V, np.ones(len(G.V))]; E = np.unique(np.sort(np.vstack([G.F[:, [0, 1]], G.F[:, [1, 2]], G.F[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(Y0[E[:, 0]] - Y0[E[:, 1]], axis=1); ne = np.isin(own, ['B_Neck', 'B_Head', 'B_Spine2'])[E].all(1) & (part[E] == 'Skin').all(1) & (L0 > .008) & (Y0[E].mean(1)[:, 2] < 1.50); hd = np.isin(part, ['Tusk.L', 'Tusk.R', 'Goatee', 'SideHorn.L', 'SideHorn.R']) | ((own == 'B_Jaw') & (part == 'Skin')); bd = (part == 'Skin') & np.isin(own, ['B_Spine2', 'B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle', 'B_L_UpperArm', 'B_R_UpperArm', 'B_L_UpperArmTwist', 'B_R_UpperArmTwist'])
def turned(clip, t, yaw, pitch):
    M = {k: v.copy() for k, v in G.pose(clip, t).items()}; y, p = np.radians([yaw, pitch]); T = Ro.from_rotvec([0, 0, y]) * Ro.from_rotvec([-p, 0, 0]); h = S @ Ro.from_rotvec(T.as_rotvec() / 2).as_matrix() @ S.T
    for j in ('B_Neck', 'B_Head'):
        o = M[ID[j]][:3, 3].copy(); A = np.eye(4); A[:3, :3] = h; A[:3, 3] = o - h @ o
        for k in kids(ID[j]): M[k] = A @ M[k]
    Q = np.stack([M[k] for k in G.sk['joints']]) @ G.IB; return Y((np.einsum('vkab,vb->vka', Q[G.J], H) * G.W[..., None]).sum(1)[:, :3]), Y(M[ID['B_Head']][:3, 3])
for clip, ts in (('Standing', (0, 1.)), ('Walking', (0, .2, .4)), ('Attack', (.4667, .7333, .9)), ('Cast', (.8,)), ('Fidget', (.55, 1.1))):
    C = []
    for t in ts:
        for yaw, pit in ((0, 0), (YAW, 8), (-YAW, 8), (YAW, -8), (-YAW, -8)):
            X, h = turned(clip, t, yaw, pit); f = G.F[bd[G.F].all(1)]; tr = X[f]; n = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); c = tr.mean(1); d, i = cKDTree(c).query(X[hd], 6); s = ((X[hd][:, None] - c[i]) * n[i]).sum(2); dp = np.where((s < -.003).all(1) & (d[:, 0] < .06), -s.max(1), 0); st = (np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / L0)[ne]
            print(f'{clip:9s} {t:.2f} yaw {yaw:4d} pitch {pit:4d} | neck edges x{st.min():.2f}..x{st.max():.2f} | inside the body: {(dp > 0).sum():3d} pts {dp.max() * 100:.1f} cm {sorted(set(part[hd][dp > 0]))}'); im = (np.clip(rast.view(X, G.F, col, yaw, 0, tuple(h + [0, 0, -.02]), .62, 420, wh=1., ss=2)[:, :, :3], 0, 1) * 255).astype('u1'); im = Image.fromarray(im); ImageDraw.Draw(im).text((4, 3), f'{clip} {t:.2f}s  {yaw},{pit}', fill=(255, 255, 0)); C.append(np.asarray(im) / 255.)
    rast.sheet(C, 5, P / f'review/stopB/clay/look_{clip}.png')
