"""Local pigment and seam edits on the reduced Meshy colour. Distances are in bind millimetres."""
from texels import *
from PIL import Image
import sys,json
from scipy.spatial import cKDTree
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill
from tier_textures import LUMA
work=P/'work'
out=P/'textures'
d=np.load(work/'bound.npz')
V,T,tags=d['v']*1000,d['tri'],d['tag']
sec=json.loads((work/'sections.json').read_text())
def sat(x):return np.clip(x,0,1)
def bell(x,w):return np.exp(-np.square(x/w))
def blend(a,b,t):return a+(b-a)*sat(t)[...,None]
def ids(tag):return np.unique(T[tags==tag])
def line_dist(points,line):
    a=line[:-1]
    d=line[1:]-a
    denom=(d*d).sum(-1)
    result=[]
    for p in np.array_split(points,1+len(points)//15000):
        delta=p[:,None]-a
        t=sat((delta*d).sum(-1)/denom)
        result.append(np.sqrt(np.square(delta-t[...,None]*d).sum(-1).min(-1)))
    return np.concatenate(result)
def surface_distance(points,t):
    # Dense sampling of the chain gives its soft contact shadow on the neck.
    a,b,c=V[t].transpose(1,0,2)
    samples=np.vstack([a+(b-a)*i/10+(c-a)*j/10 for i in range(11) for j in range(11-i)])
    return cKDTree(samples).query(points)[0]
def field():
    # The shoulder seam on both sheets samples the same skin, through the arm's shadow.
    edge=V[np.intersect1d(ids('Skin'),ids('Arm'))]
    edge=edge[edge[:,0]>0]
    return np.vstack([edge,edge[0]])
def skin(part,p,old,fine):
    x,y,z=p.T
    ax=abs(x)
    r,g,b=old.T
    c=old.copy()
    shifts={'Face':[-7,-3,-3],'Ear':[-7,-3,-3],'Neck':[-10,-6,-5],'Skin':[-10,-6,-5],
            'Foot':[-17,-15,-9],'Arm':[-21,-30,-18],'Leg':[-16,-19,-12],'Hand':[-15,-15,-10]}
    c+=shifts[part]
    if part in ('Arm','Skin','Leg','Hand','Foot','Neck'):
        # Replace spill at the edges of metal and clothing only. Retain the drawn skin variation.
        repair=(r<164)|(g<103)|(b<75)|(g>190)|(r-g<28)|(r-g>90)|(g-b>56)|(g-b<17)
        if part=='Skin':repair|=(z<1365)&(ax<38)&(y<-110)&(b<96)
        if part=='Arm':repair|=(b>g-21)
        if part=='Neck':repair|=(r<178)&(y>-62)
        if repair.any():
            c[repair]=cKD_fill(p,c,~repair,repair)+fine[repair,None].clip(-4,4)*.45
        if part in ('Skin','Arm'):
            dist=line_dist(np.column_stack((ax,y,z)),field())
            c=blend(c,np.array([189.,132.,107.]),1-(dist-4)/18)
            # Bring down the direct highlight over the clavicles through the shared shoulder ring.
            c-=bell(ax-112,98)[:,None]*bell(z-1360,89)[:,None]*[13,14,12]
        if part in ('Arm','Foot','Hand','Leg'):
            # Blunt the strong red shadows on the distal digits.
            c=blend(c,np.array([189.,132.,107.]),.32*sat((128-c[:,1])/22))
        if part=='Skin':
            distance=surface_distance(p,T[tags=='Chain'])
            c*=1-(.16*bell(distance,3.8)+.065*bell(distance,8))[:,None]
            m=(z<1364)&(y<-118)
            c[m]*=(1-.065*bell(x[m],8)*bell(z[m]-1323,53))[:,None]
    if part=='Foot':
        for tip in sec['toes']:
            a=V[tip].mean(0)
            w=np.ptp(V[tip,0])*.42
            nail=bell(ax-a[0]+1,w)*bell(y-a[1]-7,6)*sat((z-a[2]+2)/4)
            c+=nail[:,None]*[31,29,25]
    if part=='Hand':
        for path in sec['paths']:
            end=V[path[-2]]
            k=np.argmin(end[:,1]) if end[:,0].mean()<0 else np.argmax(end[:,1])
            nail=bell(np.linalg.norm(p-end[k],axis=-1),4.8)
            c+=nail[:,None]*[35,30,26]
    if part in ('Face','Ear'):
        # The draw projects the earring onto the lobe and the edge of the cheek as well.
        fleck=(ax>53)&(z<1588)&((g-b>43)|(g>153))
        if fleck.any():c[fleck]=cKD_fill(p,c,~fleck&(g-b<35)&(g>75)&(r>125),fleck)
        c+=bell(z-1597,18)[:,None]*sat((ax-58)/13)[:,None]*[6,6,6]
    if part=='Face':
        blush=bell(ax-48,22)*bell(z-1608,17)
        c+=blush[:,None]*[-3,3,2]
        c+=bell(ax-53,18)[:,None]*bell(z-1580,39)[:,None]*[4,4,3]
        socket=bell(ax-32,21)*bell(z-1636,17)
        c+=socket[:,None]*[12,11,8]
        # The drawn brows are higher than the sculpted hint. Soften their inner shadow.
        c+=bell(ax-13,7)[:,None]*bell(z-1648,9)[:,None]*[9,8,7]
    # Common rose-peach midtone, leave the painted value and local blush.
    l=c@LUMA
    target=np.array([1.,.705,.6])
    c=blend(c,l[:,None]*target/(target@LUMA),.65)
    # Increase chroma without moving Rec.709 luma.
    c+=(c-(c@LUMA)[:,None])*.066
    if part=='Neck':
        c=blend(c,np.array([104,40,13]),sat((y-1)/5)*sat((1520-z)/10))
    return c+(2 if part in ('Arm','Skin','Face','Foot','Neck') else 4)
def cKD_fill(p,c,good,m):
    valid=np.flatnonzero(good)
    near=cKDTree(p[valid]).query(p[m],k=5)[1]
    return c[valid[near]].mean(1)
def portrait(part,p,c,fine):
    x,y,z=p.T
    ax=abs(x)
    if part=='Hair':
        # Keep the painted fringe and flyaways, remove the skin-coloured holes behind the jaw.
        leak=(c[:,2]>36)&(z<1590)&(y>-50)
        # Continue the adjacent strand texture through the two earring shadows.
        donor=np.flatnonzero((c[:,2]<29)&(c[:,0]>112)&(c[:,1]<95))
        seek=p[leak].copy()
        seek[:,1]+=26
        near=cKDTree(p[donor]).query(seek,k=10)[1]
        c[leak]=c[donor[near]].mean(1)*.84+fine[leak,None].clip(-7,7)*.4
        # The draw already feathers individual strands over the border. Grade the skin below
        # those strands with the face so the UV fragment cannot expose the polygon edge.
        skin_edge=sat((c[:,2]-30)/46)*sat((z-1560)/26)
        c+=blend(np.full_like(c,[16,16,10]),np.array([-7,-3,-3]),skin_edge)
        c-=((1-skin_edge)*bell(z-1714,58))[:,None]*[6,4,1]
        c*=1-(.11*sat((y-10)/40)*sat((1560-z)/100)*sat((111-y)/55)
              +.085*(1-skin_edge)*bell(z-1698,21)*sat((-y-54)/45))[:,None]
        # Broad copper locks follow the swept-back original strands and curve into the loose fall.
        phase=x+.105*(z-1430)+6*np.sin((z-1360)/58+.018*x)
        locks=np.sin(phase*.146)+.52*np.sin(phase*.24+.9)
        c+=((1-skin_edge)*(.01*(c@LUMA-91).clip(-38,53)+
             (5+10*sat((y-28)/65))*locks*sat((y+15)/62)))[:,None]
        hair_color=np.array([1.,.366,.122])
        c=blend(c,(c@LUMA)[:,None]*hair_color/(hair_color@LUMA),.64*(1-skin_edge))
        # Continue copper hairs down the neck in the direction of the fall.
        flow=y+.1*(z-1500)+.16*ax+3*np.sin(.028*z+.022*y)
        ridge=6*np.sin(.23*flow)+3*np.sin(.55*flow+.1)+4*np.cos(1.7*flow)+3*np.sin(2.84*flow)
        value=101+ridge*1.35+fine.clip(-6,6)*.4+sat((y-2)/58)*33
        strand=value[:,None]*[1.,.364,.114]
        fade=sat((y+13+.07*(z-1500)+.07*ridge)/13)
        strand=blend(np.array([182,125,104]),strand,fade)
        c=blend(c,strand,sat((1573-z)/27)*sat((104-y)/40))
    if part in ('Iris','Pupil','Eye','Lash'):
        # Reinforce the limbus and put one reflection on the same side of both eyes.
        radius=np.hypot(ax-32.65,z-1635.35)
        if part=='Eye':
            c=blend(c,np.array([193,175,161]),.55*sat((1639-z)/5))
        if part=='Lash':c*=.6
        if part=='Iris':
            c=blend(c,np.array([88.,113.,96.])+.45*fine[:,None],.65)
            c*=(1-.48*sat((z-1635)/3)-.47*sat((radius-5.45)/1.25))[:,None]
        if part=='Pupil':c=blend(c,np.array([21.,18.,15.]),.89)
        glint=bell(x-np.sign(x)*32.65+1.6,.88)*bell(z-1636.3,.88)
        c=blend(c,np.array([253,250,231]),glint*1.35)
    if part=='Lip':c+=np.array([3,12,12])
    if part=='Brow':c+=np.array([-6,-3,-1])
    return c
def gold(part,p,c,fine):
    x,y,z=p.T
    valid=(c[:,0]>171)&(c[:,1]>115)&(c[:,2]<155)&(c[:,0]>c[:,2]*1.4)
    val=c@LUMA
    mid=np.median(val[valid]) if valid.any() else 200.
    # Preserve the returned highlights, suppress the lemon tint.
    edge=(val-mid).clip(-38,32)
    light=np.where(valid,edge,fine.clip(-11,11))
    if part=='Chain':light+=22
    if part=='Earring':light+=13
    if part=='Belt':
        # Repeat the plates at the actual mesh divisions.
        phase=np.arctan2(x*.89,-y-24)*32
        light-=18*np.cos(phase)+30*bell(np.sin(phase/2),.26)
    if part=='Cuff':
        u=z+abs(x)*.54
        light+=15*np.cos(u*.27)-14*bell(np.sin(u*.086),.24)
    if part=='Gold':
        plates=(abs(x)<150)&(z>1007)&(z<1082)
        phase=np.arctan2(x*.89,-y-24)*32
        light[plates]-=(18*np.cos(phase)+30*bell(np.sin(phase/2),.26))[plates]
    if part=='Gold':
        light+=6*np.sin((abs(x)+z)*.12)
        light[z<265]*=.32
    return np.array([197,146,56])+light[:,None]*[1.,1.,.79]
def folds(p,ix,kind):
    # Interpolate the depth of the sculpted grooves from the actual cloth cross-sections.
    table=np.zeros(len(V),'f')
    rows=np.array(sec[kind])
    coords=V[rows]
    if kind=='gown':
        r=np.linalg.norm(coords[:,:,:2]-coords[:,:,:2].mean(1,keepdims=True),axis=2)
        shape=r-nd.gaussian_filter1d(r,1.3,axis=1,mode='wrap')
        # Trace the actual flutes into the shallow gathers at the belt.
        depth=shape[5:9].mean(0)
        shape=.58*depth+.42*shape*5.8/np.maximum(shape.std(1,keepdims=True),2)
    else:
        r=coords[:,:,1]
        shape=r-nd.gaussian_filter1d(r,1.2,axis=1)
        shape[:,:3]=shape[:,-3:]=0
    table[rows]=np.clip(shape,-12,10)
    tri=T[ix]
    a,b,c=V[tri].transpose(1,0,2)
    u,v=b-a,c-a
    cross=np.cross(u,v)
    cross/=np.maximum((cross*cross).sum(-1,keepdims=True),1e-9)
    alpha=(np.cross(p-a,v)*cross).sum(-1)
    beta=(np.cross(u,p-a)*cross).sum(-1)
    val=table[tri]
    return (1-alpha-beta)*val[:,0]+alpha*val[:,1]+beta*val[:,2]
def clothes(part,p,c,fine,ix):
    x,y,z=p.T
    r,g,b=c.T
    value=c@LUMA
    if part in ('Border','Binding'):
        clean=(b>153)&(r>105)&(r<189)
        c[~clean]=np.array([151,146,204])+fine[~clean,None].clip(-8,8)
        return c+np.array([-2,-2,-12])
    if part=='Inlay':
        return np.array([193,69,27])+((value-108).clip(-24,17)+fine*.2)[:,None]
    if part=='Cloak':
        # Discard the painted reflection of the hair on the cape.
        bad=(r>35)|(g>40)|(b<47)|(b>117)|(r>b*.39)
        c[bad]=cKD_fill(p,c,~bad,bad)+fine[bad,None].clip(-4,4)
        # Decontaminate the small area beneath the end of the hair.
        hair=sat((z-1080)/48)*sat((185-abs(x))/45)
        c=blend(c,np.array([15.,17.,84.])+fine.clip(-4,4)[:,None],hair*.85)
        c+=np.array([26,23,5])
        outer=np.isin(T[ix],np.ravel(sec['cloak'])).any(1)
        light=folds(p,ix,'cloak')
        c+=(.75*light)[:,None]
        # Roll off only the brightest ridges so the flutes keep their painted grain.
        c[outer]-=np.maximum(0,(c[outer]@LUMA)-57.)[:,None]
        # Keep the inside below the outside but lift the very dark flutes, especially along the opening.
        lining=c[~outer]*.86
        c[~outer]=lining+(.78*np.maximum(42.5-lining@LUMA,0))[:,None]
        return c
    # The original luma is the dye carrier. Neutral channels prevent a red fringe at low mips.
    if part=='Lining':
        v=51+(value-19).clip(-12,10)*.36
    else:
        bodice=part=='Bodice'
        good=(r>64)&(r>1.55*g)&(r>1.45*b)&(g<94)
        m=np.median(value[good])
        if not good.all():
            value[~good]=cKD_fill(p,value[:,None],good,~good)[:,0]+fine[~good].clip(-5,5)
        if bodice:
            v=50+.9*(value-m).clip(-14,12)
            fade=sat((z-1170)/50)*sat((1295-z)/55)*sat((137-abs(x))/55)
            v=50+.54*fine.clip(-6,6)+fade*(v-50-.54*fine.clip(-6,6))*.68
        else:
            bottom=sat((420-z)/130)
            painted=(value-m).clip(-18,14)
            grain=fine.clip(-6,6)
            v=91+.76*grain+.39*(painted-grain)*(1-bottom)
            v+=2.68*folds(p,ix,'gown')-13*bell(z-1005,62)
            v=np.clip(v,58,110)
    return np.repeat(v[:,None],3,1)
def compose(name):
    head=name=='head'
    size=1024 if head else 2048
    prefix='m426_head' if head else 'm426'
    face,xyz,inside=sample(name,size)
    a=np.load(work/f'{name}_uv.npz')
    uv=a['uv']*[1,-1]+[0,1]
    raw=np.array(Image.open(work/f'{name}_raw.png'),'f')
    value=(raw@LUMA).astype('f')
    fine=value-nd.gaussian_filter(value,3)
    rgb=raw.copy()
    labels=a['tags']
    for part in np.unique(labels):
        m=(labels==part)[face]&inside
        p,c,detail=xyz[m],raw[m],fine[m]
        if part in 'Arm Skin Face Neck Leg Foot Hand Ear'.split():ret=skin(part,p,c,detail)
        elif part in ('Chain','Gold','Cuff','Belt','Earring'):ret=gold(part,p,c,detail)
        elif head:ret=portrait(part,p,c,detail)
        else:ret=clothes(part,p,c,detail,a['which'][face[m]])
        rgb[m]=ret
    if not head:
        # Soften the projected cloth weave on the exposed limbs, preserving the local anatomy.
        limb=np.isin(labels,['Arm','Hand','Foot','Leg'])[face]&inside
        weight=nd.gaussian_filter(limb.astype('f'),1.45)
        for channel in rgb.transpose(2,0,1):
            avg=nd.gaussian_filter(limb*channel,1.45)/np.maximum(weight,.001)
            channel[limb]+=.91*(avg-channel)[limb]
        wool=np.load(work/'tier.npy')
        alpha=np.load(work/'coverage.npy')
        edge=inside&(alpha>0)&(alpha<1)
        # Reconstruct the gold side only. A second tint of the neutral carrier would make a pale halo.
        ornament=np.isin(labels,['Gold','Belt'])[face]&inside
        near=nd.distance_transform_edt(~ornament,return_distances=False,return_indices=True)
        dst=edge&nd.binary_dilation(ornament,iterations=3)
        gx=rgb[tuple(near[:,dst])]
        distance=np.hypot(*np.subtract(np.indices(alpha.shape),near))
        bodice=(labels=='Bodice')[face]
        x,y,z=xyz.transpose(2,0,1)
        under=sat((z-1250)/40)*sat((-y-55)/60)*sat((x-14)/27)
        shade=.105*bell(distance,6)+.102*under*bell(distance,11)
        rgb[bodice]*=(1-shade)[bodice,None]
        # The shader reads luma before masking. Encode coverage in both textures at the gold edge.
        near=nd.distance_transform_edt(~(wool&inside),return_distances=False,return_indices=True)
        cloth=rgb[tuple(near[:,dst])]
        rgb[dst]=blend(gx,cloth,alpha[dst])
    # Fill the bilinear footprint and finally extend the closest valid surface colour across the gutters.
    rgb=np.uint8(np.clip(rgb+.5,0,255))
    rgb=gutter_fill.pad(rgb,inside)
    rgb=gutter_fill.pad(rgb,gutter_fill.coverage(uv,size,size))
    Image.fromarray(rgb).save(out/f'{prefix}_basecolor.png')
    print(name,flush=True)
if __name__=='__main__':
    for name in sys.argv[1:] or ['head','body']:compose(name)
