"""Write exact private actor rows and a snapshot-based comparison viewer."""
from common import *
import yaml,hashlib,copy,os
p=P/'export/mm7_m372.glb';m=model(p);old=model(oldpath)
def height(o):
    return float(np.ptp(o.skinned_positions(o.world(o.sample('Standing',0)))[0][0][:,1]))
scale=round(100.2,4);motion=json.loads((P/'work/motion_fit.json').read_text())
tiers=[]; mount=P/'work/runtime_root'
def replace(f,content):
    t=f.with_suffix(f.suffix+'.stage');t.write_bytes(content);os.replace(t,f)
for world,n in [('mm7',9),('xeen',1)]:
    rows=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text());updated=copy.deepcopy(rows)
    for before,row in zip(rows,updated):
        a=row['animation'];row['scale']=scale;a.update(stride_length=round(motion['Walk2']['stride'],4),run_stride_length=round(motion['Jog']['stride'],4))
        assert a['look']['nodes']==['B_Neck','B_Head']
        if world=='mm7':
            def binding(r):return dict(skin=r['skin'],scale=r['scale'],yaw=r['yaw_offset'],clips=dict(r['clips'],run='Jog',cast='Standing'),attachments=[])
            tiers.append(dict(descriptor=row['descriptor'],before=binding(before),after=binding(row)))
    (P/f'integration/{world}_actors.yml').write_text(yaml.safe_dump(updated,sort_keys=False))
    reg=Path('worlds')/world/'models/actors.yml';whole=yaml.safe_load((R/'assets_dev'/reg).read_text());mine={r['descriptor']:r for r in updated}
    assert [r for r in whole['actors'] if r['model']==rows[0]['model']]==rows and len(mine)==n
    for i,r in enumerate(whole['actors']):
        if r['descriptor'] in mine:whole['actors'][i]=mine.pop(r['descriptor'])
    assert not mine
    replace(mount/reg,yaml.safe_dump(whole,sort_keys=False).encode())
v=P/'review/viewer'
href='/'+P.relative_to(R).as_posix()+'/';tim=json.loads((P/'integration/clip_timings.json').read_text())
(v/'manifest.json').write_text(json.dumps(dict(clips={k:dict(duration=x['seconds']) for k,x in tim.items()},models=[dict(stem='mm7_m372',worlds=['mm7','xeen'],name='Peasant Human2 Female',streams=['rebuild'],tiers=tiers,before=href+'work/before_rework/mm7_m372.glb?rev='+hashlib.sha256(oldpath.read_bytes()).hexdigest()[:16],after=href+'export/mm7_m372.glb?rev='+hashlib.sha256(p.read_bytes()).hexdigest()[:16],notes=[dict(stream='rebuild',status='Private comparison',text='Wander uses Walk2. Both native attack aliases use Walking.')])]),indent=1))
print('staged scale',scale)
