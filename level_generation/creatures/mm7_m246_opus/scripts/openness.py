"""openness(): how much of each game triangle a player can see. Used by build_far.py and transfer_far.py."""
import numpy as np
from geo import V, T, L, F32, I32
def openness():
    """Share of each triangle's own pixels that are drawn, mean over the directions it faces (rest pose, front faces only)."""
    S, size = 1100, 2.3; at = (V.min(0) + V.max(0)) / 2; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) / 2; ar = np.linalg.norm(fn, axis=1); s = w = 0
    for el in (-50, -20, 5, 30, 60):
        for az in range(0, 360, 30):
            z, e = np.radians(az), np.radians(el); d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(r, d); fr = np.flatnonzero(fn @ d > .3 * ar); al = np.flatnonzero(fn @ d > 0); q = V - at; sc = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ d)]); img = np.full((S, S, 3), -1, 'f4'); zb = np.full((S, S), 1e9, 'f4'); k = np.arange(len(al)); L.raster(sc, F32(np.zeros_like(V)), I32(T[al]), F32(np.c_[k & 255, k >> 8, k * 0] / .30), len(al), img, zb, S, S)
            m = zb < 1e8; i = np.rint(img[..., 0][m]).astype(int) + 256 * np.rint(img[..., 1][m]).astype(int); c = np.bincount(al[i.clip(0, len(al) - 1)], minlength=len(T)) / np.maximum(fn @ d * (S / size) ** 2, 1e-9); s = s + np.where(np.isin(np.arange(len(T)), fr), np.minimum(c, 1), 0); w = w + np.isin(np.arange(len(T)), fr)
    return s / np.maximum(w, 1)
def inner():
    """Inner shell of the arm and shin plates: triangles that face the limb they sit on. The far LODs get reversed twins of the outer shell (line.py), so the inner one only costs
    triangles and tears holes into the outer one when both collapse together."""
    from geo import Bp, ix, PF; c = V[T].mean(1); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; out = np.zeros(len(T), bool)
    for keys, a, b in ((('Pauldron', 'Lame1', 'Lame2', 'Lame3'), 'B_L_UpperArm', 'B_L_Forearm'), (('Vambrace',), 'B_L_Forearm', 'B_L_Hand'), (('Greave.L',), 'B_L_Calf', 'B_L_Foot'), (('Greave.R',), 'B_R_Calf', 'B_R_Foot')):
        m = np.array([x.startswith(keys) and 'spikes' not in x for x in PF]); p, q = Bp[ix[a]], Bp[ix[b]]; t = np.clip((c - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = c - p - t[:, None] * (q - p); r /= np.linalg.norm(r, axis=1)[:, None] + 1e-12; k = m & ((n * r).sum(1) < -.25); out |= k; print('INNER', keys[0], int(k.sum()), 'of', int(m.sum()), 'not clear', int((m & (np.abs((n * r).sum(1)) < .25)).sum()))
    return out
