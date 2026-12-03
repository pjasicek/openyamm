"""Condense the dense and signed measurements for review. Keep raw flags, depth, timing and LOD available."""
from common import *
from collections import Counter
import hashlib
rev=ROOT/'review'
read=lambda f:json.loads((rev/f).read_text())
d=read('dense.json'); gates=[read(f'{side}/body-gates/gates.json') for side in ['before','after']]
assert gates[1]['assets'][0]['sha256']==hashlib.sha256(EXPORT.read_bytes()).hexdigest()
dest=['# Measurements on the two private sources','',
      'Distances below are model millimetres. Each cycle includes both endpoints, all authored key times, a uniform phase grid and intermediate samples. Absolute floors use every visible body vertex and every sword vertex. Loaded drift follows the same physical heel or toe vertex while within 3 mm of contact and adds stride travel in the locomotion direction.','',
      '| Clip | Phases | Lowest body, installed → fit | Lowest blade, fit | Closest guard to knee vertex, fit | Max wrist pivot delta |','|---|---:|---:|---:|---:|---:|']
for k,v in d.items():
    f=np.array([l['body_sword_floor_mm'] for l in v['lods']]).min(0)
    knees=min(l['guard_knee_vertex_gap_mm'][1] for l in v['lods'])
    delta=max(v['joint_pivot_delta_mm'][q] for q in ['B_L_Hand','B_R_Hand'])
    dest.append(f"| {k} | {v['samples']} | {f[0,0]:.2f} → {f[1,0]:.2f} | {f[1,1]:.2f} | {knees:.1f} | {delta:.5f} |")
dest+=['','## Foot contacts','','| Gait | Foot | Heel-loaded drift, installed → fit | Toe-loaded drift, installed → fit | Heel-loaded phases | Rolling toe-only phases | Recovery height |','|---|---|---:|---:|---:|---:|---:|']
for k in ['Walking','Jog','Sprint']:
    for side in 'LR':
        row=d[k]['lods'][0];b,a=[row[x][side] for x in ('before','after')]
        dest.append(f"| {k} | {side} | {b['heel_loaded_drift_mm']:.2f} → {a['heel_loaded_drift_mm']:.2f} | {b['toe_loaded_drift_mm']:.2f} → {a['toe_loaded_drift_mm']:.2f} | {a['heel_contact_fraction']:.1%} | {a['toe_only_fraction']:.1%} | {a['recovery_mm']:.1f} |")
dest+=['','## Fidget skin motion','','Excursion follows the mean of unique surface points on LOD0. Jerk is the largest third finite difference of the transported points at 48 Hz, in m/s³. This is sensitive to direction changes and to clamping a one-shot at its endpoints.','',
       '| Region | Installed excursion x/y/z | Fitted x/y/z | Installed jerk | Fitted jerk | Fitted peak time |','|---|---|---|---:|---:|---:|']
l=d['Fidget']['lods'][0]
for k in ['crest','snout','neck','chest','pelvis','shoulder_L','shoulder_R','tail_tip']:
    b,a=[l[x]['landmarks'][k] for x in ('before','after')]
    fmt=lambda m:'/'.join(f'{v:.0f}' for v in m['xyz_excursion_mm'])
    u,v=[m['playback']['authored'] for m in (b,a)]
    dest.append(f"| {k} | {fmt(b)} | {fmt(a)} | {u['jerk48_m_s3']:.0f} | {v['jerk48_m_s3']:.0f} | {v['peak_jerk_at_s']:.3f} s |")
dest+=['','## Signed anatomy and motion gates','','Each repeated row remains in the raw reports, including shared skeleton measurements repeated for color and shadow. Gaps are positive distances. Penetrations are signed-surface depth magnitudes.','',
       '| Gate with failures | Installed failing rows | Fitted failing rows | Worst installed → fit, in gate units | Fitted witness |','|---|---:|---:|---:|---|']
rows=[x['gates'] for x in gates]
for name in sorted({r['gate'] for rr in rows for r in rr if r['status']=='FAIL'}):
    fail=[[r for r in rr if r['gate']==name and r['status']=='FAIL'] for rr in rows]
    ext=[max(fs,key=lambda r:abs(r['worst']-r['threshold'])) if fs else None for fs in fail]
    val=lambda r:f"{r['worst']:.3f}" if r else 'pass'
    r=ext[-1];w=f"{r['clip']} · {r['lod']} · {r['region']} · {r['time_s'] or 0:.3f} s" if r else '—'
    dest.append(f'| {name} | {len(fail[0])} | {len(fail[1])} | {val(ext[0])} → {val(ext[1])} | {w} |')
dest+=['','The shared test repeats each independently sampled skeleton on each visual LOD. The near-color row is counted once in this strike-only inventory.','',
       '| Source | Clip | Near-skeleton angular or acceleration failures |','|---|---|---:|']
for side,rs in zip(['Installed','Fitted'],rows):
    for k in ['Attack','Attack2']:
        found=[r for r in rs if r['clip']==k and r['status']=='FAIL' and r['lod']=='M404/colour0' and r['gate'] in ['wrist_roll_deg','wrist_flexion_deg','upper_arm_roll_deg','forearm_roll_deg','angular_acceleration_deg_s2']]
        dest.append(f'| {side} | {k} | {len(found)} |')
release=read('release.json')['after'];dest+=['','## Death release','','Minimum distance from the existing hand surface to a triangle of the actual shaft at LOD0. A tiny gap can persist while another part of the closed claw surrounds the handle.','', '| Pose | Time | Left hand to shaft | Right hand to shaft | Sword floor |','|---|---:|---:|---:|---:|']
for name in release:
    for r in release[name]:
        if name=='Death' and r['seconds'] not in (0,.10,.104167,.175,.35,.365,.45,.7,1.4):continue
        row=r['lods'][0];h=row['hand_surface_gap_mm']
        dest.append(f"| {name} | {r['seconds']:.3f} s | {h['L']:.2f} | {h['R']:.2f} | {row['sword_floor_mm']:.2f} |")
dest+=['','[All dense samples and summaries](dense.json) · [Installed signed gates](before/body-gates/gates.md) · [Fitted signed gates](after/body-gates/gates.md) · [Installed surface intersections](before/triangles.json) · [Fitted surface intersections](after/triangles.json)']
(rev/'measurements.md').write_text('\n'.join(dest)+'\n')
