"""Cross-check gates, hashes and engine runs before signing the private handoff."""
from common import *
import re
def read(n):return json.loads((P/n).read_text())
metrics=read('review/metrics.json');checks={}
shadow=read('review/parity-and-shadows.json')
reg=read('review/game/regression-receipt.json')
for side,f in [('before',OLD),('after',OUT)]:
    folder=P/'review'/side
    mount=P/f'work/stage/roots/{side}/worlds/mm6/models/mm6_spi1.glb'
    s,c=sha(f),sha(mount);rc=read(f'review/{side}/cook.json')
    assert rc['runtime_sha256']==c and rc['receipt']['source_sha256']==s
    assert (shadow[side]['source'],shadow[side]['mount'])==(s,c)
    assert read(f'review/{side}/physical.json')['sha256']==c
    row=read(f'review/game/{side}/receipt.json')
    assert (row['source_sha256'],row['mount_sha256'])==(s,c)
    for k,d in row['captures'].items():assert sha(P/f'review/game/{side}'/k)==d,k
    for k,d in rc['texture_hashes'].items():assert sha(mount.parent/'textures'/k)==d
    for q in (1,3):
        path=P/f'review/game/{side}/sun-shadow-{q}';info=json.loads((path/'receipt.json').read_text())
        assert info['sha256']==c
        for k,d in info['captures'].items():assert sha(path/k)==d
    log=(P/f'review/game/{side}/game.log').read_text()
    frames,dropped=map(int,re.search(r'VideoCapture: wrote .*?\((\d+) frames, (\d+) dropped\)',log).groups())
    g=read(f'review/{side}/physical.json')['gaits'];cl=read(f'review/{side}/leg-intersections.json')
    torso=read(f'review/{side}/limbs-and-torso.json')
    at=read(f'review/{side}/attachments.json')[0]
    checks[side]=dict(source_sha256=s,cook_sha256=c,frames=frames,fps=30,dropped=dropped,
        native_ai_melee_impact_seconds=sorted({float(t) for t in re.findall(r'monster=63[456] .*?event=impact detail="attack1 at ([.0-9]+)',log)}),
        bound_fang_marker_seconds=.442,detached_parts=[r['joint'] for r in at['parts'].values() if r['detached_poses']],
        floor_findings={r['descriptor']:r['problems'] for r in read(f'review/{side}/floor.json')},
        max_drift_mm={clip:round(max(l['stance_horizontal_drift_m'] for l in gait['legs'].values())*1000,3) for clip,gait in g.items()},
        min_knee_clearance_mm={clip:round(min(l['min_knee_above_hip_ankle_axis_m'] for l in gait['legs'].values())*1000,3) for clip,gait in g.items()},
        distal_intersections={clip:{l:r['distal_samples'] for l,r in pairs.items() if r['distal_samples']} for clip,pairs in cl.items()},
        upper_to_lower_gait_contacts={clip:{l:r['femur_to_distal_samples'] for l,r in cl[clip].items() if r['femur_to_distal_samples']} for clip in g},
        distal_torso_intersections={clip:h for clip,h in torso.items() if h},
        worst_switch_outline_colour={f'L{l}_{d}':[max(r['switches'][f'L{l}_{d}'][i] for r in metrics[side]['tiers'].values()) for i in [0,1]] for l in (1,2,3) for d in ('down','up')},
        signed_shadow_worst_by_tier={t:r['worst_signed_shadow_pct_over_one_world'] for t,r in metrics[side]['tiers'].items()})
    if (P/'review/shared-shoulder-contacts.json').exists():
        shoulder=read('review/shared-shoulder-contacts.json')[side]
        assert shoulder['cook_sha256']==c
        checks[side]['left_foreleg_anatomical_contact_phases']={clip:len(v.get('Tibia_L1/Femur_L2',[])) for clip,v in shoulder['shell_pairs'].items()}
    assert frames>300 and dropped==0
    if side=='after':assert all(r['mount']==c for r in reg.values())
viewer=read('review/logs/viewer.json')
assert not viewer['failed'] and viewer['ready']=='true' and not viewer['consoleErrors'] and viewer['switched']>=30
assert '647 descriptors on 185 models, 0 failed' in (P/'review/game/mm6_mm7_mm8_actor_models_build_every_binding.log').read_text()
assert '173 descriptors on 59 models, 0 refused' in (P/'review/game/validate.log').read_text()
assert 'inverted closed parts: 0' in (P/'review/logs/winding.log').read_text()
assert 'PASSED' in (P/'review/logs/gait.log').read_text()
data=dict(approval='awaiting user decision before production install',mesh_credits=0,private_only=True,
    desktop_regression={'descriptors':647,'models':185,'failures':0},viewer_switches=viewer['switched'],sides=checks)
save(P/'review/acceptance.json',data)
