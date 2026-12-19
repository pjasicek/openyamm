"""Cross-check wrist changes and continuous forearm roll on the runtime GLB."""
from bind import P,roles,sides,trans,unit,dot,Rotation,np,sys,json
from PIL import Image,ImageDraw,ImageFont
import csv
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
out=P/'review/s5'
g=Glb(P/'export/mm6_cle.glb')
model=Model(g)
names=[n['name'] for n in g.json['nodes']]
rest=model.world({})
rows=list(csv.DictReader((out/'wrist.csv').open()))
assert len(rows)==1454
graph=Image.new('RGB',(1416,1060),'#17202b')
draw=ImageDraw.Draw(graph)
font=ImageFont.truetype('DejaVuSans.ttf',14)
def text(x,y,label,color='#ecf1f3'):
    draw.text((x,y),label,font=font,fill=color)
colors=['#a1cfff','#ffb54d','#5dd8c2','#f1758f','#cfacff']
for i,key in enumerate(['Elbow','Extension','Sideways','Cuff','Roll']):
    text(310+i*155,10,key,colors[i])
text(12,10,'Degrees · time in seconds')
for i,name in enumerate(('Right','Left')):text(390+686*i,36,name+' arm')
table={}
for row,role in enumerate(roles):
    table[role]={}
    times=np.asarray(model.clip_times(role))
    w=np.stack([model.world(model.sample(role,t)) for t in times])
    y=128+106*row
    text(12,y-19,role)
    text(12,y+1,f'0 – {times[-1]:.3f} s','#a4b8c5')
    for col,side in enumerate(('Right','Left')):
        def idx(n):return names.index(side+n)
        def rotation(n):
            i=idx(n)
            return w[:,i,:3,:3]@rest[i,:3,:3].T
        a=np.array([[float(r[k]) for k in ('elbow','ext','dev','cuff')] for r in rows
                    if r['clip']==role and r['side']==side])
        assert len(a)==roles[role]+1
        elbow,ext,dev,cuff=a.T
        low,high=(-18,25) if not col else (-20,32)
        assert np.all((elbow>=12)&(elbow<=140)&(dev>=low)&(dev<=high)&(abs(ext)<=55)&(cuff<=4))
        assert np.all(abs(dev[ext>35])<=15)
        if role=='Cast' and not col:assert 12<=elbow[33]<=25 and 35<ext[33]<50 and abs(dev[33])<2
        fore,twist,hand=map(rotation,['ForeArm','Twist','Hand'])
        axis=unit(rest[idx('Hand'),:3,3]-rest[idx('ForeArm'),:3,3])
        spin=np.degrees(Rotation.from_matrix(trans(fore)@twist).as_rotvec())
        roll=spin@axis
        assert np.max(np.linalg.norm(spin-roll[:,None]*axis,axis=1))<.002
        # A roll may return only on the recovery, opposite half of a stride,
        # or when the falling priest starts bringing the staff to ground.
        boundary={'Death':46,'Hit':12,'Attack':32,'Cast':33}.get(role,roles[role]//2)
        for stroke in [roll[:boundary+1],roll[boundary:]]:
            d=np.diff(stroke)
            assert d.min()>-.001 or d.max()<.001,(role,side,d)
        wrist=trans(twist)@hand
        bend=np.degrees(Rotation.from_matrix(trans(wrist[:-1])@wrist[1:]).magnitude())
        step=abs(np.diff(roll))
        # Also bound the full step, including the swing of the forearm.
        full=np.degrees(Rotation.from_matrix(trans(twist[:-1])@twist[1:]).magnitude())
        assert bend.max()<=12 and step.max()<=20 and full.max()<=20,(role,side,bend.max(),step.max(),full.max())
        def span(q):return [round(float(f),3) for f in (q.min(),q.max())]
        table[role][side]=dict(elbow=span(elbow),ext=span(ext),dev=span(dev),cuff=max(cuff),
            roll=span(roll),bend_step=max(bend),roll_step=max(step),world_step=max(full))
        x=145+col*651
        for line in [-40,0,40,80]:
            h=y-line*.60
            draw.line((x,h,x+594,h),fill='#586c81' if not line else '#2c3d4d')
            if line%80==0:text(x-27,h-9,str(line),'#a4b8c5')
        for q,color in zip((elbow,ext,dev,cuff,roll),colors):
            draw.line(list(zip(x+594*times/times[-1],y-.6*q)),fill=color,width=2)
        if role in ('Attack','Cast'):
            u=x+594*boundary/roles[role]
            for line in range(y-60,y+35,6):draw.line((u,line,u,line+3),fill='white')
graph.save(out/'angles.png')
(out/'speed.json').write_text(json.dumps(table,indent=2,default=float)+'\n')
print('Peak steps',*[max(t[k] for clip in table.values() for t in clip.values())
                       for k in ('bend_step','roll_step','world_step')])
