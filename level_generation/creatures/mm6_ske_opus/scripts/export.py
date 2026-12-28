"""The grey body with every clip -> work/body/ske.glb (installed joint names) and work/tools/export/ske.glb (names of the shared gates), cutlass beside it. export.py [clip,clip]: only these."""
import shutil, sys
import glbw, clips, rig, idle, death, attack, glide
from rig import *
from moves import curve
K = lambda *k: (lambda t: curve(k, t))
HANDS = dict(Hit=K((0, 0), (.14, .9), (.34, .9), (.62, 0)), Death=K((0, 0), (.6, 0)), Attack=K((0, 0), (2, 0)), Fidget=K((0, 0), (.6, .25), (1.4, .25), (2.2, 0)), Running=K((0, .55), (2, .55)), Sprint=K((0, .7), (2, .7)), Walking=K((0, .12), (2, .12)))
def full(k, q):
    t = np.arange(len(q['R'])) / 30
    if k == 'Death': l = mixang(OPEN, LIMP, np.clip((t - .2) / 1.0, 0, 1))
    elif k == 'Dead': l = mixang(OPEN, LIMP, np.ones(len(t)))
    else: l = mixang(OPEN, FIST, HANDS.get(k, lambda t: 0 * t)(t) * (np.clip(t / .1, 0, 1) if k in ('Hit', 'Fidget') else 1))
    return glide.glide(*extend(q, l), k in ('Walking', 'Running', 'Sprint', 'Standing'), k in ('Death', 'Dead'))
def write(c, f, gate=False, sword=False):
    parts, names = body(); G = glbw.Glb('OpenYAMM mm6_ske_opus grey'); [G.mat(n, x) for n, x in (('bone', (.72, .68, .58)), ('dark', (.035, .03, .028)), ('eye', (.75, .02, .01)))]
    m = dict(Hips='B_Pelvis', Spine2='B_Chest', Neck='B_Neck', Head='B_Head', Jaw='B_Jaw')
    for S in ('Left', 'Right'): m.update({S + a: f'B_{S[0]}_{b}' for a, b in dict(Shoulder='Clavicle', Arm='UpperArm', ForeArm='Forearm', Hand='Hand', UpLeg='Thigh', Leg='Calf', Foot='Foot', ToeBase='Toe').items()})
    N = [n if n == 'Sword' else m.get(n, 'B_' + n) if gate else 'mixamorig:' + n for n in J]
    if sword: import cutlass; G.mat('steel', (.42, .44, .47)); parts = parts + [((V @ T.SW0.T) + JX[JI['Sword']], F, 3, JI['Sword'], a) for V, F, _, _, a in cutlass.parts]
    G.rig(N, JP, bindR(), JX, c); G.mesh('Skeleton', parts, skin=0); f.parent.mkdir(parents=True, exist_ok=True); G.save(f); return sum(len(x[1]) for x in parts)
if __name__ == '__main__':
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else None; c = {k: full(k, q) for k, q in clips.clips().items() if want is None or k in want}
    print('triangles', write(c, P / 'work/body/ske.glb'), 'joints', len(J)); write(c, P / 'work/tools/export/ske.glb', True); write(c, P / 'work/film/body_All.glb', True, True); shutil.copyfile(P / 'export/mm6_ske_sword_opus.glb', P / 'work/tools/export/sword.glb')
