from pathlib import Path
import json,sys,hashlib,struct
P=Path(__file__).resolve().parents[1]
def read(n):return json.loads((P/n).read_text())
def glb(f):
    with (P/f).open('rb') as h:
        n=struct.unpack('<I',h.read(20)[12:16])[0];return json.loads(h.read(n))
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
lod=read('review/lods.json');a=read('review/motion/after/mm6_hrp.json');b=read('review/motion/before/mm6_hrp.json')
tex=read('review/texture.json');out={}
for status,src in [('before',b),('after',a)]:
    c=src['clips'];attack=c['Attack']
    excess=sorted([(round(v['bad_pct']-c['Standing']['deform'][k]['bad_pct'],2),role,k) for role,data in c.items() for k,v in data['deform'].items()],reverse=True)
    out[status]=dict(joints=src['mesh']['joints'],triangles=src['mesh']['triangles'],
        attack_ratio=round(sum(attack[k]/v for k,v in [('amp_p90',.3434),('body_share',.874),('peak_speed',6.57)])/3,4),
        excess_including_death=excess[:3],excess_active_roles=[e for e in excess if e[1] not in ('Death','Dead')][:3],
        attack_hotspot=attack['hotspot'],max_closed_trunk_hand_inside_pct=max(cl['hand_inside_pct'] for cl in c.values()))
maps=lambda r:[(x['material'],x['atlas_pct'],x['fragment_surface_pct'],x['stretch_p90']) for x in r['materials']]
out['charts_body_head_wings']={key:maps(tex[i]) for i,key in enumerate(('before','reduced','rebuilt'))}
# The shared audit lists only the first mesh using an image. Measure the actual mid-level UVs as well.
sys.path.append(str(P.parent/'claude_shared'))
import numpy as np
from texture_quality import islands,raster_union
from glb import Glb as Raw
for key,f in [('before','work/before_rework/mm6_hrp.glb'),('reduced','work/reduced.glb')]:
    raw=Raw(P/f);middle=[]
    for pr in raw.doc['meshes'][1]['primitives']:
        tr=raw.accessor(pr['indices']).reshape(-1,3)
        v=raw.accessor(pr['attributes']['POSITION'])[tr]
        uv=raw.accessor(pr['attributes']['TEXCOORD_0'])[tr]
        area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
        ix=islands(uv,v)
        middle.append(dict(material=raw.doc['materials'][pr['material']]['name'],triangles=len(tr),atlas_pct=round(float(raster_union(uv).mean()*100),1),
            fragment_surface_pct=round(float(100*area[np.bincount(ix)[ix]<8].sum()/area.sum()),1)))
    out.setdefault(key,{})['mid_shared_texture_charts']=middle
out['near_geometric_drift']=dict(worst_p99_mm=max(q['p99_mm'] for q in lod['drift']),worst_max_mm=max(q['max_mm'] for q in lod['drift']),worst_silhouette_iou=min(q['min_iou'] for q in lod['drift']))
out['reverse_faces_colour_then_shadow']=[sum(v['reverse'] for v in rows) for rows in lod['oriented_pairs_after'].values()];out['shadow_worst_vertex_delta_m']=max(q['shadow_delta_m'] for q in lod['poses'])
out['far_to_near_worst_triangle_centroid_p95_mm']=[max(v['far_p95_mm'] for v in lod['poses'] if v['lod']==i) for i in range(4)]
out['far_to_near_min_silhouette_iou']=[min(v['min_silhouette_iou'] for v in lod['poses'] if v['lod']==i) for i in range(4)]
out['detached_components']={s:[{k:v['worst'] for k,v in read(f'review/motion/shell_{s}_lod{l}.json')['parts'].items()} for l in range(4)] for s in ('before','after')}
import subprocess
with (P/'work/logs/selected-arm-gate.log').open('w') as stream:
    subprocess.run([sys.executable,P/'scripts/arm_hand_gate.py',P/'export/mm6_hrp.glb',P/'review/motion/arms.json',
                    '--side','L=L','--side','R=R','--forearm','ForeArm','--arm-names','Shoulder,Arm,Hand,Finger','--exact'],
                   check=True,stdout=stream)
out['arms_cm']={role:{s:[v['hand_in_body_cm'],v['forearm_in_body_cm']] for s,v in rows.items()} for role,rows in read('review/motion/arms.json')['clips'].items()}
out['continuity']=read('review/motion/continuity.json');motion=read('review/motion/flight_combat.json')
out['events']={role:motion[role]['at_event'] for role in ('Attack','Cast')}
out['death_to_dead_max_vertex_m']=motion['death_to_dead_max_vertex_m'];out['approved_attack_legs_and_spine_max_distance_m']=motion['approved_attack_legs_and_spine_max_distance_m']
out['max_lod0_cm2_above_40_colour_error_per_skin']=max(sum(v['cm2_above_40_median_channel_error'] for k,v in read('review/colour_drift.json').items() if k.startswith('0_') and k.endswith('_'+str(t))) for t in range(3))
out['floor_problems']=[v['problems'] for v in motion['floor']];out['gait_flags']=[v['flagged'] for v in motion['gait']]
out['regressions']={k:(P/f'review/game/{k}.log').read_text().splitlines()[-1] for k in ('validate','mm6_harpy_actor_model_tiers_and_flight_clips','mm6_mm7_mm8_actor_models_build_every_binding')}
out['viewer_switches']=read('review/viewer-check.json')['switched'];out['credits']=read('work/credits.json');out['winding']=(P/'review/winding.log').read_text().strip()
bindings=read('work/before_rework/hashes.json');repo=P.parents[2]
assert all(digest(repo/f)==h for f,h in bindings.items()),'supplied live input hash changed'
runtime=P/'work/before_rework/runtime'
assert all(digest(runtime/Path(f).relative_to('assets_dev/worlds/mm6/models'))==h for f,h in bindings.items() if f.startswith('assets_dev/worlds/mm6/models/') and not f.endswith('.yml'))
out['preserved_live_hashes']=len(bindings);out['saved_runtime_textures']=len(list((runtime/'textures').glob('*.oytex')))
out['rig']=dict(donor_nodes=sum('lomm_joint' in n.get('extras',{}) for n in glb('export/mm6_hrp.glb')['nodes']),supplemental_nodes=sum('lomm_joint' not in n.get('extras',{}) for n in glb('export/mm6_hrp.glb')['nodes'] if n['name'] not in ('Rig','Body')))
out['storage']={}
for status,srcpath,folder in [('before','work/before_rework/mm6_hrp.glb','work/before_rework/runtime'),('after','export/mm6_hrp.glb','work/cooked/worlds/mm6/models')]:
    uris={im['uri'] for im in glb(folder+'/mm6_hrp.glb')['images']}
    total=sum((P/folder/uri).stat().st_size for uri in uris)
    out['storage'][status]=dict(source_bytes=(P/srcpath).stat().st_size,cooked_geometry_bytes=(P/folder/'mm6_hrp.glb').stat().st_size,unique_cooked_textures=len(uris),cooked_texture_bytes=total)
(P/'review/metrics.json').write_text(json.dumps(out,indent=2))
