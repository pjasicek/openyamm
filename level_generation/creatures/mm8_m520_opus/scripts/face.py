# run inside sculpt.py: the face, on the skin after the body strokes. Heights: crown 1.79, brow 1.70, eye 1.661, nose tip 1.585, mouth 1.54, chin 1.48
x, y, z = v.T; hw_ = ss(.5, .9, hd)
# the skull: a high round dome instead of the flat top, narrower above the ears
q_ = v - [0, -.085, 1.695]; rq = np.linalg.norm(q_ / np.c_[np.full(len(v), .096), np.where(q_[:, 1] < 0, .128, .121), np.full(len(v), .112)], axis=1); tg = [0, -.085, 1.695] + q_ / np.maximum(rq, .2)[:, None]; k = (ss(1.700, 1.750, z) * hw_)[:, None]; v = v + (tg - v) * k; v = smooth(v, E, 40, .5, ss(1.70, 1.715, v[:, 2]) * hw_)
out = np.linalg.norm((v - [0, -.21, 1.661]) * [1 / .062, 0, 1 / .030], axis=1); front = (v[:, 1] < -.13) & (hw_ > .5)
# the ground round the eye without the old eye corners, and the root of the nose joined to the pouch
v = smooth(v, E, 200, .5, front * ss(1.0, 1.25, out) * ss(1.60, 1.625, v[:, 2] + .25 * np.clip(np.abs(v[:, 0]) - .02, 0, .05)) * ss(1.735, 1.71, v[:, 2])); v = smooth(v, E, 90, .5, front * np.exp(-((v[:, 0] / .030) ** 2 + ((v[:, 2] - 1.628) / .012) ** 2)) * (out > 1.0)); 
rd = np.interp(v[:, 2], [1.580, 1.592, 1.612, 1.632, 1.646], [-.2445, -.2435, -.2355, -.2265, -.2215]) + .021 * (np.abs(v[:, 0]) / np.interp(v[:, 2], [1.59, 1.62, 1.645], [.0185, .0165, .020])) ** 2.4; en = ss(1.585, 1.598, v[:, 2]) * ss(1.6385, 1.631, v[:, 2]) * front * (np.abs(v[:, 0]) < .035); v[:, 1] -= np.maximum(v[:, 1] - rd, 0) * en; v = smooth(v, E, 14, .5, front * (np.abs(v[:, 0]) < .034) * ss(1.592, 1.602, v[:, 2]) * ss(1.6400, 1.634, v[:, 2])); setup()
keep = ss(.95, 1.25, np.linalg.norm((v - [0, 0, 1.661]) * [1 / .052, 0, 1 / .022], axis=1))
def fs(q, *a, **k): stroke(q, *a, lim=(-.2, .3), **k)
# brow: one heavy ridge from temple to temple, lowest in the middle, hanging over the lid
fs(('F', (-.078, 1.688), (-.045, 1.7015), (0, 1.6965), (.045, 1.7015), (.078, 1.688)), (15, 19, 19, 19, 15), (9, 17, 16, 17, 9), both=False, end=.2); fs(('F', (-.06, 1.726), (0, 1.722), (.06, 1.726)), 12, (3, 6, 3), G, both=False)
# frown folds and forehead lines, uneven
fs(('F', (-.055, 1.738), (-.02, 1.735), (.02, 1.739), (.058, 1.742)), 5, (2, 3, 3, 2), G, both=False); fs(('F', (-.045, 1.752), (0, 1.749), (.040, 1.754)), 4.5, 2.4, G, both=False); fs(('F', (.012, 1.708), (.014, 1.728)), 4, 2.5, G)
# nose: straight strong bridge up to the lid, broad wings
fs(('F', (.019, 1.628), (.021, 1.608), (.026, 1.592)), 6, (3, 3.5, 2), G); fs(('F', (.027, 1.584),), 11, 3.5); fs(('F', (.036, 1.594), (.038, 1.580), (.034, 1.572)), 3.6, 2.4, G)
# cheek bones, pouch lines under the eye, folds to the mouth
fs(('F', (.045, 1.612), (.070, 1.622), (.088, 1.632)), (16, 20, 16), (4, 7, 4)); fs(('F', (.012, 1.628), (.035, 1.6255), (.062, 1.640)), 4.5, (3, 4, 2), G); fs(('F', (.030, 1.6165), (.050, 1.619), (.070, 1.632)), 4, (1.5, 2.5, 1.5), G)
fs(('F', (.036, 1.588), (.050, 1.565), (.058, 1.535)), (7, 8, 7), (3, 6, 3), G); fs(('F', (.050, 1.590), (.064, 1.565)), 12, 4); fs(('F', (.064, 1.600), (.074, 1.565), (.070, 1.530)), 11, 3.5, G); fs(('F', (.057, 1.527), (.055, 1.510)), 6, 2.4, G)
for a, b in (((.066, 1.664), (.084, 1.672)), ((.067, 1.657), (.086, 1.656)), ((.065, 1.651), (.082, 1.641))): fs(('F', a, b), 3.4, 2.2, G)
# mouth: broad full lips, corners drawn down; chin with a cleft and a fold over it
fs(('F', (0, 1.5475), (.020, 1.5480), (.040, 1.5430)), (7.5, 7.5, 5), (3, 3, 1)); fs(('F', (0, 1.532), (.020, 1.5315), (.036, 1.5360)), (8, 8, 5), (4, 4, 1)); fs(('F', (.044, 1.541), (.052, 1.532)), 4, 3, G); fs(('F', (-.03, 1.518), (0, 1.5155), (.03, 1.518)), 6, (3, 5, 3), G, both=False); fs(('F', (.014, 1.497),), 18, 5); fs(('F', (0, 1.503), (0, 1.487)), 5, 2.6, G, both=False); fs(('F', (0, 1.570), (0, 1.556)), 3.6, 1.8, G, both=False)
# jaw and neck: slack old skin
fs(('F', (.066, 1.520), (.080, 1.545)), 18, 4); D *= keep * np.where(hw_ > .3, 1, 1); commit(2, .3, hw_ * keep); fs(('P', (.02, -.150, 1.468), (.03, -.125, 1.455)), 6, 3, G); commit(1, .3, hw_ * keep)
