"""FHP comparison plus segment containment by skew-ray parity on the welded rest surface."""
from bind import *
from details import tile,sheet
a,b,c=v[T].transpose(1,0,2)
d=np.array([.643,.37,.853])
e,f=b-a,c-a
p=np.cross(d,f)
det=dot(p,e)
den=np.where(abs(det)<1e-14,np.inf,det)
def inside(point):
    t=point-a
    q=np.cross(t,e)
    u=dot(t,p)/den
    w=(q@d)/den
    h=dot(f,q)/den
    return bool(np.sum((u>=0)&(w>=0)&(u+w<=1)&(h>0))%2)
checks={k:[inside(H[k]*(1-t)+B[k]*t) for t in (.1,.5,.9)] for k in keys
        if not k.endswith(('Sword','Hair','Knee','Elbow','Twist'))}
miss=[k for k,result in checks.items() if not all(result)]
print('Containment',3*len(checks),miss)
(W2/'fit.json').write_text(json.dumps(dict(donor_target_mm=proportions,inside=checks),indent=2))
if __name__=='__main__' and 'test' not in sys.argv:
    views=[]
    for j in range(4):
        side=j-2
        if j<2:
            b=basis(j*90)
            center=[0,0,875]
            scale=.345
        else:
            sd,s=sides[side]
            U,Y,Z=axes*[s,1,1]
            b=np.array([s*U,Z,-Y])
            center=H[sd+'Hand']+Z*70
            scale=2.88
        im=tile(b,center,scale,396,654,v,T,normals(v,T),tone)
        pen=ImageDraw.Draw(im)
        def line(a,c,colour,width=2):
            q=project(np.array([a,c]),b,center)[:,:2]*scale+[198,327]
            pen.line(list(map(tuple,q)),colour,width)
            for x,y in q:pen.ellipse((x-width,y-width,x+width,y+width),fill=colour)
        if j<2:
            for k,i in src.items():
                k2={1:38,58:60,64:66}.get(i,i+1)
                line(H['Pelvis']+rest[i,:3,3],H['Pelvis']+rest[k2,:3,3],'#feaa5f')
        for k in keys:
            if k not in checks:continue
            if j>=2 and not (k.startswith(sd) and any(t in k for t in digits+['Hand'])):continue
            line(H[k],B[k],'#106257',4 if j>=2 else 2)
            line(H[k],B[k],'#77ffdc',2 if j>=2 else 1)
        views.append((['FHP   /   fitted     •     front','FHP   /   fitted     •     side','Left   /   staff','Right   /   relaxed'][j],im))
    sheet('s2/fit',4,views)
    assert not miss
