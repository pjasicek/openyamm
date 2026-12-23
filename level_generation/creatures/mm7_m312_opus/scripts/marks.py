"""Landmarks of her face laid on the front master: MakeHuman vertex -> master pixels from the middle line (x) and from the top (y). body.py warps the face with them."""
import numpy as np, math
MARK = {
 # upper lid margin, from the inner to the outer corner, then the lower one
 'up': {7768: (58.5, 479.5), 6841: (66.5, 467.3), 6838: (77, 459.5), 6785: (89, 456.4), 6784: (101, 455.8), 6790: (113.5, 458.4), 6793: (122, 461.8), 6799: (130.5, 468), 6805: (135, 474)},
 'low': {6837: (57.5, 486), 6834: (68, 490.3), 6831: (78, 491.7), 6828: (89, 492.4), 6825: (101, 491.9), 6820: (112.5, 489.8), 6817: (122, 487), 6814: (132, 480.5)},
 # crease of the upper lid, the bag under the eye, the brow
 'free': {6856: (51, 485), 6842: (62, 460.5), 6840: (75, 449.8), 6789: (89, 445), 6788: (102, 444.5), 6792: (115.5, 448.6), 6798: (134.5, 461.5), 6869: (150, 478),
  # upper lip border with the bow, corners, lower lip border
  466: (0, 621), 7219: (17, 615.5), 7216: (27, 616.5), 7211: (38, 620.5), 11956: (49, 625), 7170: (59, 627), 7171: (68, 628.5), 7168: (75, 628),
  474: (0, 643), 7228: (18, 642), 7227: (28, 641), 7226: (37, 640), 11964: (46, 639), 7179: (58, 634.5), 7185: (78, 628.5), 7182: (81, 628), 7163: (80, 631),
  494: (0, 642.5), 7243: (18, 642), 7237: (37, 641), 7232: (55, 640), 496: (0, 664), 7245: (20, 663.5), 7239: (39, 659), 7166: (55, 651.5), 492: (0, 672), 7241: (20, 671), 7235: (39, 667),
  # nose: tip and wings stay near, the base a little higher
  302: (0, 555), 312: (0, 573), 317: (0, 580), 343: (0, 588), 7098: (49, 552), 7057: (53, 567), 7119: (50, 576), 5342: (0, 606),
  # held
  6999: (152, 411), 6981: (125, 398), 639: (0, 543), 724: (0, 690), 7446: (19, 690), 7600: (78, 690), 11776: (106, 684), 11770: (118, 652), 7347: (114, 628), 11667: (105, 557), 7605: (142, 510), 7608: (151, 517), 11701: (50, 516), 11863: (36, 520), 6964: (163, 476), 8888888: None}}
MARK['free'].pop(8888888)
# from the lid crease up to the brow as one soft slope: vertex columns and their heights
SLOPE = [((6840, 6877, 6933, 6950, 6956), (440, 431, 422, 412)), ((6789, 6874, 6930, 6947, 6953), (436, 427, 417, 407)), ((6788, 6873, 6929, 6946, 6952), (436, 426, 416, 406)), ((6792, 6875, 6931, 6948, 6954), (440, 430, 420, 410)), ((6798, 6876, 6932, 6949, 6955), (451, 441, 431, 420))]
def warp(v, FX, FZ, eye, R):
    """eye: centre of her left eyeball, R its radius"""
    from scipy.interpolate import RBFInterpolator
    ids, tgt, CR = [], [], {}
    for g in ('up', 'low', 'free'):
        for i, (x, y) in MARK[g].items():
            t = v[i].copy(); t[0] = FX(x) if x else v[i, 0]; t[2] = FZ(y)
            if g != 'free': q = R ** 2 - (t[0] - eye[0]) ** 2 - (t[2] - eye[2]) ** 2; t[1] = eye[1] - math.sqrt(max(q, 0)) - .0011
            elif i in (6842, 6840, 6789, 6788, 6792, 6798): q = R ** 2 - (t[0] - eye[0]) ** 2 - (t[2] - eye[2]) ** 2; t[1] = min(eye[1] - math.sqrt(max(q, 0)) - .0060, v[i, 1]); CR[i] = t
            ids.append(i); tgt.append(t)
    for col, ys in SLOPE:
        a, b = CR[col[0]], v[col[-1]] + [0, .0065, 0]
        for k, (i, y) in enumerate(zip(col[1:], ys)):
            u = (k + 1) / 4; t = v[i].copy(); t[2] = FZ(y); t[1] = a[1] * (1 - u) + b[1] * u - .0026 * 4 * u * (1 - u); ids.append(i); tgt.append(t)
    ids = np.array(ids); tgt = np.array(tgt); S = v[ids]; E = tgt - S; far = []                                  # a frame of still points round the face
    for a in np.linspace(0, 2 * math.pi, 40, endpoint=False): far += [[.118 * math.sin(a) * k, FZ(545) + .105 * math.cos(a) * k] for k in (1., 1.25, 1.6)]
    A = np.vstack([S[:, [0, 2]], S[:, [0, 2]] * [-1, 1], np.array(far)]); B = np.vstack([E, E * [-1, 1, 1], np.zeros((len(far), 3))]); _, u = np.unique((A * 2e4).round(), axis=0, return_index=True); f = RBFInterpolator(A[u] * 100, B[u], kernel='thin_plate_spline', smoothing=1e-4, neighbors=None)
    w = np.clip((-.02 - v[:, 1]) / .07, 0, 1); w = w * w * (3 - 2 * w); k = (w > 0) & (np.abs(v[:, 0]) < .19) & (v[:, 2] > FZ(800)); d = np.zeros_like(v); d[k] = f(v[k][:, [0, 2]] * 100) * w[k][:, None]; print('marks', len(ids), 'moved mm max', (np.linalg.norm(E, axis=1).max() * 1000).round(1), {int(i): (e * 1000).round(1).tolist() for i, e in zip(ids, E) if np.linalg.norm(e) > .009}); return v + d
