"""Visible levels and colour tiers, attachments, motions and extreme poses from ready."""
from show import *
import sys
S=Studio()
def film(k):
    s=S.load(k).clips
    ids=pick(s,12)
    if k=='Attack':ids=[0,3,6,8,10,11,12,13,14,15,16,17,18,20,23,28]
    if k=='Cast':ids=[0,5,8,10,11,12,13,15,19,23,31,len(s.t)-1]
    if k=='Dead':ids=[0]*4
    if k=='Death':ids=[0,5,9,12,15,18,21,24,27,30,34,len(s.t)-1]
    labels=[];pics=[]
    def frame(i,az,el):
        v=np.vstack((s.pose(i),s.prop('ForearmBlade',i) if s.props else
               (S.geometry(i,0,['blade'],False,None)[0][0]),S.geometry(i,0,['shield'],False,None)[0][0]))
        a,e=np.radians([az,el])
        r=np.array([np.cos(a),np.sin(a),0])
        d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
        u=np.cross(d,r)
        M=np.array([r,u,d])
        b=v@M.T
        return (b.max(0)+b.min(0))*.5@M,max(1.82,np.ptp(b[:,0])/.94,np.ptp(b[:,1]))*1.065
    for az in (0,-90):
        for j,i in enumerate(ids):
            a=az
            e=0
            if k=='Dead':
                a=[0,-50,-90,180][j]
                e=15 if az==0 else 68
            at,h=frame(i,a,e)
            if k not in ('Death','Dead'):at[2]=max(at[2],.80)
            pics.append(S.render(i,a,e,at=at,size=h,wh=.94,res=332,ss=1))
            labels.append(f'{k}   {s.t[i]:.3f}s   {a:+} / {e:+}')
    assert len(pics)==2*len(ids)
    board(pics,4 if k=='Dead' else len(ids)//2,D/f'film_{k}.png',labels)
def attack():
    cells=[];labels=[]
    for k,ids in [('Attack',[8,12,15,16,17,21]),('Cast',[5,9,12,13,14,18])]:
        S.load(k)
        for i in ids:
            cells.append(S.render(i,0,at=(0,0,1.49),size=3.97,res=405,wh=1,ss=2,persp=2.86,tier=2))
            labels.append(f'{k}   {S.clips.t[i]:.3f} s')
    board(cells,6,D/'victim.png',labels)
    S.load('Attack')
    s=S.clips
    cells=[]
    for a in (0,-90):
        im=S.render(16,a,at=(0,-.38,1.),size=2.64,res=820,wh=1,ss=2)
        draw=ImageDraw.Draw(im)
        for k,color in [('B_R_Hand','#94e3ef'),('B_L_Hand','#96db87'),('BladeTip','#fcbc56')]:
            pts=[]
            for i in range(len(s.t)):
                x,y,z=s.point(k,i)
                pts.append((410+(x if a==0 else -y-.38)*820/2.64,410-(z-1)*820/2.64))
            draw.line(pts,fill=color,width=2)
            for i,(x,y) in enumerate(pts):
                r=6 if i==16 else 3
                draw.ellipse((x-r,y-r,x+r,y+r),fill='white' if i==16 else color)
                if i in (0,5,9,12,14,15,16,17,19,22,26) and k=='BladeTip':draw.text((x+4,y-15),str(i),fill='white')
        for j,(k,color) in enumerate([('Right hand','#94e3ef'),('Left hand','#96db87'),('Blade tip at 30 Hz','#fcbc56'),('Frame 16','#fff')]):draw.text((14,16+j*18),k,fill=color)
        cells.append(im)
    board(cells,2,D/'trajectory.png')
def hands():
    s=S.load('Standing').clips
    cells=[];labels=[]
    for side,angles in [('R',[0,-80,-145]),('L',[-44,0,27])]:
        at=s.point('B_'+side+'_Hand',12)
        for a in angles:
            cells.append(S.render(12,a,-12,at=at+[0,-.014,-.017],size=.395,res=500,wh=.99,ss=2))
            labels.append(side+'   '+str(a))
    for k,i,a in [('Attack',15,0),('Attack',16,-40),('Cast',13,0)]:
        S.load(k)
        p=s.point('B_R_Hand',i)
        cells.append(S.render(i,a,at=p,size=.418,res=500,wh=.99,ss=2))
        labels.append(f'{k}  R  {s.t[i]:.3f} s')
    board(cells,3,D/'hands.png',labels)
    S.load('Standing')
    board([S.render(12,a,at=(0,0,1.32),size=.70,res=580,wh=1,ss=2,keep=['body']) for a in [0,-65,180]]+
          [S.render(12,a,at=s.point('ForearmBlade',12)+[0,0,.135],size=.46,res=580,wh=1,ss=2) for a in [0,-65,-150]],3,D/'finish.png')
def sizes(level,shadow=False):
    height=[400,256,192,64][level] if shadow else [0,500,200,80][level]
    a='shade' if shadow else 'switch'
    pics=[];labels=[]
    for part in ['body','blade','shield']:
        g=S.models[part]
        count=lambda l:sum(g.d['accessors'][p['indices']]['count']//3 for p in g.d['meshes'][l]['primitives'])
        for j in [0,1]:
            l=level if j else max(0,level-1)
            sh=shadow and (level>0 or j)
            S.load('Standing')
            keep=['body','blade','shield'] if part=='body' else [part]
            az=0 if part=='body' else -72 if part=='blade' else 88
            x=np.vstack([r[0] for r in S.geometry(12,0,[part],False,None)])
            at=.5*(x.min(0)+x.max(0))
            size=1.84
            medium=S.render(12,az,at=at,size=size,res=height,wh=.73,ss=2,level=l,shadow=sh,mono=shadow,keep=keep)
            full=S.render(12,az,at=at,size=1.85 if part=='body' else .94 if part=='blade' else 1.65,
                          res=600,wh=.73,ss=1,level=l,shadow=sh,mono=shadow,keep=keep)
            from review import fill,pair
            pics.append(pair(fill(medium,600,int(height*.73)),full))
            labels.append(f'{part}    {"shadow " if sh else "LOD "}{l}    {count(l+4*int(sh))} tris    /    {height} px frame + enlarged')
    board(pics,2,D/f'{a}_{level}.png',labels)
def wide(l):
    cells=[];tags=[]
    for k,i,az,el,tier,at,h in [('Standing',12,0,0,0,[0,0,.83],1.83),('Standing',12,-90,0,1,[0,0,.83],1.83),('Standing',12,180,0,2,[0,0,.83],1.83),
          ('Attack',13,-90,0,0,[0,-.12,1],2.65),('Cast',13,-90,0,2,[0,-.22,.96],2.6),('Running',8,-90,0,1,[0,0,.86],2.3),('Death',26,15,44,2,[0,.36,.63],2.4)]:
        S.load(k)
        for m in [l-1,l]:
            cells.append(S.render(i,az,el,at=at,size=h,res=380,wh=1,level=m,tier=tier))
            tags.append(f'{k}   {604+tier}   LOD {m}')
    board(cells,4,D/f'far_{l}.png',tags)
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='levels':
            for l in [3,2,1]:
                sizes(l)
                wide(l)
            for l in range(4):sizes(l,True)
        elif job=='impact':attack()
        elif job=='films':
            for k in S.clips.clips:film(k)
            attack()
            hands()
        elif job=='tiers':
            for t in (0,1,2):detail(S,t);models(S,t)
