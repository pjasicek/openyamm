"""Report skirt angles in side projection and area changes between corresponding silhouettes."""
from level_review import render,worlds,final,sample,names,np,P
assert final
lines=[]
for clip in ('Walking','Walk2','Running','Sprint'):
    ts,world=worlds(clip)
    v=np.stack([sample(world,i)[names=='Scales'] for i in range(len(ts))]).reshape(len(ts),6,32,3)
    lines.append(clip+'   min degrees by panel, from front centre round to back and round again')
    for a,b,tag in [(0,2,'belt to hem'),(1,2,'lower course')]:
        f=v[:,a]-v[:,b]
        angle=np.degrees(np.arctan2(f[:,:,1],abs(f[:,:,2])))
        assert np.isfinite(angle).all()
        lines.append(tag+'   '+' '.join('%.2f'%s for s in angle.min(0)))
lines.append('Outline change as percent of union at nominal transitions. Front, side step, back, release, falling.')
for prop in (False,True):
    for i,size in enumerate([500,200,80,384,256,192,64],1):
        diff=[]
        for k,(az,el,c,t) in enumerate([(0,2,'Standing',0),(-90,4,'Running',.18),(162,4,'Standing',0),(-58,4,'Attack',1.05),(-30,33,'Death',.81)]):
            if prop:az,el=[(-60,16),(-90,8),(165,8),(-70,68),(28,29)][k]
            a,b=[(.68-render(l,c,t,az,el,prop,0,size,size,True)[:,:,0])/.58 for l in (0 if i==4 else i-1,i)]
            diff.append(100*np.sum(abs(a-b))/np.maximum(a,b).sum())
        assert np.isfinite(diff).all()
        lines.append(('bow' if prop else 'body')+' '+('S'+str(i-4) if i>=4 else 'LOD'+str(i))+'   '+' '.join('%.2f'%s for s in diff))
(P/'review/b/profile.log').write_text('\n'.join(lines)+'\n')
