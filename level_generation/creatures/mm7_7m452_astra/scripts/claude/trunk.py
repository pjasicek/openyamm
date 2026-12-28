"""trunk.py <rig> <bill> <clips>: width of the trunk in Standing 0 against the sprite at equal height. The native edges are read by hand from the bitmap at 8 times (work/tmp/nat8.png), because shaft, bracers and
shadow have the colours of tunic and belt; the model's parts are measured alone, without arms and weapon."""
from overlay import *
K8 = .00928 / 8; READ = [('back', 180, 'chest under the fleece', 440, 1690, 2010, ('Doublet', 'FleeceL', 'FleeceR')), ('back', 180, 'waist over the belt', 595, 1715, 1985, ('Doublet',)), ('back', 180, 'belt', 635, 1735, 2008, ('Belt',)), ('back', 180, 'skirt', 720, 1697, 2015, ('Skirt',)), ('back', 180, 'hem', 790, 1675, 2032, ('Hem',)), ('back', 180, 'fleece, outer edges', 270, 1667, 2055, ('FleeceL', 'FleeceR')),
    ('front', 0, 'chest', 400, 410, 700, ('Doublet',)), ('front', 0, 'hem', 790, 383, 743, ('Hem',)), ('front', 0, 'fleece, outer edges', 250, 378, 758, ('FleeceL', 'FleeceR')), ('side', -90, 'chest', 385, 945, 1248, ('Doublet', 'FleeceL')), ('side', -90, 'waist', 570, 1000, 1225, ('Doublet',)), ('side', -90, 'belt', 645, 1000, 1232, ('Belt', 'Buckle')), ('side', -90, 'hem', 790, 950, 1232, ('Hem',))]
for view_, az, nm, y8, a, b, parts in READ:
    z = (193 - (y8 / 8 + 8)) * .00928; r_ = fast.view_axes(az, 0)[0]; F_ = body.f[np.isin(body.tag, parts)]; q = v[F_]; ed = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]); z0, z1 = ed[:, 0, 2], ed[:, 1, 2]; i = (z0 - z) * (z1 - z) < 0; t = ((z - z0[i]) / (z1[i] - z0[i]))[:, None]; x = (ed[i, 0] * (1 - t) + ed[i, 1] * t) @ r_
    if nm == 'neck': x = x[np.abs(x - np.median(x)) < .12]
    n_ = (b - a) * K8 * 100; m_ = np.ptp(x) * 100 if len(x) else 0; print(f'{view_:6s}{nm:26s} z {z:.2f}  native {n_:5.1f}  model {m_:5.1f} cm  {100 * (m_ / n_ - 1):+4.0f} %')
