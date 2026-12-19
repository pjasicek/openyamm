"""Run the house gate at the proposed scale, including Xeen's world-local descriptors and speeds."""
from inputs import *
import yaml
from functools import cache
sys.path.insert(0,str(P.parent/'claude_shared/postprocess'))
import gait_gate
from gait_gate import floor_audit,gait_audit
out=P/'review/s4'
model=P/'export/mm6_pmn2_astra.glb'
staff=P/'export/mm6_pmn2_staff_astra.glb'
read=floor_audit.read_table
def world_tables(path):
    rows=read(path)
    if path.parent==root/'assets_dev/engine/data_tables' and path.name in ('monster_data.txt','monster_descriptors.txt'):
        rows+=read(root/'assets_dev/worlds/xeen/data_tables'/path.name)
    return rows

# All six measurements use the same immutable frame catalogue.
scales=floor_audit.standing_sprite_scales
original=floor_audit.audit
def record(world,*args,**kwargs):
    results=original(world,*args,**kwargs)
    assert len(results)==3
    (out/f'floor_{world}.json').write_text(json.dumps(results,indent=2))
    return results

floor_audit.audit=record
for world,skins in [('mm6','abc'),('xeen','aca')]:
    rows=yaml.safe_load((root/f'assets_dev/worlds/{world}/models/actors.yml').read_text())['actors']
    mine=[r for r in rows if r['model'].endswith('/mm6_pmn2.glb')]
    assert [r['skin'] for r in mine]==['pmn2_'+k for k in skins]
    for r in mine:
        assert r['yaw_offset']==-1.570796327 and r['scale']==99.944016
        prop,=r['attachments']
        assert prop==dict(node='Staff',model='worlds/mm6/models/mm6_pmn2_staff.glb')
        prop['model']=str(staff)
        r['model']=str(model)
        assert r['clips']['fidget']=='Fidget'
        a=r['animation']
        assert (a['stride_length'],a['run_stride_length'],a['events']['cast']['impact'])==(1.304,1.869,.98)
        assert (r['clips'],a)==(mine[0]['clips'],mine[0]['animation'])
    (out/f'bindings_{world}.json').write_text(json.dumps(dict(actors=mine),indent=2))
    # The CLI accepts animation overrides but no scale. Supply scratch rows in memory.
    gait_gate.bindings=lambda w,name:(mine,mine)
    # The speed reader otherwise scans the merged engine table only and silently skips all three Madmen.
    if world=='xeen':floor_audit.read_table=world_tables
    floor_audit.standing_sprite_scales=cache(scales)
    for rules in gait_gate.RULESETS:
        assert len(gait_audit.audit(world,None,mine,rules))==3
    sys.argv=['gait_gate.py','--world',world,'--model',model.name,'--candidate',str(model),'--set','walking=Walking']
    for key in ('run','stride_length','run_stride_length','upper_body_root'):
        sys.argv.extend(['--set',f'{key}={a[key]}'])
    print(*sys.argv,flush=True)
    if gait_gate.main():raise SystemExit(1)
