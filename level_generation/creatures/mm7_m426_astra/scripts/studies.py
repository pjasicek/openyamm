"""Paired pose checks and reference bodies. Crop detail views without changing geometry."""
from review import *
from grip import clearance
import sys
cases=json.loads((work/'controls.json').read_text())
staff=np.load(work/'wand.npz')
def trial(name):
    return np.load(work/(name+'.npz'))['v']
def shot(name,a,center,span,w=360,h=390,pitch=0,dist=0,mask=None,axes=None,show=True):
    v=trial(name) if name else V
    t=T
    g=tone
    if not name:n=N
    else:
        n=normals(v,T)
        skull=(T.max(1)<sections['head'])
        if name.startswith('neck'):
            R=np.array(cases[name]['controls']['Head'][4])
            head=skull&(tags!='Hair')
            n[head]=N[head]@R.T
        else:n[skull]=N[skull]
    if mask is not None:t,n,g=t[mask],n[mask],g[mask]
    if name and 'wand' in cases[name] and show:
        pole=np.array(cases[name]['wand'])
        R=np.array(cases[name]['staff_axes'])
        v=np.vstack((v,pole))
        t=np.vstack((t,staff['tri']+len(V)))
        n=np.vstack((n,staff['normals']@R.T))
        g=np.r_[g,staff['tone']]
    if axes is None:axes=camera(a,pitch)
    return draw(v,t,n,g,axes,center,w,h,h/span,dist)[0]
def grip_checks():
    name='carry'
    R=np.array(cases[name]['hand_frame'])
    q=(trial(name)-cases[name]['hand_base'])@R
    hand=T[np.isin(tags,['Nail','Hand'])&(V[T[:,0],0]>0)]
    paths=sections['paths'][:5]
    fingers=np.unique([k for p in paths[1:] for row in p for k in row])
    palm=~np.isin(hand,[k for p in paths for r in p[1:] for k in r]).any(1)
    dist=clearance(q,hand,12)
    lo,hi=np.sort([q[paths[i][1],0].mean() for i in [1,4]])
    bins=round((hi-lo)/5)
    # Sample the pad surfaces too, so changing the number of loops doesn't alias the angular bins.
    pads=hand[np.isin(hand,fingers).all(1)]
    samples=np.vstack((q[fingers],q[pads].mean(1)))
    x,y,z=(samples-[0,-29.5,91]).T
    az=np.degrees(np.arctan2(-y,-z))
    use=(np.hypot(y,z)<37)&(np.hypot(y,z)>9)
    occupancy=np.histogram2d(x[use],az[use],bins=(bins,10),range=((lo,hi),(40,140)))[0]
    grip=dict(shaft_min_mm=float(dist.min()),palm_mm=float(dist[palm].min()),front_cover_pct=float(100*(occupancy>0).mean()))
    print(grip)
    (out/'grip.json').write_text(json.dumps(grip,indent=2))
def shoulders():
    for name in ['hang','carry','overhead','wide']:
        pics=[]
        for a in [0,-41,90,180]:
            high=name=='overhead'
            pics.append(shot(name,a,[0,0,1420 if high else 1320],815 if high else 632,460,415))
        sheet('shoulder_'+name,pics,2)
    sheet('arm_trial',[shot(k,a,[0,0,1240],1640,492,465) for k in ('hang','carry','overhead','wide')
                       for a in (0,-41,90,180)],4)
    sheet('leg_trial',[shot(k,a,[0,-40,515],1240,565,455) for k in ('stride','knee') for a in (0,90,-140)],3)
    # Expose the far panel of each layer and both complete legs.
    x,_,z=V[T].mean(1).T
    hem=(tags=='Gold')&(z<225)
    far=(x<0)&(z<1020)
    hide=np.isin(tags,['Leg','Foot'])|(far&(np.isin(tags,['Lining','Skirt','Border','Cloak'])|hem))
    sheet('leg_cut',[shot(k,90,[0,-50,512],1220,590,470,mask=hide) for k in ('stride','knee')],2)
    names=[k for k in cases if k.startswith('neck')]
    sheet('neck_trial',[shot(k,a,[0,0,1530],720,350,380) for k in names for a in (90,180)],4,[k for k in names for a in (90,180)])
def details():
    pics=[]
    labels=[]
    for side in (-1,1):
        m=np.diag([side,1,1])
        x,y,h=np.array(sections['axes'])@m
        for direction in (y,-y,x,-x):
            U=unit(np.cross(-h,direction))
            axes=np.array([U,-h,direction])
            pic=shot(None,0,m@sections['base']+h*81,224,320,388,axes=axes,mask=np.isin(tags,["Hand","Nail","Cuff","Gold"])&(V[T[:,0],0]*side>350))
            pics.append(pic)
            labels.append(('Right' if side<0 else 'Left')+'  /  '+('back','palm','little finger','thumb')[(len(labels)%4)])
    sheet('hands',pics,4,labels)
    for name in ('carry','right_grip'):
        fist(name)
    sheet('feet',[shot(None,a,[0,-81,61],436,640,353,pitch=b,mask=np.isin(tags,['Leg','Foot'])) for a,b in
                 [(0,18),(-45,20),(90,2),(180,7),(27,-31),(0,56)]],2)
    sheet('wand',[draw(staff['v'],staff['tri'],staff['normals'],staff['tone'],camera(a),[0,0,144],250,720,1.30)[0] for a in [0,48,90]],3)
def fist(name):
    R=np.array(cases[name]['hand_frame'])
    sign=1 if name=='carry' else -1
    center=cases[name]['hand_base']+R@[0,-24,71]
    pics=[]
    for d in ([0,-1,0],[-1,-.35,.2],[0,1,0],[1,-.35,.24]):
        a=unit(R@d)
        u=unit(np.cross(-R[:,2],a))
        axes=np.array([u,np.cross(a,u),a])
        pics.append(shot(name,0,center,175,414,414,axes=axes,mask=np.isin(tags,["Hand","Nail","Cuff","Gold"])&(V[T[:,0],0]*sign>350)))
    sheet('fist' if sign==1 else 'fist_right',pics,2)
if __name__=='__main__':
    grip_checks()
    details()
    shoulders()
