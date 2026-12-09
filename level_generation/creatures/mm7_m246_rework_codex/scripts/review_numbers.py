"""Generate human-readable measurements from the two SHA-bound audits."""
from common import *
import collections
dest=ROOT/'review';out=['# A12 measured comparison','',
'Distances are model metres unless a column specifies millimetres. Axes in the dense and chop files are glTF +Y up, +Z forward. Speed and jerk are maxima at each recorded game playback rate.','']
audit=ROOT.parent/'audit_mm678_20261111'
sys.path.insert(0,str(audit/'fixes/attacks2_tools'))
from attack_ratio import reference
ref=reference('biped');summary={}
for side,path in [('before',BODY),('after',EXPORT)]:
    def data(name):return json.loads((dest/side/name).read_text())
    dense=data('dense.json');motion=data('mm7_m246.json')['clips'];weapon=data('weapon.json');details=data('detail-contacts.json')
    gates=data('shared/gates.json');assert gates['assets'][0]['sha256']==dense['sha256']==details['body']==weapon['sha256']==sha(path)
    ratio=np.mean([motion['Attack'][key]/ref[key] for key in ref]);top={}
    for c,clip in motion.items():
        worst=max((r['bad_pct']-motion['Standing']['deform'][k]['bad_pct'],k,r['time']) for k,r in clip['deform'].items());top[c]=worst
    summary[side]=dict(sha256=sha(path),ratio=ratio,reference=ref,regional_excess=top,gate_counts=gates['counts'])
    out+=['## '+('Installed control' if side=='before' else 'Private candidate'),'',
          f"Attack/MM9 {ratio:.5f}. Maximum regional excess over Standing is {max(top.values())[0]:.1f} percentage points. Near material atlas 57.3%, fragment surface 1.2%. Full gate counts {gates['counts']}.",'',
          '| Clip | Worst excess, pp | Region | Seconds |','|---|---:|---|---:|',*[f'| {c} | {v:.1f} | {k} | {t:.3f} |' for c,(v,k,t) in top.items()],'',
          '### Loaded soles and travel','',
          'A skin vertex stays loaded while its world height is at most 10 mm. Travel adds stride × unwrapped phase along +Z and follows each vertex across the loop seam. Contact fraction is the time any sole point on that foot is loaded. The longest observed slide can occur across only part of stance. Raw Running has an inferred stride.','',
          '| Clip | Stride | Foot | Skin vertex | Loaded from → to | Duration, s | Any contact | Slide, mm | Body floor min / max, mm |','|---|---:|---|---:|---:|---:|---:|---:|---:|']
    mesh=gg.load_meshes(gg.Glb(path))[0]
    for c in ('Walking','Jog','Sprint','Running'):
        row=dense['clips'][c]['lods'][0]
        for s in 'LR':
            mask=mesh.weight([f'B_{s}_Foot',f'B_{s}_Toe*'])>.5
            ids=np.flatnonzero(mask);ids=ids[mesh.vertices[ids,1]<mesh.vertices[ids,1].min()+.065]
            a=row['feet'][s]['sole']
            out.append(f"| {c} | {row['stride_m']:.4f} | {s} | {ids[a['local_vertex']]} | {a['start_phase']:.3f} → {a['end_phase']:.3f} | {a['loaded_s']:.3f} | {a['contact_fraction']:.1%} | {a['slip_mm']:.1f} | {row['body_floor_mm'][0]:.1f} / {row['body_floor_mm'][1]:.1f} |")
    out+=['','### Motion at game speed','',
          'Excursions are measured on skinned crown and plume patches individually. Pelvis, chest, head and wrist use their exported joint origins. Each rate cell gives peak m/s and m/s³ from a 48 Hz finite difference evaluated at 481 starting phases.','',
          '| Clip | Point | XYZ excursion, mm | Playback rate → peak speed / jerk |','|---|---|---|---|']
    for c in ('Walking','Jog','Sprint','Running','Attack','Death'):
        for k,r in dense['clips'][c]['lods'][0]['landmarks'].items():
            rates=' · '.join(f"{rate}× {m['speed_m_s']:.2f} / {m['jerk_m_s3']:.0f}" for rate,m in r['playback'].items())
            out.append(f"| {c} | {k} | {' / '.join(str(round(x)) for x in r['range_mm'])} | {rates} |")
    out+=['','### The cutting stroke','',
          '| Time, s | Tip velocity XYZ, m/s | Tip speed | Edge speed | Tip / edge signed +X lead |','|---:|---|---:|---:|---:|']
    for a,b in zip(weapon['Attack']['tip'],weapon['Attack']['edge']):
        out.append(f"| {a['t']:.3f} | {' / '.join(f'{v:.3f}' for v in a['velocity_m_s'])} | {a['speed_m_s']:.4f} | {b['speed_m_s']:.4f} | {a['edge_lead']:.4f} / {b['edge_lead']:.4f} |")
    out+=['','### Death frames 27–31 at 30 fps','',
          'Each cell gives the minimum triangle-to-triangle gap in mm at half-frame samples plus 0.95333 s. A crossing has zero gap. Closed-blade parity tests use vertices and face centroids. The full dense overlap pass also includes the intervening phases and every source key.','',
          '| LOD | Legs | Head | Right wrist/forearm | Right hand | Deepest sampled point inside blade, mm |','|---:|---:|---:|---:|---:|---:|']
    for i,lod in enumerate(details['lods']):
        frames=lod['clips']['Death']['death_clearance']
        limits=[min(fr['regions'][k]['triangle_clearance_mm'] for fr in frames) for k in ('legs','head','right wrist / forearm','right hand')]
        depth=max(r['closed_blade_interior_depth_mm'] for fr in frames for r in fr['regions'].values())
        out.append(f"| {i} | "+' | '.join(f'{x:.2f}' for x in [*limits,depth])+' |')
    out+=['','### All-clip contact and hand gates','',
          'BVH counts below are near-mesh triangle pairs. Each listed number is the peak for that region. Grip contact with the handle is intentional. Crossbar and crescent collisions count only the separate guard parts. Panel and thigh surface contacts include the sewn attachments. The hardware measure follows the same nearest bind vertex pair and can grow under sliding contact with a neighbouring surface.','',
          '| Clip | Blade contact regions | Guard contact regions | Arm–torso penetration, mm | Thumb gap, mm | Right wrist flexion, ° | Hardware bind-pair growth, mm |','|---|---|---|---:|---:|---:|---:|']
    tri=data('triangles.json')['clips']
    for c,ls in tri.items():
        row=details['lods'][0]['clips'][c]
        def hits(obj,prefix):return ', '.join(f"{k.split(' / ',1)[1]} {v['peak_pairs']}" for k,v in obj.items() if k.startswith(prefix+' / ') and not k.endswith(' / any')) or 'clear'
        def worst(gate,region):
            vals=[r['worst'] for r in gates['gates'] if r['gate']==gate and r['clip']==c and r['lod'].endswith('/colour0') and r['region'].endswith(region)]
            return f'{max(vals):.2f}' if vals else '—'
        out.append(f"| {c} | {hits(ls[0]['overlap'],'blade')} | {hits(row['overlap'],'crescent + crossbar')} | {worst('arm_body_penetration_mm','')} | {worst('grip_gap_mm','B_R_Finger0')} | {worst('wrist_flexion_deg','R')} | {row['hardware_bind_contact_growth_mm']:.1f} |")
    out+=['']
save(dest/'summary.json',summary)
(dest/'MEASUREMENTS.md').write_text('\n'.join(out)+'\n')
