"""Verify the runtime consumer contract and measure the fitted anatomy in the same model frame."""
from common import *
import yaml
from scipy.spatial import cKDTree
rows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
live=REPO/'assets_dev'
actual={}
for p in live.glob('worlds/*/models/actors.yml'):
    matches=[r for r in yaml.safe_load(p.read_text())['actors'] if r.get('model')==rows[0]['model']]
    if matches:actual[str(p.relative_to(live))]=matches
assert actual=={'worlds/mm7/models/actors.yml':rows}
hashes=[s.split() for s in (BEFORE/'hashes.txt').read_text().splitlines()]
for (digest,path),other in zip(hashes,(BODY,BEFORE/'runtime'/BODY.name)):
    assert sha(REPO/path)==sha(other)==digest
for n,row in enumerate(rows):
    a=row['animation']
    assert a['events']=={'attack_melee':{'impact':.886},'attack_ranged':{'impact':.886,'glow':['claw_r']},'cast':{'impact':.886,'glow':['claw_r']}}
    assert a['sockets']=={'claw_r':{'node':'B_R_Hand','offset':[0,.12,0]}} and a['cast']=='Attack' and a['run']=='Jog'
    assert row['scale']==107.9 and abs(row['yaw_offset']+np.pi/2)<1e-8 and row['skin']=='m178_'+'abc'[n]
    assert [a['stride_length'],a['run_stride_length']]==[2.1506,2.9536] and a['look']=={'nodes':['B_Neck','B_Head'],'max_yaw_degrees':40,'max_pitch_degrees':20}
report={}
for side,path in [('before',BODY),('after',EXPORT)]:
    g=Glb(path);m=Model(g);names=[n['name'] for n in g.json['nodes']];ii={n:i for i,n in enumerate(names)}
    assert set(m.clips)==set('Attack Dead Death Fidget Hit Running Standing Walking Walk2 Jog'.split())
    pr=m.primitives[0];j=np.array(m.joints)[pr['joints']];wt=pr['weights'];dom=j[np.arange(len(j)),wt.argmax(1)]
    tri=pr['triangles']; data=dict(sha=sha(path),clips=list(m.clips),triangles=[len(g.accessor(mesh['primitives'][0]['indices']))//3 for mesh in g.json['meshes']],hands={},poses={})
    report[side]=data;vs=m.skinned_positions(m.world(m.sample('Standing',0)))[0][0];height=np.ptp(vs[:,1]);data['height_m']=height
    for s in 'LR':
        digits=[i for i,n in enumerate(names) if n.startswith('B_'+s+'_Finger')];hand=np.isin(dom,[ii['B_'+s+'_Hand'],*digits])
        data['hands'][s]=dict(dominant_vertices={names[i]:int((dom==i).sum()) for i in digits},span_height=(np.ptp(vs[hand],axis=0)/height).tolist())
    for clip,ts in [('Standing',[0]),('Attack',[.62,.75,.886,1.235,1.42]),('Walk2',[0,.25,.5,.75]),('Jog',[0,.17,.34,.51]),('Fidget',[1.3,2.7]),('Dead',[0])]:
        for t in ts:
            w=m.world(m.sample(clip,t));pts=m.skinned_positions(w)[0][0];p=w[ii['B_R_Hand']];socket=p[:3,3]+p[:3,1]*.12;ss={}
            for s in 'LR':
                hand=np.isin(dom,[i for i,n in enumerate(names) if n=='B_'+s+'_Hand' or n.startswith('B_'+s+'_Finger')])
                wrist=w[ii['B_'+s+'_Hand'],:3,3];knee=w[ii['B_'+s+'_Calf'],:3,3]
                ss[s]=dict(reach_height=np.linalg.norm(pts[hand]-wrist,axis=1).max()/height,lowest_claw_minus_knee_height=(pts[hand,1].min()-knee[1])/height,wrist_minus_knee_height=(wrist[1]-knee[1])/height)
            # Nearest point on actual skinned right palm surface to the projected offset.
            palm=np.isin(dom,[ii['B_R_Hand']]);faces=tri[palm[tri].all(1)]
            from triangle_points import closest
            nearest,_=closest(pts[faces],np.tile(socket,(len(faces),1)))
            ss['socket']=dict(xyz=socket,nearest_palm_mm=np.linalg.norm(nearest-socket,axis=1).min()*1000)
            data['poses'][f'{clip} {t}']=ss
    cook=json.loads((ROOT/'review'/side/'cook.json').read_text())
    cooked=ROOT/'work/stage/roots'/side/rows[0]['model']
    assert sha(cooked)==cook['body'] and cook['source']==sha(path)
    for img in Glb(cooked).json['images']:
        pp=cooked.parent/img['uri'];assert sha(pp)==cook['textures'][pp.name]
    data['desktop_sha256']=cook['body']
save(ROOT/'review/contract.json',dict(production={path:digest for digest,path in hashes},bindings=actual,models=report))
# Keep the coordinator's cook together with exactly the OYTEX blobs it references.
desktop=ROOT/'export/desktop';rel=Path(rows[0]['model']);mounted=ROOT/'work/stage/roots/after'/rel
paths={rel:mounted}
paths.update({rel.parent/f['uri']:mounted.parent/f['uri'] for f in Glb(mounted).json['images']})
for relpath,source in paths.items():
    out=desktop/relpath;out.parent.mkdir(parents=True,exist_ok=True)
    if not out.exists() or not out.samefile(source):
        tmp=out.with_suffix('.a11tmp');tmp.unlink(missing_ok=True);tmp.hardlink_to(source);tmp.replace(out)
for old in (desktop/rel.parent/'textures').glob('*.oytex'):
    if old.relative_to(desktop) not in paths:old.unlink()
assert set(x.relative_to(desktop) for x in desktop.rglob('*') if x.is_file())==set(paths)
