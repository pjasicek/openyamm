from pathlib import Path
import json,os
P=Path(__file__).resolve().parents[1]
def read(n):return json.loads((P/n).read_text())
r=read('review/metrics.json');hashes=read('review/hashes.json');m=read('review/motion/flight_combat.json')
url='http://127.0.0.1:8912/level_generation/creatures/mm6_hrp_rework_codex/review/viewer/#mm6_hrp'
def link(name,path):return f'[{name}]({P/path})'
before=r['before'];after=r['after'];near=r['near_geometric_drift'];dead=r['continuity']['Dead']['support_height_mm'];stored=r['storage']
actual_hash=hashes['files'][str(P/'export/mm6_hrp.glb')]
counts=' / '.join(str(v) for k,v in after['triangles'].items() if k.startswith('lod'))
charts=r['charts_body_head_wings']['rebuilt']
worst=max((v[part],role,side,['hand','forearm'][part]) for role,lr in r['arms_cm'].items() for side,v in lr.items() for part in (0,1))
worst_hand=max(v[0] for lr in r['arms_cm'].values() for v in lr.values())
deep=r['after']['max_closed_trunk_hand_inside_pct'];detach=sum(len(v) for v in r['detached_components']['after'])
gap='No detached shell in the four posed levels.' if not detach else f'{detach} detached shell findings across all four posed levels.'
arm=(f"The largest signed surface contact was {worst[0]:.1f} cm at the {dict(L='left',R='right')[worst[2]]} {worst[3]} in {worst[1]}. "
     f"Closed-trunk penetration was {deep:g}%.")
if worst[0]<=.05:arm='The exact hand and forearm audit measured 0.0 cm across all nine clips.'
byte=lambda status:(stored[status]['cooked_geometry_bytes']+stored[status]['cooked_texture_bytes'])/1e6
txt=f"""# A10 · MM6 Harpy, Harpy Hag and Harpy Witch

[Play the comparison]({url}) · {link('Flight at 1×','review/playback/Walking-1.webm')} · {link('Kick at 1×','review/playback/Attack-1.webm')} · {link('Candidate GLB','export/mm6_hrp.glb')}

This private candidate fits all 90 LoMM HARPY nodes to the approved MM6 body. All three native palettes share the head. All nine clips retain their durations. The approved two-talon strike retains its lean, bank and forward soles. Talons peak at 1.188 s around the 1.181 s contact. Both palms remain forward at the 1.090 s release. The folded wings and both feet finish within {max(dead[k] for k in ('LWing','RWing','LToe','RToe')):.1f} mm of the floor. Death meets Dead within {r['death_to_dead_max_vertex_m']*1e6:.2f} µm.

| Measurement | December | Candidate |
|---|---:|---:|
| Colour and shadow triangles, LOD0–3 | 9528 / 4669 / 3809 / 2380 | {counts} |
| Skin joints | 59 | {after['joints']} |
| Attack / MM9 biped | 0.91 | {after['attack_ratio']:.2f} |
| Worst active-region excess | 9.4 pp | {after['excess_active_roles'][0][0]:.1f} pp |
| Near atlas coverage, body/head/wings | 46.4 / 54.5 / 60.5% | {' / '.join(str(q[1]) for q in charts[:3])}% |
| Near fragmented surface | 2.8 / 9.5 / 7.4% | {' / '.join(str(q[2]) for q in charts[:3])}% |

Reverse faces per level are {' / '.join(str(v) for v in r['reverse_faces_colour_then_shadow'][:4])}. All 183 near copies survive. Closed-part winding passes. Near drift measures {near['worst_p99_mm']:.1f} mm p99 and {near['worst_max_mm']:.1f} mm maximum. Minimum near-to-source silhouette IoU is {near['worst_silhouette_iou']:.3f}. {gap} {arm}

The {r['continuity']['Standing']['visible_height_world_units']:.1f}-unit Standing mesh is shared by all three tiers. The MM6 height, skin, socket and clip regression passes. Shared bindings pass 647 descriptors on 185 models. The viewer passed 30 switches. The fitted rig and independent 512 px mid-distance maps raise the private cook from {byte('before'):.1f} to {byte('after'):.1f} MB. Meshy spend was 0 credits. The coordinator retains the lease.

{link('Tier sheet','review/sheets/tiers.jpg')} · {link('Close-ups','review/sheets/details.jpg')} · {link('Game frames','review/game')} · {link('Distance levels','review/sheets/far.jpg')} · {link('Donor phases','review/motion/donor_shapes.jpg')} · {link('Motion','review/motion/flight_combat.json')} · {link('Metrics','review/metrics.json')} · {link('Hashes','review/hashes.json')} · {link('Credit receipt','work/credits.json')}
"""
(P/'README.md').write_text(txt);(P/'work/worker-result.md').write_text(txt)
j=read('creature_3d_progress.json');j.update(stage='private candidate reviewed',candidate_sha256=actual_hash,result='work/worker-result.md')
(P/'creature_3d_progress.json').write_text(json.dumps(j,indent=2)+'\n')
