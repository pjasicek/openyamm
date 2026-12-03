"""Generate the before/after region report from the December audit and local candidate audit."""
import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
def read(path): return json.loads(path.read_text())
def worst(clip,base):
    return max((round(x['bad_pct']-base[r]['bad_pct'],1),r) for r,x in clip['deform'].items())
previous=read(p.parent/'audit_mm678_20261111/now_20261202/motion/mm7_m302.json')['clips']
current=read(p/'review/motion/mm7_m302.json')['clips']
v1=read(p/'work/review1_before/review/motion/mm7_m302.json')['clips']
arms=read(p/'review/arms.json')['clips']
lines=['# Motion measurements', '',
       'Excess is the worst increase, in percentage points, over the corresponding region in each body’s own Standing pose. '
       'Intrusion is the motion audit’s worst hand-vertex percentage. The last three columns use the 48 Hz arm-hand probe across both sides.', '',
       '| Clip | Source excess | Saved v1 excess | Candidate excess | Source intrusion | Candidate intrusion | Max hand depth | Max wrist angle | Max finger edge ratio |',
       '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for name,c in current.items():
    old=previous[name]
    b=worst(old,previous['Standing']['deform'])
    a=worst(c,current['Standing']['deform'])
    hand=max(x['hand_in_body_cm'] for x in arms[name].values())
    wrist=max(x['wrist_max_deg'] for x in arms[name].values())
    finger=max(x['finger_stretch_p99_max'][1] for x in arms[name].values())
    lines.append(f"| {name} | {b[0]} pp {b[1]} | {worst(v1[name],v1['Standing']['deform'])[0]} pp | {a[0]} pp {a[1]} | {old['hand_inside_pct']}% | {c['hand_inside_pct']}% | {hand} cm | {wrist}° | {finger}× |")
lines.extend(['', 'For the separate skinned arm, club and body contact sweep see [limb and club](limb_club.txt). '
              'The shared Blender [before/after gate report](gate_comparison.md) includes every LOD.'])
(p/'review/motion_comparison.md').write_text('\n'.join(lines)+'\n')
