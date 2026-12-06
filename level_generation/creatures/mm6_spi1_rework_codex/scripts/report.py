"""Summarize measured private-cook results for the coordinator and the three mounted rows."""
from common import *
import numpy as np
from pathlib import Path
import yaml
sys.path.insert(0,str(P.parent/"audit_mm678_20261111"))
from aggregate import clip_summary
def read(n):return json.loads((P/n).read_text())
ref=read('../audit_mm678_20261111/now_20261202/scores.json')['mm9_attack_reference']['other']
metrics={};tiers=read('review/tiers.json');switches=read('review/switches.json')
parity=read('review/parity-and-shadows.json')
for side in ('before','after'):
    mo=read(f'review/{side}/mm6_spi1.json');clips=mo['clips'];standing=clips['Standing']['deform'];attack=clips['Attack']
    excess=max((reg['bad_pct']-standing[k]['bad_pct'],n,k) for n,a in clips.items() for k,reg in a['deform'].items())
    binding=yaml.safe_load((OLD.parent/'actors.yml').read_text())[0]
    bound=binding['clips']|{k:binding['animation'][k] for k in ('sprint','cast','run')}
    queue=clip_summary(mo,bound)['deform_worst']
    tex=read(f'review/{side}/texture.json')[0]['materials'][0];phys=read(f'review/{side}/physical.json')
    bite=read(f'review/{side}/bite.json');hit=min(bite,key=lambda a:abs(a['t']-.442))
    ratio=float(np.mean([attack[k]/ref[k] for k in ['amp_p90','body_share','peak_speed']]))
    rows={}
    traces=read(f'review/game/{side}/gait-rates.json')
    for i,t in enumerate(tiers):
        scale=t['model_scale'];name=t['name']
        legs=read(f'review/{side}/leg-intersections.json')
        check=[r for r in switches if r.get('tier')=='ABC'[i] and r['version']==side]
        rows[name]=dict(**t,attack_mm9_ratio=ratio,december_queue_worst=queue,all_clip_worst_regional_excess_pp=round(excess[0],3),atlas_pct=tex['atlas_pct'],fragment_pct=tex['fragment_surface_pct'],
            game_speed_world_per_s={mode:sorted({float(e['speed']) for e in traces['engine_animation_events'][mode] if e['id']==t['id'] and e.get('main') in ('Walk2','Run2','Sprint') and e.get('blend') and float(e['speed'])>0}) for mode in ('WANDER','CHASE')},
            reach_at_release_world=[hit[k][2]*scale for k in ('fang_l','fang_r')],socket_gap_at_release_world=hit['gap_m']*scale,
            gaits={c:dict(stride_world=g['stride_m']*scale,
                nearby_distal_pairs_with_intersections={pair:value['distal_samples'] for pair,value in legs[c].items() if value['distal_samples']},
                stance_height_range_world=[min(x['signed_contact_range_m'][0] for x in g['legs'].values())*scale,max(x['signed_contact_range_m'][1] for x in g['legs'].values())*scale],
                max_stance_drift_world=g['tier_max_stance_drift_world'][name],min_knee_above_axis_world=scale*min(x['min_knee_above_hip_ankle_axis_m'] for x in g['legs'].values())) for c,g in phys['gaits'].items()},
            worst_signed_shadow_pct_over_one_world=max(v[t['descriptor']]['pct_over_unit'] for v in parity[side]['shadows'].values()),
            switches={f'L{l}_{direction}':np.max([a['scores'] for a in check if a['level']==l and a['transition']==direction],axis=0).tolist() for l in [1,2,3] for direction in ['down','up']})
    metrics[side]=dict(attack_mm9_ratio=ratio,reference=ref,attack_components={k:attack[k] for k in ref if k in attack},
        queue_worst=queue,worst_excess_pp=round(excess[0],4),worst_clip=excess[1],worst_region=excess[2],triangles=mo['mesh']['triangles'],
        atlas_pct=tex['atlas_pct'],fragment_pct=tex['fragment_surface_pct'],fidget_s=clips['Fidget']['length_s'],corpse=phys['corpse'],tiers=rows)
save(P/'review/metrics.json',metrics)
