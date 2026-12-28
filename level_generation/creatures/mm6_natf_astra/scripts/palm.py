from stage import *
from detail import subdiv
s=Stage().load('Standing')
sel=np.char.startswith(s.own,'B_L_Finger')|(s.own=='B_L_Hand')
hand=s.pose(0)
f=s.f[sel[s.f].all(1)]
leaf=s.prop('LeafShield',0)
_,ff,_,tag=s.props['LeafShield']
grip=ff[(tag[ff]=='Grip').all(1)]
with (A/'grip.txt').open('w') as log:
    for label,v,tri1,w,tri2 in [('grip on hand',leaf,grip,hand,f),('hand on grip',hand,f,leaf,grip)]:
        surface=Tree(w,tri2)
        p,t=subdiv(v,tri1,5,0)
        p=p[np.unique(t)]
        d=surface.signed(p)
        inner=surface.inside(p[d<0]) if (d<0).any() else np.empty(0,bool)
        print(label,len(p),'samples',round(float(1000*np.abs(d).min()),4),'mm closest',
              int((d<0).sum()),'normal flags',int(inner.sum()),'also inside by parity',file=log)
        assert not inner.any()
    # The whole hand and its mount are rigid relative to each other.
    err=0
    for clip in s.clips:
        s.load(clip)
        for i in range(len(s.t)):
            a=s.B['LeafShield'][i]
            p=(s.pose(i)[sel]@C-a[:3,3])@a[:3,:3]
            if i==0 and clip==s.clips[0]:rest=p.copy()
            err=max(err,np.linalg.norm(p-rest,axis=1).max())
    print('max deviation from grip-relative position',err*1000,'mm',file=log)
    s.load('Cast')
    hand=sample(s,.43)('B_R_Hand')
    for axis,sign,label in [(0,-1,'fingers'),(2,1,'palm')]:
        v=C@hand[:3,axis]*sign
        print(label,'x, forward, z',np.round(v*[1,-1,1],4),'off forward',np.arccos(-v[1])*180/np.pi,file=log)
# All six anchors must connect to the hide via leather, with no metal on the face.
from contact import gap,topo
v,f,c,material=s.props['LeafShield']
def mesh(faces,tags,n):
    return topo(faces,np.isin(tags,n))
with (A/'grip.txt').open('a') as log:
    tabs=np.flatnonzero(material=='Tab').reshape(6,-1)
    for i,idx in enumerate(tabs):
        a=topo(f,np.isin(np.arange(len(v)),idx))
        for other in ['Hide','Hook' if i>=4 else 'Mount']:
            d,n=gap(v,a,mesh(f,material,other),{})
            print('Tab',i,other,'edges meeting',n,file=log)
            assert n
    for other in ['Mount','Hook']:
        d,n=gap(v,mesh(f,material,other),mesh(f,material,['Tan','Green']),{})
        print(other,'to leaf face',round(d,3),'mm',n,'crossings',file=log)
        assert not n
    s.load('Standing')
    v,f,c=s.scene(12,keep=['ForearmBlade'])
    label=np.r_[s.labels,s.props['ForearmBlade'][3]]
    for piece in ['Pommel','Ivory','Ring']:
        d,n=gap(v,mesh(f,label,piece),mesh(f,label,['Cuff.R','Cuff.Down.R']),{})
        print(piece,'to cuff',round(d,3),'mm',n,'edges meeting',file=log)
    # Radial overlap in the ring's own plane, all around the forearm.
    a=s.B['ForearmBlade'][12]
    local=(v@C-a[:3,3])@a[:3,:3]
    t=np.deg2rad(np.arange(360)+.5)
    rays=np.c_[np.sin(t),0*t,np.cos(t)]
    origin=np.tile(local[label=='Ring'].mean(0)+[0,.00001,0],(len(t),1))
    def radius(piece):
        return Tree(local,f[(label[f]==piece).all(1)]).ray(origin,rays)[0]
    overlap=1000*(radius('Cuff.Down.R')-radius('Ring'))
    print('360 cuff to inner ring radial overlaps mm',overlap.min(),overlap.max(),file=log)
    assert np.isfinite(overlap).all() and (overlap>0).all()
