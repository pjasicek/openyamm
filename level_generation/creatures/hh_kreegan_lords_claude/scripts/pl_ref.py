#!/usr/bin/env python3
"""Stage 1 of the Pit Lord body: the retarget references.
- work/body/target_ref.glb: hh_drudge.glb with a `Standing` clip holding our rig turned into the humanoid set's
  T-pose (each mapped bone turned by the least world rotation onto the donor rest direction after the 180 deg facing
  turn; the pelvis lowered so the soles stay on the floor). donor_attack.py copies world-rotation changes from the
  donor's rest onto this pose, i.e. absolute poses.
- work/body/donor_rest.glb: the 2Hand Axe set with a `Rest` clip (node rest TRS) for donor_ref."""
import numpy as np

from pl_common import BODY_SRC, DONOR_SRC, WORK, add_clip, glb_pose, idx, rot_between, unit

CHILD = {'B_Spine': 'B_Spine1', 'B_Spine1': 'B_Spine2', 'B_Spine2': 'B_Neck', 'B_Neck': 'B_Head'}
for s in 'LR':
    CHILD.update({f'B_{s}_Clavicle': f'B_{s}_UpperArm', f'B_{s}_UpperArm': f'B_{s}_Forearm',
                  f'B_{s}_Forearm': f'B_{s}_Hand', f'B_{s}_Hand': f'B_{s}_Finger2',
                  f'B_{s}_Thigh': f'B_{s}_Calf', f'B_{s}_Calf': f'B_{s}_Foot', f'B_{s}_Foot': f'B_{s}_Toe0'})
A = np.diag([-1.0, 1.0, -1.0])   # donor faces -Z, ours +Z


def rest_world(model):
    return model.world({i: model.rest[i] for i in range(len(model.rest))})


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    dg = glb_pose.Glb(DONOR_SRC)
    dm = glb_pose.Model(dg)
    di = idx(dg)
    dW = rest_world(dm)
    nodes = [i for i, n in enumerate(dg.json['nodes']) if 'mesh' not in n and 'skin' not in n]
    add_clip(dg, 'Rest', [0.0, 0.1], {i: (np.repeat([dm.rest[i][0]], 2, 0), np.repeat([dm.rest[i][1]], 2, 0),
                                           np.repeat([dm.rest[i][2]], 2, 0)) for i in nodes})
    dg.write(WORK / 'donor_rest.glb')

    tg = glb_pose.Glb(BODY_SRC)
    tm = glb_pose.Model(tg)
    ti = idx(tg)
    local = {i: [p.copy() for p in tm.rest[i]] for i in range(len(tm.rest))}
    W = tm.world(local)
    for i in tm.order:
        name = tg.json['nodes'][i].get('name')
        if name not in CHILD:
            continue
        W = tm.world(local)
        c = ti[CHILD[name]]
        cur = W[c, :3, 3] - W[i, :3, 3]
        dd = A @ (dW[di[CHILD[name]], :3, 3] - dW[di[name], :3, 3])
        R = rot_between(cur, dd)
        Wi = W[i].copy()
        Wi[:3, :3] = R @ Wi[:3, :3]
        p = tm.parent[i]
        L = np.linalg.inv(W[p]) @ Wi
        sc = np.linalg.norm(L[:3, :3], axis=0)
        local[i][1] = glb_pose.matrix_quaternion(L[:3, :3] / sc)
    # soles back on the floor: the lowest leg vertex as low as in the rest pose
    rest_low = min(float(p[:, 1].min()) for p, _ in tm.skinned_positions(rest_world(tm)))
    W = tm.world(local)
    low = min(float(p[:, 1].min()) for p, _ in tm.skinned_positions(W))
    pel = ti['B_Pelvis']
    local[pel][0] = local[pel][0] + np.array([0, rest_low - low, 0])
    W = tm.world(local)
    for n in ('B_Pelvis', 'B_Head', 'B_L_Hand', 'B_L_Foot', 'B_L_Toe0'):
        print('REF', n, W[ti[n], :3, 3].round(3), 'donor', (A @ dW[di[n], :3, 3]).round(3))
    print('REF pelvis drop', round(rest_low - low, 4), 'rest_low', round(rest_low, 4))
    joints = sorted(set(tg.json['skins'][0]['joints']) | {ti['Rifle'], ti['RifleGlow'], ti['Socket_Muzzle']})
    add_clip(tg, 'Standing', [0.0, 0.1], {i: (np.repeat([local[i][0]], 2, 0), np.repeat([local[i][1]], 2, 0),
                                               np.repeat([local[i][2]], 2, 0)) for i in joints})
    tg.write(WORK / 'target_ref.glb')
    print('WROTE', WORK / 'target_ref.glb')


if __name__ == '__main__':
    main()
