"""Reopen both GLBs. Sample the same 1/60 s differences as the lead and plot both on shared axes."""
from donors import *
from PIL import Image,ImageDraw,ImageFont
import json
from itertools import groupby

def trajectory(m,clip):
    index={node.get('name'):i for i,node in enumerate(m.glb.json['nodes'])}
    t=np.arange(0,m.clip_times(clip)[-1]+1e-6,1/60)
    p=np.asarray([m.world(m.sample(clip,v)) for v in t])
    def joint(k):return p[:,index['Bip01 '+k],:3,3]@C.T
    point=(p[:,index['Sword']]@[0,.785,0,1])[:,:3]@C.T
    x=np.stack([joint(k) for k in ('Pelvis','Spine2','Head','R Hand','L Hand')]+[point],axis=1)
    speed=np.linalg.norm(np.diff(x,axis=0),axis=-1)*60
    return t,x,speed,joint('R UpperArm')

def plot(clip,old,new):
    im=Image.new('RGB',(1400,1052),'#141e2c')
    pen=ImageDraw.Draw(im)
    def text(x,y,value,size=18,color='#ebf2fa',anchor='la'):
        fn=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
        pen.text((x,y),value,font=fn,fill=color,anchor=anchor)
    text(46,27,clip,35)
    text(46,80,'Speed in m/s   ·   60 samples per second   ·   time in seconds',18,'#aec0d2')
    colors=['#ffa775','#59dfcf']
    end=max(old[0][-1],new[0][-1])
    for n,(t,x,v,shoulder) in enumerate((old,new)):
        left=215+n*589
        text(left,119,['Stage 2','Stage 2b'][n],23,colors[n])
        for j,key in enumerate(['Pelvis','Chest','Head','Sword hand','Left hand','Blade tip']):
            base=283+j*143
            if n==0:text(44,base-73,key,20)
            high=np.ceil(max(old[2][:,j].max(),new[2][:,j].max())*1.05)
            for value in (0,high*.5,high):
                y=base-value/high*105
                pen.line([(left,y),(left+528,y)],'#364457')
                text(left-10,y,f'{value:g}',15,'#99aec4','rm')
            if clip=='Attack':
                q=left+528*.6/end
                pen.line([(q,base-105),(q,base)],'#c6b6ff',2)
            path=list(zip(left+t[:-1]/end*528,base-v[:,j]*105/high))
            pen.line(path,colors[n],3)
            peak=np.argmax(v[:,j])
            px,py=path[peak]
            pen.ellipse((px-4,py-4,px+4,py+4),colors[n])
            text(left+528,base-121,f'{v[peak,j]:.2f} at {t[peak]:.3f} s',16,colors[n],'ra')
        for s in np.arange(0,end+.00001,.1 if end<.95 else .2):
            text(left+528*s/end,1012,f'{s:.1f}',16,'#aec0d2','ma')
    if clip=='Attack':text(1330,45,'Impact   0.600 s',20,'#c6b6ff','ra')
    im.save(R/f'speed_{clip}.png')

if __name__=='__main__':
    old,new=[Model(Glb(path/'candidate.glb')) for path in (W/'before_2b',W)]
    report={}
    for role in ('Attack','Hit','Death'):
        earlier=trajectory(old,role)
        fresh=trajectory(new,role)
        plot(role,earlier,fresh)
        t,x,v,shoulder=fresh
        peak=v.argmax(0)
        record=dict(peaks=v.max(0).round(5).tolist(),seconds=t[peak].round(5).tolist())
        report[role]=record
        if role=='Attack':
            order=peak[[0,1,3,5]]
            assert np.all((np.diff(order)>=2)&(np.diff(order)<=3)),order
            assert np.all(v.max(0)[:3]<=[3,3.5,4])
            assert v[:,3].max()>=18 and v[:,5].max()>=32
            assert all(np.all(np.diff(v[peak[k]-4:peak[k]+1,k])>0) for k in (3,5))
            change=abs(np.diff(v[:,0])).max()
            frozen=(v[9:45][:,[0,3]]<.3).all(1)
            pause=max([len(list(g)) for quiet,g in groupby(frozen) if quiet]+[0])/60
            assert change<=1.2 and pause<=.07
            recovery=v[48:,3].max()
            clearance=shoulder[:,2]-x[:,-1,2]
            assert recovery<=5 and clearance[:36].min()>0 and clearance[48:].min()>0
            error=np.linalg.norm(earlier[1][36,5]-x[36,5])*1000
            assert error<.2
            record.update(impact_delta_mm=error,hip_change=change,pause_s=pause,return_hand_mps=recovery,
                          windup_below_shoulder_mm=1000*clearance[:36].min())
        elif role=='Hit':
            record['hip_drop_mm']=1000*(x[0,0,2]-x[:,0,2].min())
            assert v[:,0].max()<=3 and v[:,2].max()<=6 and record['hip_drop_mm']<=150
        else:
            d=x[:,1]-x[:,0]
            lean=np.rad2deg(np.arctan2(-d[:,1],d[:,2]))
            record.update(kneel_lean_deg=lean[[30,45]].tolist(),tip_min_mm=x[29:48,5,2].min()*1000)
            assert 25<lean[30]<lean[45]<40 and abs(record['tip_min_mm'])<10
        print(role,record)
    (R/'speed_gate.json').write_text(json.dumps(report,indent=2))
