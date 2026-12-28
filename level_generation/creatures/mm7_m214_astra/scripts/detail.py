"""Neutral high relief and matching clay views. Keep the LOD0 face id for each child."""
from film import *
from scipy.sparse import csr_matrix
from numpy import exp, sin, cos, pi, clip
def neighbors(t,n):
    a=t.ravel()
    b=t[:,[1,2,0]].ravel()
    weights=1/np.maximum(np.bincount(a,minlength=n),1)
    return csr_matrix((weights[a].astype('f'),(a,b)),shape=(n,n))

def split(v,t):
    # Subdivide shared seams as one edge. The two sets of positions are bind and Standing.
    a=t.ravel().astype('int64')
    b=t[:,[1,2,0]].ravel()
    edges,ix=np.unique(np.minimum(a,b)*len(v)+np.maximum(a,b),return_inverse=True)
    assert 2*len(edges)==len(a)
    c,d,e=(ix.reshape(-1,3)+len(v)).T
    i,j,k=t.T
    f=np.stack([i,c,e,c,j,d,e,d,k,c,d,e],1).reshape(-1,3).astype('i')
    # Loop subdivision. The interior edge stencil includes both opposite
    # corners, avoiding the flat patches left by linear midpoint refinement.
    mid=(v[edges//len(v)]+v[edges%len(v)])*.375
    np.add.at(mid,ix.ravel(),v[t[:,[2,0,1]].ravel()]*.125)
    adj=neighbors(t,len(v))
    alpha=np.where(np.bincount(a)==3,.5625,.375).astype('f')[:,None]
    return np.vstack([v+alpha*(adj@v-v),mid]),f

def norm(v,t):
    n=np.zeros_like(v)
    for k in range(0,len(t),150000):
        tri=t[k:k+150000]
        a,b,c=v[tri].transpose(1,0,2)
        d=unit(np.cross(b-a,c-a))
        for i in tri.T: np.add.at(n,i,d)
    return unit(n)

def build():
    global x,y,z
    posed=frames('Standing')[0][0]
    v=np.c_[V,posed].astype('f')*1000
    f=T.astype('i')
    for _ in range(4): v,f=split(v,f)
    adj=neighbors(f,len(v))
    src=np.arange(len(T),dtype='i').repeat(256)
    print('topology',len(v),len(f),flush=True)
    mat=g['mat'][src].astype('i')
    codes={name:k for k,name in enumerate(g['mats'])}
    label=np.full(len(v),-1,dtype='i')
    label[f]=mat[:,None]
    amt=np.zeros(len(v),dtype='f')
    def ga(x,s): return exp(-(x/s)**2)
    def step(v): return clip(v,0,1)
    def fold(x,w): return ga(x,w)-.64*ga(x-1.42*w,.7*w)
    def region(*tags):
        global select,X,x,y,z
        select=np.isin(label,[codes[k] for k in tags])
        X,y,z=v[select,:3].T
        x=abs(X)
    region('Face')
    # Lower lid, glabella and the cheek turn at the wing of the nose.
    x,y,z=x/1.08,(y+6)/1.08-6,(z-1610)/1.08+1610
    eyeline=1610+.105*(x-31)+.009*(x-31)**2
    amt[select]=step((-y-36)/34)*(
       -.31*ga(z-eyeline+10,1.3)*ga(x-32,14)+.49*ga(z-eyeline+6,3.2)*ga(x-33,14)
       -.28*ga(z-eyeline+16,1.55)*ga(x-44,10)
       -.20*ga(x-6-.2*(z-1624),1.75)*ga(z-1627,9)
       +.86*ga(z-1573,13)*ga(x-40,15)
       -.095*ga(x-15+.64*(z-1565),2.3)*ga(z-1555,14)
       -.31*ga(x-5,1.9)*ga(z-1555,6)
       -.4*ga(z-1528,1.8)*ga(x,12))
    region('Lip')
    amt[select]=.09*cos(.95*x+.07*z)+.045*sin(2.07*X-.11*z)
    region('Neck')
    amt[select]=.86*fold(x-32-.31*(z-1494),5.5)*step(-y/15)
    region('Skin')
    amt[select]=step((-y-25)/38)*ga(z-1056,69)*(
        -1.32*ga(x,6)-2.5*ga(x,5)*ga(z-1026,6)+1.85*ga(x-38,29)
        -1.45*ga(x-63-.15*(z-1056),7)+1.37*ga(z-967-.68*x,9))
    amt[select]+=step((-y-22)/29)*ga(z-1390,75)*(
        1.65*fold(z-1424-.31*x+.002*x*x,4.7)*ga(x-28,26)-.69*ga(x,7))
    # Slightly raised knuckles, then two fine creases on the pads at each hinge.
    for side in 'LR':
        pts=select&(abs(v[:,0])>265)
        pts&=v[:,0]>0 if side=='L' else v[:,0]<0
        xyz=v[pts,:3]
        hi=np.zeros(len(xyz))
        for digit in range(5):
            links=[np.where(g['names']==f'B_{side}_Finger{digit}{k}')[0][0] for k in ('',1,2)]
            for j in links:
                local=(xyz-g['pos'][j]*1000)@g['R'][j]
                t=local[:,0]
                r=np.linalg.norm(local[:,1:],axis=1)
                influence=ga(r,16 if j==links[0] else 11)
                hi+=influence*(.86*ga(t,5)-.55*ga(t+3,1.2)-.43*ga(t-3,1.3))
        amt[pts]+=hi
    region('Cord')
    amt[select]=np.where(z<470,1.36,.51)
    region('Arm')
    d=(x-247)*.43-(z-1187)*.903
    amt[select]=1.7*ga(y+31,29)*ga(d+90,61)-1.0*ga(d+6-.1*y,4)*step(-y/20)
    region('Foot')
    amt[select]=step((z-16)/20)*ga(y+72,60)*(.77*ga(x-183+.18*(y+50),4.6)+.88*ga(x-202-.17*(y+50),5.2))
    # Raised nail plate with a narrow cuticle lip. The toe pads are one surface.
    for i,xc in enumerate((158,181,199,215,229)):
        yc=-185+26*(i/4)**2
        u=(x-xc)/(8.7-1.08*i)
        t=(y-yc)/(7.3-.76*i)
        r=(u**4+t**4)**.25
        amt[select]+=step((z-10)/5)*(.96*step(3-2.6*r)-.56*ga(r-1,.17))
    region('Vest')
    # Tension runs out from the two buttoned tabs. Shallow drape across the back.
    side=step((x-29)/39)
    front=step((-y+34)/67)
    left=.5*np.sign(X)
    amt[select]=side*(front*(
       3.1*fold(z-1162-.55*(x-48)+6*left,8)*ga(x-92,49)
       +2.6*fold(z-1197+.29*(x-43),6.2)*ga(x-73,41)
       +2.05*fold(z-1244+.47*(x-106),10)*ga(x-109,24)
       +1.69*fold(x-79+.31*(z-1381),7)*ga(z-1388,55))+
       (1-front)*(2.8*fold(z-1181-.42*x+left*21,10)+2*fold(z-1233+.33*x,7)
                  +2.4*fold(z-1318+.66*(x-68),12)*ga(x-84,45)))
    # Rolled binding rises above a raised cloth facing, with a seam beside it.
    edge=(label==codes['Edge'])&(v[:,2]>1110)&(abs(v[:,0])<170)
    from scipy.spatial import cKDTree
    gap=cKDTree(v[edge,:3]).query(v[select,:3])[0]
    amt[select]+=2.85*step(gap/9)-1.12*ga(gap-7,1.9)
    amt[edge]+=1.45
    region('Trousers')
    # Compressed behind the knee and pulled toward the hip, with a cloth seam at each side.
    k=x-(130-.15*(z-546))
    back=step((y+27)/49)
    offset=np.sign(X)*5.5
    amt[select]=(
       5.65*fold(z-871+.72*(x-49)-.0027*(x-49)**2+offset,10)*ga(x-54,48)
       +4.74*fold(z-859-.46*(x-140)+.002*(x-140)**2-offset,6.8)*ga(x-147,32)
       +2.63*fold(z-690+.53*k+.003*k*k+offset*4,11)*ga(k+13,39)
       +4.6*fold(z-593+.23*k-.003*k*k-offset*2,11)*ga(k-9,46)
       +4.55*fold(z-501-.38*k+offset,8)*ga(k+15,45)
       +back*(4.4*fold(z-539+.22*k,8.5)+3.3*fold(z-565-.12*k-offset,7))
       +2.5*fold(z-455-.8*k-offset,8.4)*ga(k-9,43)
       +1.7*fold(z-308-.42*k+offset,8)*ga(k-29,23)
       +1.6*fold(y-8,4.6)*step(k/24)*step((z-456)/38))
    region('Flap','Pocket')
    amt[select]=1.62*fold(abs(y+18)-42,4.6)+1.65*fold(z-725,5)+2.46*fold(y+25-.31*(z-768),9)*ga(z-743,54)
    # Brushed wool nap in irregular groups. The final weave belongs to the material.
    region('Vest','Trousers','Flap','Pocket','Collar')
    # Random fibre clusters avoid intersecting waves across the seat.
    rng=np.random.default_rng(214)
    amt[select]+=rng.normal(0,.12,len(X))
    region('Guard','Wrap')
    d=(x-247)*.43-(z-1187)*.903
    amt[select]=1.25*fold(d+.32*y-211,4.2)+1.12*fold(d-.16*y-99,5)+1.24*fold(y-.08*d,4.5)
    amt[select]+=.92*fold(d+.43*y-174,4.7)*ga(y+5,28)+.91*fold(d-.39*y-184,3.8)*ga(y-21,23)
    amt[select]+=rng.normal(0,.135,len(X))
    region('Pouch','Tab')
    t=(x-144)
    a=(X+154)*.542-(z-1513)*.84
    width=(X+154)*.84+(z-1513)*.542
    amt[select]=np.where(z>1040,.29*sin(.28*X+.04*z)*cos(.22*z-.11*y)+.21*cos(.68*X+.21*y-.35*z)+1.19*fold(width+24,4.1)+1.28*fold(a+width*.49-453,7)
       +.95*fold(a-width*.42-124,4.2)+.9*ga(a-420,4),ga(z-974,55)*(
        1.49*fold(z-941+.33*y,6)+1.32*fold(y+28-.38*(z-940),5.7)))
    amt[select]+=rng.normal(0,.215,len(X))+.94*fold(a-307+.55*width,6)*ga(width-24,28)
    region('Feather','Fletch')
    amt[select]=rng.normal(0,.063,len(X))
    # Average the brush falloff across the shared vertices of the material boundaries.
    for _ in range(3): amt=.42*amt+.58*(adj@amt)
    assert np.isfinite(amt).all() and len(f)==len(src)
    print('relief min max mm',amt.min(),amt.max())
    for k in (0,3):
        q=v[:,k:k+3]
        q+=amt[:,None]*norm(q,f)
    v*=.001
    np.savez(P/'work/detailed.npz',v=v[:,:3],f=f,source=src,mat=mat.astype('uint8'),mats=g['mats'])
    return v[:,3:],f,src

def show(v,f,src):
    n=norm(v,f)
    tags=g['parts'][g['part']]
    def mask(*p): return (np.isin(tags,p)[T].sum(1)>=2)[src]
    active_hi=active[src]
    # Use plain clay except for the eye and the lash and lip rims.
    shade=np.where(np.isin(g['mats'][g['mat']],['Eye','Iris','Pupil','Limbus','Brow','Lash','Lip']),
                   (tone/.47)**.47,1).astype('f')[src]
    def image(a,w,h,ctr,span,el=0,mask=active_hi,persp=0):
        b=basis(a,el).astype('f')
        q=project(v,b,np.asarray(ctr,dtype='f'),persp)
        q*=h/span
        q[:,0]+=w/2
        q[:,1]+=h/2
        keep=(q[:,0]>-18)&(q[:,0]<w+18)&(q[:,1]>-18)&(q[:,1]<h+18)
        vis=mask&keep[f].any(1)
        u,down,back=b
        key=unit(-.52*back-.71*u-.72*down)
        light=(46+128*np.maximum(0,n@key)+48*np.maximum(0,n@-back)
               +112*np.maximum(0,n@unit(.65*back+.7*u-.45*down))**2).astype('f')
        tris=f[vis]
        h0=shade[vis]
        img,depth=draw(q,tris,w,h,2,light[tris]*h0[:,None])
        for gap in (3,8,15):
            for d in (-gap,gap):
                for axis in (0,1):
                    diff=depth-np.roll(depth,d,axis)
                    img-=2.5*np.clip((diff/gap-.14)*3.9,0,1)*np.clip(3.5-diff/gap,0,1)
        rgb=np.where(depth>1e4,88,img)
        return Image.fromarray(rgb.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
    highhead=mask('Head','Neck','Chest','Collar','Arm.L','Arm.R')
    head_pts=frames('Standing')[0][0,tags=='Head']
    ctr=.5*(head_pts.max(0)+head_pts.min(0))
    ctr[2]=1.619
    sheet([image(a,800,850,ctr,.265,mask=highhead) for a in (0,-38,-90,180)],4).save(OUT/'detailed_head.png')
    pairs=[]
    for i,a in enumerate((0,-45,-90,-135,-180)):
        spr=Image.open(P.parent/f'mm7_m214/native/m214sa{i}.png').convert('RGBA')
        spr=spr.crop(spr.getbbox())
        spr=spr.resize((round(spr.width*581/spr.height),581),Image.Resampling.NEAREST)
        tile=Image.new('RGB',(540,620),(88,88,88))
        tile.paste(spr,((540-spr.width)//2,14),spr)
        pairs.extend([tile,image(a,540,620,[0,0,.864],1.853)])
    sheet(pairs,2,mode='RGB').save(OUT/'detailed.png')
    print('whole and head',flush=True)
    sheet([image(a,452,470,c,h,e) for a,c,h,e in [
        (-90,[-.11,.02,.36],.445,0),(38,[.12,0,.36],.445,0),
        (-30,[0,-.08,.095],.46,30),(60,[0,-.08,.095],.46,32),
        (-19,[0,-.08,1.2],.65,8),(-155,[0,.06,1.29],.73,7),
        (28,[0,-.01,.92],.52,10),(-159,[0,.01,.90],.50,5)]],4).save(OUT/'detailed_costume.png')
    J=frames('Standing')[1]
    hands=[]
    for sd in ['R','L']:
        hand=mask('Hand.'+sd,'Mail.'+sd,'Bow','String')
        k=J['B_'+sd+'_Hand'][0,:,3]
        p=J['B_'+sd+'_Finger2'][0,:,3]
        hands.extend(image(a,386,388,.48*k+.52*p,.28,e,hand) for a,e in [(0,18),(92,10),(167,-18)])
    sheet(hands,3).save(OUT/'detailed_hands.png')
if __name__=='__main__':
    import sys
    surface=build()
    if 'bake' not in sys.argv:show(*surface)
