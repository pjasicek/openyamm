"""Spin of the upper arm and forearm about their own axes against their swing, per 1/30 s, both arms, all clips (after opus_wave/motion_trace/arm_spin.py, but on the clips' matrices).
armspin.py [clips.npz] [-v Clip:R ...]: worst frames per clip; -v prints every frame. hinge = turn of the elbow's bending plane about the upper arm; body = spin against the chest."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; a = sys.argv[1:]; c = np.load(a.pop(0) if a and a[0].endswith('.npz') else P / 'work/clips.npz'); N = [str(x) for x in np.load(P / 'work/rig.npz')['names']]; ix = {n: i for i, n in enumerate(N)}; u = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); V = a[1:] if a else []
def split(R, ax):                                      # step of a joint: spin about ax, swing across it
    D = np.einsum('fij,fkj->fik', R[1:], R[:-1]); w = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1); an = np.degrees(np.arccos(np.clip((np.trace(D, axis1=1, axis2=2) - 1) / 2, -1, 1))); w = u(w) * an[:, None]; s = (w * ax[:-1]).sum(1); return s, np.sqrt(np.maximum(0, an ** 2 - s ** 2))
for k in sorted({x.split('|')[0] for x in c.files}):
    if k == 'Dead': continue
    R, p = c[k + '|R'], c[k + '|p']
    for s in 'RL':
        U, F, H = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); ua, fa = u(F - U), u(H - F); bend = np.degrees(np.arccos(np.clip((ua * fa).sum(1), -1, 1))); po = u(np.cross(ua, fa)); g_ = lambda x: R[:, ix[f'B_{s}_{x}']]
        q = po[1:] - ua[1:] * (po[1:] * ua[1:]).sum(1)[:, None]; r = po[:-1] - ua[1:] * (po[:-1] * ua[1:]).sum(1)[:, None]; hinge = np.degrees(np.arctan2((np.cross(r, q) * ua[1:]).sum(1), (r * q).sum(1)))
        su, wu = split(g_('UpperArm'), ua); sf, wf = split(g_('Forearm'), fa); C = np.einsum('fji,fjk->fik', R[:, ix['B_Spine1']], g_('UpperArm')); sb, wb = split(C, np.einsum('fji,fj->fi', R[:, ix['B_Spine1']], ua)); sh, _ = split(g_('Hand'), fa); m = np.abs(su); over = (m > 6) & (m > wu); i = int(m.argmax()); j = int(np.abs(sf).argmax()); q_ = np.convolve(su, np.ones(3), 'valid') if len(su) > 2 else su; v = np.linalg.norm(np.diff(H, axis=0), axis=1) * 30
        print(f'{k:9}{s} upper arm: worst spin {su[i]:6.1f} (swing {wu[i]:5.1f}) at {(i + 1) / 30:.3f} s, worst 3 frames {np.abs(q_).max():5.1f}, against chest {np.abs(sb).max():5.1f}, frames spin>swing (>6): {[round((x + 1) / 30, 2) for x in np.flatnonzero(over)]} | forearm spin {sf[j]:6.1f} at {(j + 1) / 30:.3f} | hand top {v.max():.2f} m/s at {(v.argmax() + 1) / 30:.3f} | bend {bend.min():.0f}..{bend.max():.0f}')
        if f'{k}:{s}' in V:
            print('   f  time  bend |  upper spin swing | chest-spin swing | hinge | fore spin swing | hand spin | hand m/s | elbow xyz mm | wrist xyz mm')
            for f in range(1, len(R)): print(f'  {f:3d} {f / 30:.3f} {bend[f]:5.0f} | {su[f-1]:7.1f} {wu[f-1]:6.1f} | {sb[f-1]:7.1f} {wb[f-1]:6.1f} | {hinge[f-1]:6.1f} | {sf[f-1]:7.1f} {wf[f-1]:6.1f} | {sh[f-1]:6.1f} | {v[f-1]:5.2f} | {(F[f] * 1000).round().astype(int).tolist()} | {(H[f] * 1000).round().astype(int).tolist()}')
