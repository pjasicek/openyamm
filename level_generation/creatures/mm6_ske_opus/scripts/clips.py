"""All clips of the stick skeleton in one file, for the shared gates and the films: work/film/proxy_All.glb (installed joint and clip names) and work/tools/export/ske.glb (the names that opus_wave/motion_trace and attack_review expect),
the cutlass beside it."""
import json, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import glbw, cutlass, proxy as X, retarget as T, audition as A, attack, death, gaits, idle
from proxy import IX, POS, PA, NAMES
def clips(want=None):
    """want: only these (for the gates)"""
    ok = lambda *k: want is None or set(k) & set(want); out = {}
    if ok('Attack'): out['Attack'] = attack.attack()
    if ok('Death', 'Dead'): d = death.death(); out['Death'] = d; out['Dead'] = dict(R=np.repeat(d['R'][-1:], 2, 0), p=np.repeat(d['p'][-1:], 2, 0))
    for k, g in (('Hit', idle.hit), ('Fidget', idle.fidget), ('Standing', idle.standing)):
        if ok(k): out[k] = g()
    for k in gaits.C:
        if ok(k): out[k] = gaits.gait(k)[0]
    return out
def export(c, o, name='ske.glb'):
    m = dict(Hips='B_Pelvis', Spine='B_Spine', Spine1='B_Spine1', Spine2='B_Chest', Neck='B_Neck', Head='B_Head', Jaw='B_Jaw', Sword='Sword')
    for S in ('Left', 'Right'): m.update({S + a: f'B_{S[0]}_{b}' for a, b in dict(Shoulder='Clavicle', Arm='UpperArm', ForeArm='Forearm', Hand='Hand', UpLeg='Thigh', Leg='Calf', Foot='Foot', ToeBase='Toe').items()})
    G = glbw.Glb('OpenYAMM mm6_ske_opus proxy'); [G.mat(n, x) for n, x in (('bone', (.8, .77, .68)), ('dark', (.03, .03, .03)), ('eye', (.7, 0, 0)))]; G.rig([m[n] for n in NAMES], PA, T.bind(), POS, c); G.mesh('Skeleton', X.mesh(), skin=0); o.mkdir(parents=True, exist_ok=True); G.save(o / name); shutil.copyfile(P / 'export/mm6_ske_sword_opus.glb', o / 'sword.glb')
if __name__ == '__main__':
    c = {k: (q['R'], q['p']) for k, q in clips().items()}; A.write('All', c); (P / 'work/film/hits_All.json').write_text(json.dumps({k: attack.HIT if k == 'Attack' else 0 for k in c}))
    export(c, P / 'work/tools/export')
