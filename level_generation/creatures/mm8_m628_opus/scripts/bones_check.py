"""Points of the MM6 skeleton's panel on the real mesh, every frame: bone groups through each other, sideways bend and pitch of the wrists, distance of radius and ulna along the forearm, heel height at lift-off, string through the bow arm. bones_check.py [clip ...]"""
import sys
CLIPS = sys.argv[1:] or ['Attack', 'Hit', 'Death', 'Walk', 'Run', 'Standing', 'Fidget']; sys.argv = [sys.argv[0], 'none']
import numpy as np
import builtins
src = open(__file__.replace('bones_check.py', 'panel.py')).read().rsplit('main()', 1)[0]; exec(compile(src, 'panel.py', 'exec'))
TR = ('Bone.ribs', 'Bone.breast', 'Bone.spine'); ARM = ('Bone.humerus.L', 'Bone.ulna.L', 'Bone.radius.L', 'Bone.wrist.L', 'Bone.meta', 'Bone.finger')
G2 = {'ribs L/blade L': (('Bone.ribs.L',), ('Bone.blade.L',)), 'ribs R/blade R': (('Bone.ribs.R',), ('Bone.blade.R',)), 'humerus L/trunk': (('Bone.humerus.L',), TR), 'humerus L/blade L': (('Bone.humerus.L',), ('Bone.blade.L',)), 'humerus R/trunk': (('Bone.humerus.R',), TR), 'humerus R/blade R': (('Bone.humerus.R',), ('Bone.blade.R',)), 'forearm+hand L/trunk': (ARM[1:], TR), 'forearm L/humerus L': (('Bone.ulna.L', 'Bone.radius.L'), ('Bone.humerus.L',)), 'arm L/head': (ARM, ('Skull', 'Jaw', 'Teeth')), 'glove/head': (('Glove',), ('Skull', 'Jaw', 'Teeth')), 'glove/trunk bones': (('Glove',), TR), 'glove/arm L': (('Glove',), ARM), 'head/neck': (('Skull', 'Jaw'), ('Bone.neck',)), 'head/trunk': (('Skull', 'Jaw'), TR + ('Bone.blade',)), 'jaw/skull': (('Jaw',), ('Skull',)), 'neck/trunk': (('Bone.neck',), TR), 'neck/blades': (('Bone.neck',), ('Bone.blade',)), 'leg L/trunk bones': (('Bone.femur.L', 'Bone.tibia', 'Bone.fibula', 'Bone.patella', 'Bone.tarsus'), TR + ('Skull', 'Jaw')), 'leg L/arm L': (('Bone.femur.L', 'Bone.tibia', 'Bone.fibula', 'Bone.patella', 'Bone.tarsus', 'Bone.instep', 'Bone.toe'), ARM), 'leg L/glove': (('Bone.tibia', 'Bone.fibula', 'Bone.patella', 'Bone.tarsus'), ('Glove',)), 'boot/leg L': (('Boot', 'Shoe'), ('Bone.tibia', 'Bone.fibula', 'Bone.tarsus', 'Bone.instep', 'Bone.toe')), 'boot/arms': (('Boot', 'Shoe'), ARM + ('Glove',)), 'tibia/fibula': (('Bone.tibia',), ('Bone.fibula',)), 'patella/tibia': (('Bone.patella',), ('Bone.tibia',)), 'radius/ulna': (('Bone.radius.L',), ('Bone.ulna.L',)), 'femur/tibia': (('Bone.femur.L',), ('Bone.tibia',)), 'string/ulna': (('Bow.String',), ('Bone.ulna',)), 'string/radius': (('Bow.String',), ('Bone.radius',)), 'string/humerus L': (('Bow.String',), ('Bone.humerus.L',)), 'string/coat': (('Bow.String',), ('Coat',)), 'string/glove arm': (('Bow.String',), ('Glove.arm',))}
S = np.load(P / 'work/fin_Standing.npz'); vb = V; v0 = skin(S['R'][:1], S['p'][:1], S['s'][:1])[0]
uu, vv = (np.unique(fs(f'Bone.{x}.L')) for x in ('ulna', 'radius'))
for c in CLIPS:
    d = np.load(P / f'work/fin_{c}.npz'); R, p, s = d['R'], d['p'], d['s']; n = len(R); v = skin(R, p, s); print(f'== {c} {n} frames')
    for k, (a, b) in G2.items():
        fa, fb = fs(*a), fs(*b); r0 = cross(vb, fa, fb)[0]; q0 = cross(v0, fa, fb)[0]; r = [cross(v[f], fa, fb)[0] for f in range(n)]; base = max(r0, q0); hit = [f for f in range(n) if r[f] > base + 2]
        if hit: m = int(np.argmax(r)); print(f'  {k}: {r[m]:.0f} mm at frame {m} (rest {r0:.0f}, stand {q0:.0f}); frames {hit}')
    for sd in 'LR':
        fa, h = R[:, IX[f'B_{sd}_Forearm']], R[:, IX[f'B_{sd}_Hand']]; q = np.einsum('nba,nb->na', h, fa[:, :, 0]); si = np.degrees(np.arcsin(np.clip(q[:, 2], -1, 1))); fl = np.degrees(np.arctan2(q[:, 1], q[:, 0])); print(f'  wrist {sd}: sideways (thumb/little) max {np.abs(si).max():.0f} at {np.abs(si).argmax()}, per frame {np.round(si).astype(int).tolist() if c in ("Attack", "Hit", "Death") else ""}; palm/back max {np.abs(fl).max():.0f} at {np.abs(fl).argmax()}')
    x0, x1 = p[:, IX['B_L_Forearm']], p[:, IX['B_L_Hand']]; ax = unit(x1 - x0); L = np.linalg.norm(x1 - x0, axis=1); low = []
    for f in range(n):
        o = []
        for t in np.linspace(.2, .8, 13):
            A = [v[f, i][np.abs((v[f, i] - x0[f]) @ ax[f] / L[f] - t) < .06] for i in (uu, vv)]
            if min(map(len, A)): o.append(np.linalg.norm(A[0].mean(0) - A[1].mean(0)) * 1000)
        low.append(min(o))
    print(f'  radius to ulna, middles, smallest along the forearm: {min(low):.0f} mm at frame {int(np.argmin(low))} (max over the clip {max(low):.0f}); forearm twist L max', round(float(np.abs(np.degrees(np.arcsin(np.clip(np.einsum("na,na->n", R[:, IX["B_L_Forearm"], :, 1], R[:, IX["B_L_ForeTwist"], :, 2]), -1, 1)))).max())))
    if c in ('Walk', 'Run'):
        for sd, q in (('L', ('Bone.tarsus',)), ('R', ('Shoe',))):
            i = np.unique(fs(*q)); j = i[vb[i, 1] > vb[i, 1].max() - .02]; z = v[:, j, 2].min(1) * 1000; print(f'  heel {sd} height', np.round(z).astype(int).tolist(), 'largest step', round(float(np.abs(np.diff(z)).max())), 'at', int(np.abs(np.diff(z)).argmax()))
