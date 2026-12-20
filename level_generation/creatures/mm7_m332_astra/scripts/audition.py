"""G1. Directions from MM9 joints on a 175 cm proxy, no motion written to the model."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
worlds=P.parents[2]/'assets_source/worlds'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb

roles={'Standing':['peasantm1 Standing','nobleman Standing'],
       'Walking':['peasantm1 Walking','highwayman Walking'],
       'Jog':['nobleman Running','peasantm1 Running'],
       'Hit':['nobleman Hit','peasantm1 Hit'],
       'Death':['highwayman Death2','nobleman Death'],
       'Fidget':['pmale fidget1','pmale fidget8']}
def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
def pose(model,clip,t):
    world=model.world(model.sample(clip,t))
    return {n.get('name','').removeprefix('Bip01 '):m for n,m in zip(model.glb.json['nodes'],world)}

def audition(name,clip,canvas,y):
    raw=name=='pmale'
    path=P.parent/'mm9_peasantm1d_claude/source/mm9_lib/pmale.glb' if raw else worlds/f'mm9/models/mm9_{name}.glb'
    model=Model(Glb(path))
    t=model.clip_times(clip)[-1]
    samples=[pose(model,clip,s) for s in np.linspace(0,t,round(t*60)+1)]
    p={k:np.array([a[k][:3,3] for a in samples])[:,[0,2,1]]*[(-1 if raw else 1)*1000,-1000,1000]
       for k in samples[0]}
    hip=(p['L Thigh']+p['R Thigh'])/2
    assert p['L Thigh'][0,0]>p['R Thigh'][0,0]
    q={'hips':hip,'chest':hip+461*unit(p['Neck']-hip)}
    q['head']=q['chest']+143*unit(p['Head']-p['Neck'])
    shoulder=(p['L UpperArm']+p['R UpperArm'])/2
    for side in ['R ','L ']:
        q[side+'Thigh']=hip+96*unit(p[side+'Thigh']-hip)
        q[side+'UpperArm']=q['chest']+185*unit(p[side+'UpperArm']-shoulder)
        for a,b,length in [('UpperArm','Forearm',302),('Forearm','Hand',260),('Thigh','Calf',435),
                           ('Calf','Foot',422),('Foot','Toe0',158)]:
            q[side+b]=q[side+a]+length*unit(p[side+b]-p[side+a])
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    draw.text((10,y+2),f'{name}   /   {clip}     {t:.3f} s',font=font,fill='#e8dfcc')
    for j,f in enumerate(np.linspace(0,len(samples)-1,7).round().astype(int)):
        for view in range(2):
            axis=np.array([1,0,0] if not view else [.36,-.933,0])
            x=100+200*j
            z=y+172+158*view
            low=min(a[f,2] for a in q.values())
            center=np.mean([min(a[f]@axis for a in q.values()),max(a[f]@axis for a in q.values())])
            def xy(a):return x+.078*(a[f]@axis-center),z-.078*(a[f,2]-low)
            def line(a,b,c,r):
                A,B=xy(q[a]),xy(q[b])
                draw.line([A,B],fill=c,width=r*2)
                for u,v in [A,B]:draw.ellipse((u-r,v-r,u+r,v+r),c)
            line('hips','chest','#748995',11)
            line('chest','head','#a6b0b4',5)
            line('head','head','#ddd5c5',8)
            for s,c in [('L ','#83cbd3'),('R ','#ecaa68')]:
                line('chest',s+'UpperArm','#9bafb9',6)
                line('hips',s+'Thigh','#9bafb9',6)
                for a,b,r in [('Thigh','Calf',5),('Calf','Foot',4),('Foot','Toe0',3),
                              ('UpperArm','Forearm',4),('Forearm','Hand',3)]:
                    line(s+a,s+b,c,r)
    stats=dict(seconds=t,samples=len(samples),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               head_peak_abs_second_difference_mm=float(np.abs(np.diff(p['Head'][:,2],2)).max()))
    for s in ['R ','L ']:
        hand=p[s+'Hand']-hip
        rot=Rotation.from_matrix(np.array([a[s+'Foot'][:3,:3] for a in samples]))
        omega=(rot[1:]*rot[:-1].inv()).as_rotvec()
        stats[s.strip()]=dict(wrist_excursion_mm=np.ptp(hand,axis=0).round(2).tolist(),
            hand_peak_mm=hand[hand[:,2].argmax()].round(2).tolist(),
            max_foot_step_change_deg=float(np.rad2deg(np.linalg.norm(np.diff(omega,axis=0),axis=1).max())))
    print(name,clip,stats,flush=True)
    return stats

if __name__=='__main__':
    data={}
    for f,meta in json.loads((P/'creature_3d_progress.json').read_text())['references_hd'].items():
        assert hashlib.sha256((P/'references_hd'/f).read_bytes()).hexdigest()==meta['sha256']
    for i,(role,pair) in enumerate(roles.items()):
        if i%2==0:sheet=Image.new('RGB',(1400,1380),'#222b35')
        data[role]={c:audition(*c.split(),sheet,345*(2*(i%2)+j)) for j,c in enumerate(pair)}
        if i%2:sheet.save(P/f'review/G1_{i//2+1}.png')
    (P/'review/G1.json').write_text(json.dumps(data,indent=2))
