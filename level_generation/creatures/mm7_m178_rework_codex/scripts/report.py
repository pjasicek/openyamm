from common import *
from collections import Counter
import re
dest=ROOT/'review'
def get(n):return json.loads((dest/n).read_text())
b,a=('before','after')
def pair(n):return [get(s+'/'+n) for s in (b,a)]
con=get('contract.json');da,db=pair('dense.json');sc=pair('score.json');at=[q[0]['materials'][0] for q in pair('atlas.json')];co=pair('cook.json');gates=pair('body-gates/gates.json')
assert sha(EXPORT)==con['models']['after']['sha']==co[1]['source']==gates[1]['assets'][0]['sha256']
base='http://127.0.0.1:8912/level_generation/creatures/mm7_m178_rework_codex/review/viewer/'
def link(s,f):return '['+s+']('+str(ROOT/f)+')'
def phase(c,t):return t/db[c]['duration']
def uri(c,t,view='side',tier=0):
    role={'Standing':'standing','Walk2':'walking','Jog':'run','Attack':'attack_melee','Hit':'hit','Fidget':'fidget','Death':'dying','Dead':'dead'}.get(c)
    from urllib.parse import quote
    return base+f'?tier={tier}&view={quote(view)}&'+(f'role={role}' if role else f'clip={c}')+f'&t={phase(c,t):.6f}#mm7_m178'
lines=['# A11 measured review','',f'Source SHA-256 `{sha(EXPORT)}`. Desktop SHA-256 `{co[1]["body"]}`. Reproduced installed source `{sha(BODY)}` and desktop `{co[0]["body"]}`.','', '| Check | Installed | Candidate |','|---|---:|---:|']
for title,vals in [('Attack / MM9',[q['motion_ratio'] for q in sc]),('Worst region above Standing (pp)',[q['deform_worst']['excess_pct'] for q in sc]),('Near atlas (%)',[q['atlas_pct'] for q in at]),('Fragmented area (%)',[q['fragment_surface_pct'] for q in at]),('Near density p90/p10',[q['spread'] for q in at]),('Triangles, colour and shadow',[str(c['triangles'][:4]) for c in con['models'].values()]),('GLB / external OYTEX MiB',[f'{q["glb_bytes"]/2**20:.2f} / {q["oytex_bytes"]/2**20:.2f}' for q in co]),('Cooked bundle MiB',[(q['glb_bytes']+q['oytex_bytes'])/2**20 for q in co]),('Common gate FAIL rows, all LODs',[q['counts'].get('FAIL',0) for q in gates])]:lines.append('| '+title+' | '+' | '.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in vals)+' |')
lines+=['','## Skinned support and movement','','Distances are millimetres in the GLB coordinate system. Support is the highest minimum foot height while at least one foot is loaded (≤10 mm). Transition is the highest minimum foot height over the whole clip. The absolute floor includes all claws, spikes and the tail. A face-down corpse can rest on its torso while the feet sit above the floor.','','| Clip | Samples | Near floor before → after | Support before → after | Transition before → after | Worst absolute floor, all candidate LODs | Candidate pitch |','|---|---:|---:|---:|---:|---:|---:|']
for c,v in db.items():
    u=da[c]['lods']['0'];w=v['lods']['0']
    def fmt(x):return '—' if x is None else f'{x:.1f}'
    cells=[' → '.join(fmt(x[k]) for x in (u,w)) for k in ('floor_mm','worst_loaded_mm','transition_max_mm')]
    lines.append(f'| {c} | {v["samples"]} | '+' | '.join(cells)+f' | {min(q["floor_mm"] for q in v["lods"].values()):.1f} | {v["head_pitch_deg"][0]:.1f}° … {v["head_pitch_deg"][1]:.1f}° |')
lines+=['','| Gait | Crown/chest/pelvis vertical excursion, mm | Crown/chest/pelvis max step, mm | Crown/chest/pelvis peak acceleration, m/s² | L/R loaded pad slip, mm | L/R loaded toe slip, mm |','|---|---:|---:|---:|---:|---:|']
for c in ('Walking','Running','Walk2','Jog'):
    q=db[c]['lods']['0'];regs=[q['landmarks'][k] for k in ('crown','chest','pelvis')]
    def group(xs):return ' / '.join(f'{x:.1f}' for x in xs)
    vals=[group([m['excursion_mm'][1] for m in regs])]+[group(max(z[k] for z in m['playback'].values()) for m in regs) for k in ('max_step_mm','accel_m_s2')]+[group(q['foot'][s]['slip_mm'][n] for s in 'LR') for n in ('pad','toe')]
    lines.append('| '+c+' | '+' | '.join(vals)+' |')
lines+=['','The acceleration and step columns take the maximum across the recorded Standard and MAW rates. The JSON retains each phase, rate, lateral and fore/aft excursion, heel, toe, pad and loaded roll by LOD.','','## Right-palm release and protected features','','| Wrist | Installed peak | Candidate peak | Candidate speed at 0.886 s |','|---|---:|---:|---:|']
for s in 'RL':
    u,w=da['Attack'][s],db['Attack'][s];lines.append(f'| {s} | {u["peak_m_s"]:.2f} m/s at {u["peak_s"]:.3f} s | {w["peak_m_s"]:.2f} m/s at {w["peak_s"]:.3f} s | {w["at_impact_m_s"]:.2f} m/s |')
cl=con['models']['after'];lines.append(f'\nAt release the bound glow centre is {cl["poses"]["Attack 0.886"]["socket"]["nearest_palm_mm"]:.1f} mm from the right-palm triangle surface. [Impact close-up]({uri("Attack",.886,"claws",2)})')
lines+=['','| Tier | Native / installed / candidate hide luminance | Native / installed / candidate plate luminance |','|---|---:|---:|']
for i,v in get('shade.json').items():
    cols=[' / '.join(f'{v[k][1]:.3f}' for k in (f'native_{n}',f'before_lod0_{n}',f'after_lod0_{n}')) for n in (0,1)]
    lines.append('| '+['Worker 44','Warrior 45','Captain 46'][int(i)]+' | '+' | '.join(cols)+' |')
lines+=['','## Clearance and residual gates','','Triangle-pair counts measure surface intersections. Repeated counts across LODs and stored plus interpolated times describe the same motion. Each link sets the matching time and camera.','','| Clip | Largest near surface overlap | Clip time / frame at 48 Hz | Camera |','|---|---|---:|---|']
ov=get('after/overlaps.json');worst={}
for c,v in ov.items():
    near=v['Devil/colour0']
    if not near:lines.append(f'| {c} | Clear at all sampled poses | — | — |');continue
    k,x=max(near.items(),key=lambda z:z[1]['pairs']);t=x['time'];worst[c]=(k,t,x['pairs']);view='back' if 'tail' in k else 'side';lines.append(f'| {c} | {k}, {x["pairs"]} pairs | {t:.4f} s / {48*t:.2f} | [{view}]({uri(c,t,view)}) |')
f=[x for x in gates[1]['gates'] if x['status']=='FAIL'];fails=Counter(x['gate'] for x in f)
lines+=['','Shared gate failures by category (repeated skeleton evidence counts once per LOD).','','| Gate | FAIL rows | Worst recorded measurement and threshold |','|---|---:|---|']
for k,n in fails.most_common():
    rows=[x for x in f if x['gate']==k];r=max(rows,key=lambda x:abs(x['worst']-x['threshold']))
    lines.append(f'| {k} | {n} | {r["worst"]:.3f} (limit {r["threshold"]:.3f}), {r["clip"]} / {r["lod"]} / {r["region"]} at {r["time_s"]} s |')
lines+=['','## Engine evidence','']
for s in (b,a):
    l=(dest/'game'/s/'combat/engine.log').read_text();hits=Counter()
    for x in set(re.findall(r't=[\d.]+ actor=\d+ monster=22[012] "[^"]+" event=impact detail="[^"]+"',l)):
        m=re.search(r'monster=(\d+).*?detail="(\w+)',x)
        if m:hits[m.groups()]+=1
    lines.append(s.title()+' native releases. '+', '.join('/'.join(k)+' ×'+str(n) for k,n in sorted(hits.items()))+'.')
lines+=['','[MM7 model validation](after/validator.log) · [MM6/MM7/MM8 every-binding regression](after/regression.log) · [all shared gates](after/body-gates/gates.md) · [48 Hz attachment audit](after/parts.json) · [closed-part winding](after/winding.txt) · [normal direction](after/normals.txt) · [colour/shadow silhouettes](lods.jpg).']
lines+=['','## Visual and cost observations','',
 'At 450 px the yellow eyes, tooth line, four long claws and dark ventral plates are readable. The three body colours remain distinct at 180 and 72 px. At 72 px the skull spikes and upcurled tail read as a silhouette. Individual teeth and distal finger articulations merge. Forced game LODs and the independently rasterized shadow silhouettes are linked below.',
 '','Candidate standing silhouettes versus its own near geometry have IoU '+', '.join(f'{get("silhouettes.json")[f"Standing/colour{l}"]["versus_near_iou"]:.3f}' for l in range(1,4))+' at 180, 72 and 48 px. The smallest measured shadow match is '+f'{min(x["versus_near_iou"] for k,x in get("silhouettes.json").items() if "shadow" in k):.3f}'+'.',
 '','The independent near-triangle correspondence checks 6,742 preserved faces. Samples above 10% palette weight are '+', '.join(f'{100*z["over_tenth"]:.2f}%' for z in get('exact-feature-sampling.json')['classes'].values())+' for ivory, teeth and eyes. The nearest-surface test also catches adjacent reduced triangles. Its LOD2 eye leakage above 10% is '+f'{100*get("feature-sampling.json")["after"]["2"]["eyes"]["fraction_over_10pct"]:.1f}%' + '. Both measurements include boundary texels. [Exact face samples](exact-feature-sampling.json) · [Cross-LOD probe](feature-sampling.json).',
 '','Standing pad roll is '+ ' / '.join(f'{db["Standing"]["lods"]["0"]["foot"][s]["loaded_roll_max_deg"]:.2f}°' for s in 'LR')+' (left/right). Candidate right wrist-to-tip reach is '+f'{100*cl["poses"]["Standing 0"]["R"]["reach_height"]:.1f}% of standing height and its lowest claw is {abs(100*cl["poses"]["Standing 0"]["R"]["lowest_claw_minus_knee_height"]):.1f}% of height below the knee.' ,
 '','The signed near surface audit still records right-hand penetration at 1.000 s in Attack. [Matched claw close-up at 0.997 s](shots/m178_c_attack_melee_claws_0.460.png). The floor remains clear through the face-down fall. [Crown, chest and pelvis excursions at all game rates](after/dense.json) · [Decoded 1× and game-rate playback](playback-frames.jpg) · [Raw real-time captures](playback/) · [Temple palm arc](palms.jpg).']
(dest/'MEASUREMENTS.md').write_text('\n'.join(lines)+'\n')
