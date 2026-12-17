#!/usr/bin/env python3
"""Crossbowman (lane L6b, "helmets + crossbow"): the body's clips from the humanoid set's "2Hand Crossbow" (README
handoff step 3), without Blender, on the gated candidate (meshes, LODs, skins and paint unchanged).

  Standing <- 2HandCrossbowIdle        Walking <- 2HandCrossbowWalk      Running <- 2HandCrossbowRunForward
  Attack   <- 2HandCrossbowAttack1     Hit     <- 2HandCrossbowGetHitF1  Death   <- 2HandCrossbowDeath1
  Dead     = Death's last pose held (as the base's Dead was its Death's)
  Fidget   = the base's (the set has none), the crossbow carried in the right fist

Per new clip (xb_retarget.py world rule, 30 fps keys):
- right fingers: the base's solved fist on the bow handle (constant in every base clip), since the crossbow's grip is
  that handle (xb_crossbow.py); left fingers: the set's (support_hand_rob.py closes them on the tiller next);
- Bow: its rest transform (the base's handle frame, grip fix included); Socket_Arrow_Release: the crossbow's bolt
  groove front (work/l6b/crossbow.json); Arrow (the base's nocked arrow): scale 0 in every clip, Fidget included
  (the binding drops the arrow attachment); StringNock: rest (the bow string tube is hidden by xb_hide.py);
- floor: one pelvis height shift per clip so the lowest sole vertex sits where Standing's rest pose puts it (a
  standing clip: its median per-frame lowest point; the walk and run: their lowest; Death: the corpse's lowest point
  over its last 0.2 s to the floor).
Reports per clip: duration, floor shift, the tiller pitch and the release time of the attack (the first frame after
the level aim after which the tiller pitches up more than 10 deg in one frame: the recoil).
Usage: xb_clips.py <in glb> <out glb>"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_retarget as xr  # noqa: E402
import xb_glbio  # noqa: E402

gp = xr.gp
WRIST_MAX_L, WRIST_DEATH_R = 90.0, 25.0
MAP = [('Standing', '2HandCrossbowIdle'), ('Walking', '2HandCrossbowWalk'), ('Running', '2HandCrossbowRunForward'),
       ('Attack', '2HandCrossbowAttack1'), ('Hit', '2HandCrossbowGetHitF1'), ('Death', '2HandCrossbowDeath1')]
SRC, OUT = sys.argv[1], sys.argv[2]
glb = gp.Glb(SRC)
ours = gp.Model(glb)
on = xr.names(ours)
src = gp.Model(gp.Glb(xr.SET))
cb = json.load(open(HERE / 'work' / 'l6b' / 'crossbow.json'))
J = ours.joints
bow, arrow, rel, nock = on.index('Bow'), on.index('Arrow'), on.index('Socket_Arrow_Release'), on.index('StringNock')
pelvis = on.index('B_Pelvis')
rfing = [j for j in J if on[j].startswith('B_R_Finger')]
base_std = ours.sample('Standing', 0.0)
rfist = {j: base_std[j][1] if j in base_std else ours.rest[j][1] for j in rfing}
# release socket: crossbow bolt groove front, in Bow space
glb.json['nodes'][rel]['translation'] = [float(x) for x in cb['release']]
ours.rest[rel] = (np.array(cb['release'], float), ours.rest[rel][1], ours.rest[rel][2])

# soles: LOD0 body vertices weighted mostly to the feet/toes
body = ours.primitives[0]
fj = [on.index(n) for n in ('B_L_Foot', 'B_L_Toe0', 'B_R_Foot', 'B_R_Toe0')]
jw = np.zeros(len(body['positions']))
for c in range(4):
    jw += np.where(np.isin(np.array(J)[body['joints'][:, c]], fj), body['weights'][:, c], 0)
soles = jw > 0.5
# the bow string tube and the nocked arrow (hidden by xb_hide.py / scale 0) never count for the floor
xj = [on.index(n) for n in ('Bow', 'StringNock', 'Arrow')]
xw = np.zeros(len(body['positions']))
for c in range(4):
    xw += np.where(np.isin(np.array(J)[body['joints'][:, c]], xj), body['weights'][:, c], 0)
solid = xw < 0.05


def lowest(world, sole_only=True):
    P = ours.skinned_positions(world)
    pts = P[0][0][soles] if sole_only else np.vstack([P[0][0][solid], P[1][0]])
    return float(pts[:, 1].min())


rest_low = lowest(ours.world({}))
report = {'rest_lowest_sole_m': rest_low}
new = {}
for name, clip in MAP:
    times, keys = xr.retarget(src, clip, ours)
    # wrists (the twist bone follows the clamped hand):
    # - left: at most WRIST_MAX_L deg from the rest pose (the support hand replaces it where it holds the tiller;
    #   Death1 bends it ~120 deg after it lets go);
    # - right, in Death only: at most WRIST_DEATH_R deg from Standing's first pose (Death1 flexes the wrist ~60 deg
    #   more, and the thumb's skin, 7 % on the forearm twist bone 13 cm away, then folds 1 cm into the grip)
    wrist_max = {}
    for side in 'LR':
        hd, tw = on.index(f'B_{side}_Hand'), on.index(f'B_{side}_ForearmTwist')
        if side == 'L':
            ref, lim = np.array(ours.rest[hd][1], float), WRIST_MAX_L
        elif name == 'Death':
            ref, lim = new['Standing'][1][hd][0][0].copy(), WRIST_DEATH_R
        else:
            continue
        rinv = ref * [-1, -1, -1, 1]
        axis = ours.rest[hd][0] / np.linalg.norm(ours.rest[hd][0])
        worst = 0.0
        for i in range(len(times)):
            qrel = xr.qmul(rinv, keys[hd][0][i])
            ang = 2 * np.degrees(np.arccos(min(1.0, abs(qrel[3]))))
            worst = max(worst, ang)
            if ang > lim:
                qrel = xr.qpow(qrel if qrel[3] >= 0 else -qrel, lim / ang)
                keys[hd][0][i] = xr.qmul(ref, qrel)
                keys[tw][0][i] = xr.qpow(xr.swing_twist(keys[hd][0][i], axis), 0.6)
        wrist_max[side] = round(float(worst), 1)
        for j in (hd, tw):
            r = keys[j][0]
            for i in range(1, len(r)):
                if np.dot(r[i], r[i - 1]) < 0:
                    r[i] = -r[i]
    for j in rfing:
        keys[j] = (np.tile(rfist[j], (len(times), 1)), keys[j][1])
    keys[bow] = (np.tile(ours.rest[bow][1], (len(times), 1)), np.tile(ours.rest[bow][0], (len(times), 1)))
    keys[rel] = (np.tile(ours.rest[rel][1], (len(times), 1)), np.tile(ours.rest[rel][0], (len(times), 1)))
    keys[nock] = (np.tile(ours.rest[nock][1], (len(times), 1)), np.tile(ours.rest[nock][0], (len(times), 1)))
    lows = []
    for i in range(len(times)):
        w = xr.pose_world(ours, keys, i)
        lows.append(lowest(w, sole_only=(name != 'Death')))
    lows = np.array(lows)
    if name == 'Death':
        tail = lows[times >= times[-1] - 0.2]
        shift = 0.0 - tail.min()
    elif name in ('Walking', 'Running'):
        shift = rest_low - lows.min()
    else:
        shift = rest_low - np.median(lows)
    keys[pelvis][1][:, 1] += shift
    entry = {'source': clip, 'duration_s': float(times[-1]), 'keys': len(times), 'floor_shift_m': round(float(shift), 4),
             'wrist_max_deg_before_clamp': wrist_max,
             'lowest_after_m': [round(float(lows.min() + shift), 4), round(float(lows.max() + shift), 4)]}
    if name == 'Attack':
        A = np.array(cb['tiller_axis'])
        pitch = []
        for i in range(len(times)):
            w = xr.pose_world(ours, keys, i)
            d = xr.rot_of(w[bow]) @ A
            pitch.append(np.degrees(np.arcsin(d[1])))
        pitch = np.array(pitch)
        dp = np.diff(pitch)
        level = np.argmin(np.abs(pitch[:len(pitch) * 2 // 3]))
        rel_i = next((i for i in range(level, len(dp)) if dp[i] > 10.0), level)
        entry['tiller_pitch_deg'] = pitch.round(1).tolist()
        entry['release_s'] = float(times[rel_i])
    report[name] = entry
    new[name] = (times, keys)
    print(name, {k: v for k, v in entry.items() if k != 'tiller_pitch_deg'})

# Dead: the new Death's last pose held for 1 s
dt, dk = new['Death']
new['Dead'] = (np.array([0.0, 1.0]), {j: (np.tile(r[-1], (2, 1)), np.tile(t[-1], (2, 1))) for j, (r, t) in dk.items()})
for name, (times, keys) in new.items():
    chans = []
    for j in J:
        r, t = keys[j]
        chans.append((j, 'rotation', r))
        chans.append((j, 'translation', t))
        sc = np.tile([0.0, 0.0, 0.0] if j == arrow else ours.rest[j][2], (len(times), 1))
        chans.append((j, 'scale', sc))
    xb_glbio.set_clip(glb, name, times, chans)
# Fidget: the base's keys, the arrow hidden
fid = next(a for a in glb.json['animations'] if a['name'] == 'Fidget')
for ch in fid['channels']:
    if ch['target']['node'] == arrow and ch['target']['path'] == 'scale':
        s = fid['samplers'][ch['sampler']]
        n = glb.json['accessors'][s['input']]['count']
        s['output'] = glb.append_accessor(np.zeros((n, 3), np.float32), 'VEC3')
    if ch['target']['node'] == rel and ch['target']['path'] == 'translation':
        s = fid['samplers'][ch['sampler']]
        n = glb.json['accessors'][s['input']]['count']
        s['output'] = glb.append_accessor(np.tile(np.array(cb['release'], np.float32), (n, 1)), 'VEC3')
order = ['Attack', 'Dead', 'Death', 'Fidget', 'Hit', 'Running', 'Standing', 'Walking']
glb.json['animations'].sort(key=lambda a: order.index(a['name']) if a['name'] in order else 99)
xb_glbio.compact(glb)
glb.write(OUT)
json.dump(report, open(HERE / 'work' / 'l6b' / 'clips_report.json', 'w'), indent=1)
print('CLIPS written', OUT, 'release', report['Attack']['release_s'])
