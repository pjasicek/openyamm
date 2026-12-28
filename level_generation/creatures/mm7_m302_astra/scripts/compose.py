"""Project the four painted views per group. Apply the same material in bind space under occlusions."""
from studies import *
from fibres import roots,strands,wool,knit
from bake import Tree,fill,labels,frozen,interp
from scipy.ndimage import gaussian_filter,map_coordinates
from numpy import sin,cos,exp,arctan2,pi
from palettes import ramps
def projected(p,z,lab):
    weight=np.zeros(len(p))
    detail=np.zeros_like(p)
    for name,(parts_,center,H) in groups.items():
        keep=np.isin(lab,parts_)
        if not keep.any():continue
        image=np.asarray(Image.open(art/(name+'.png')).convert('RGB'),float)
        rows,cols=np.array(image.shape[:2])//2
        tree=Tree(v,f[np.isin(tags[f[:,0]],parts_)])
        for i,(angle,elev) in enumerate(angles(name)):
            tile=image[i//2*rows:(i//2+1)*rows,i%2*cols:(i%2+1)*cols]
            rot=ry(angle)@rx(-elev)
            facing=z@rot[:,2]
            k=np.where(keep&(facing>.1))[0]
            # Test the actual triangles instead of sampling a depth image with pinholes.
            t,hit,_=tree.ray(p[k]+.0001*rot[:,2],rot[:,2],2.)
            k=k[hit<0]
            q=(p[k]-center)@rot
            coords=np.stack([(0.5-q[:,1]/H)*rows-1,(.5+q[:,0]/H)*cols])
            wgt=facing[k]**3
            # A local material sample contributes detail only. No studio lighting or colour bleed at the silhouette.
            delta=tile-gaussian_filter(tile,(7,7,0))
            fine=tile-gaussian_filter(tile,(1.8,1.8,0))
            bands=np.clip(delta*.46+fine*.68,-45,45)
            rgb=np.stack([map_coordinates(c,coords,order=1) for c in bands.transpose(2,0,1)],1)
            detail[k]+=rgb*wgt[:,None]
            weight[k]+=wgt
    return detail/np.maximum(weight,.45)[:,None],weight
noise=np.random.default_rng(855).normal(size=(96,96,96))
def material(k,m,points,normal,ao,pit,d,flow):
    x,y,z=points.T*1000
    r=abs(x)
    E=lambda t:exp(-t*t)
    def grain(L):return map_coordinates(noise,points.T*(1000/L),mode='grid-wrap',order=1)
    broad=grain(34)+.65*grain(17)
    speck=grain(1.7)
    medium=grain(5)
    wear=np.zeros(len(x))
    tint=np.zeros_like(points)
    gloss=0
    base=np.array([156,155,153.])
    cls=8
    factor=1.+.046*broad+.025*medium
    var=1.
    if m=='skin':
        base=np.array([211.,154.,124.])
        cls=1
        flush=.4
        if k in ['lid','face','ear','nose']:
            flush=E((y-1111)/19)*E((r-56)/26)+.83*E((y-1106)/18)*E((z-200)/32)
            if k=='ear':flush+=.73
            shadow=E((y-1142)/15)*E((r-44)/26)*E((z-142)/33)
            tint+=shadow[:,None]*[-36,-28,-17]
            factor+=.038*normal[:,1]-.06*E((y-1176)/13)
            tint+=E((y-1132)/8)[:,None]*[-11,-7,2]
        if k.endswith('hand'):
            flush=.7*E((y-437)/16)+.74*E((y-396)/17)
            factor-=.11*E((y-534)/11)
        tint+=(flush+.25*broad+.21*medium)[:,None]*[14,-12,-12]
        tint+=grain(10)[:,None]*[-3,1,6]
        factor+=.058*speck-.05*np.maximum(0,-grain(.95)-.7)
        var=.86
    elif m=='hair':
        cls=2
        # One continuous field along the loft, also across the hidden rear and temple.
        lock,mid,fine,glint,fade=strands(k,flow)
        spark=glint**1.25*np.clip(1+.26*grain(12)+.19*medium,0,1.3)
        factor=1.021+fade*(.081*lock+.051*mid+.060*fine+.214*spark+.018*speck)
        if k=='brow':
            # Short strokes rise outwards and flatten towards each temple.
            dy=y-np.interp(r,[8,21,37,56,68,84],[1159,1159,1161,1164,1162,1156])
            phase=(r-(1.26+.011*r)*dy-.11*dy**2)
            line=sin(1.18*phase+1.02*sin(.39*r)+.34*sin(.7*dy)+.58*sin(.55*phase))
            tufts=sin(.48*phase+.15*dy+.5*cos(.3*r))
            factor=.87+.095*tufts+.127*line+.16*glint+.055*medium+.09*E((dy-1)/2.9)
            ao=.34+.66*ao
        if k=='nape':factor*=.89
        if k in ('nape','burn','beard'):
            a,b,length=flow.T
            strand=arctan2(b,a)
            wave=sin(.044*length+3*sin(6*strand)+.78*sin(.017*length))
            factor+=.062*fade*wave*(.51+np.clip(lock+.24*mid,0,1))
        if k=='beard':
            tips=np.clip((length-170)/236,0,1)
            factor-=.052*E((y-1096)/9)
            factor+=.106*fade*lock-.066*np.clip(-lock,0,1)**2
            factor+=tips*(.043*mid+.059*fine+.112*spark+.017*speck)
            loose=sin(167*strand+.069*length+3*sin(6*strand-.035*length))
            factor+=.054*loose*(.68+.46*sin(.071*length+9*strand))+.025*medium
        var=0
    elif m=='knit':
        if k=='hook':
            t,phase,rim,folds=knit(flow)
            factor+=.31*rim+.28*folds-.061*E((t-63)/22)
            factor+=np.interp(t,[0,51,150,360,450],[.17,.16,.12,.08,.04])*(
                cos(phase)-.37*cos(2*phase)+.44*cos(1.17*t+1.68*abs(sin(phase))))
            factor+=.03*speck
        elif k=='cap':
            a=arctan2(x,z-40)
            phase=90*a+.85*sin(.06*y)+.19*medium
            factor=1+.022*broad+.025*cos(phase)+.014*speck+.023*grain(3.2)
            factor-=.093*E((y-1198+30*cos(a))/3)
        else:
            a=arctan2(r-192,z-23) if k!='shirt' else arctan2(x,z-5)
            t=y+8*sin(a*2+y*.025)+6*sin(a*3+y*.012)
            phase=(40 if k!='shirt' else 82)*a+1.6*sin(.07*t)+sin(3*a+.05*y)
            factor+=.15*cos(phase)-.06*cos(phase*2)+.066*cos(1.17*y+1.68*abs(sin(phase)))+.047*speck
            fold=t+16*cos(a+.017*y)+8*sin(2*a+.021*y)
            for level in ([665,716,765,874] if k!='shirt' else [668,703,738]):
                d0=(fold-level)/10
                factor+=(.1*E(d0-1.6)-.218*E(d0))*(.63+.37*sin(2*a+.033*level))
        var=.08 if k in ('cap','hook') else .77
    elif m=='fleece':
        cls=2
        base=np.array([229.,218.,194.])
        curl=wool(points*1000)
        factor=1.016+.096*curl+.028*grain(15)+.018*medium+.022*speck
        tint+=np.clip(.19-curl,0,1.2)[:,None]*[1,-6,-14]
        ao=.47+.53*ao
        pit=.27*pit
        var=.09
    elif m in ('hide','leather','sole'):
        base=np.array([125.,76.,48.] if m=='hide' else [93.,54.,35.] if m=='leather' else [54.,35.,27.])
        if k.endswith('boot'):base+=10
        if k.endswith('laces'):base-=19
        if k.endswith('brace'):wear=E((y-541)/5)+E((y-636)/4)
        if k.endswith('boot'):wear=E((y-36)/11)+E((z-163)/22)
        if k=='belt':
            a=arctan2(x,z)
            h=y+9*cos(a)
            wear=E((h-604)/4)+E((h-652)/4)
            factor+=.34*(E((h-610)/1.4)+E((h-646)/1.4))*(sin(a*89)>-.47)
        if m=='hide':
            wear=E((y-739)/25)+.6*E((abs(x)-119)/16)*E((y-962)/56)
            factor+=.16*E((r-7)/3)*E((z+112)/45)*E((y-866)/120)
        tint+=wear[:,None]*np.clip(1+.69*medium+.43*speck,0,2)[:,None]*[37,30,19]
        factor+=.092*speck+.073*medium+.055*broad+.09*grain(2.7)
        factor+=.08*E((sin(.076*x+.013*y+.022*z)+.27*grain(15))/.086)
    elif m=='suede':
        base=np.array([188.,153.,114.])
        factor+=.058*speck+.03*grain(3.1)+.07*E((y-340)/31)-.095*E((y-568)/26)
        factor+=.023*sin(y*1.17+.53*medium)+.023*sin(x*1.58+.3*medium)
    elif m=='stud':
        cls=9
        base=np.array([183.,182.,177.])
        gloss=1
        if k!='buckle':
            stud=v[tags==k].reshape(-1,2,7,3).mean(2)
            centers=stud[:,1,:]
            nearest=np.linalg.norm(points[:,None]-centers,axis=-1).argmin(1)
            offset=(points-centers[nearest])*1000
            axis=unit(stud[nearest,1]-stud[nearest,0])
            along=(axis*offset).sum(1)
            delta=offset-axis*along[:,None]
            radius=4.7 if k!='stud' else 6.6
            dist=np.linalg.norm(delta,axis=1)/radius
            gleam=np.linalg.norm(delta-[0,.36*radius,0],axis=1)/radius
            fade=np.clip((dist-.57)/.54,0,1)
            fade=fade*fade*(3-2*fade)
            dome=.66+.84*E(gleam/.42)+.35*E((dist-.48)/.39)+.14*delta[:,1]/radius
            base=np.array([188.,191.,194.])
            factor=dome*(1-fade)
            tint+=fade[:,None]*[93,54,35]
        else:
            factor+=.17*normal[:,1]+.18*cos(normal[:,1]*6)+.13*speck
            tint+=normal[:,1:2]*[-7,2,13]
        var=.13
    elif k in ('nares','eye','iris','pupil'):
        cls=6 if k!='nares' else 7
        var=0
        base=np.array(dict(nares=[49,24,17],eye=[175,164,147],iris=[53,85,81],pupil=[26,19,17])[k],float)
        radius=np.hypot(r-43,y-1145)
        if k in ('iris','pupil'):
            t=np.clip((radius-2.8)/.97,0,1)
            rim=np.clip((radius-5.3)/1.1,0,1)
            iris=np.array([59,91,90.])*(1+.19*sin(17*arctan2(y-1145,r-43))-.52*E((radius-5.29)/.68))[:,None]
            core=np.array([19.,15.,12.])+t[:,None]*(iris-[19.,15.,12.])
            c=core+rim[:,None]*([171.,161.,146.]-core)
            c+=E(np.hypot(abs(x+1.6)-43,y-1146.8)/1.35)[:,None]*[223,213,193]
            return np.clip(c*(.81+.19*ao[:,None]),9,248),cls,0
    else:raise ValueError((k,m))
    factor*=.52+.48*ao-.24*pit
    rgb=base*factor[:,None]+tint+d*var
    return np.clip(rgb,9,248),cls,gloss
def paint(name):
    tri,uv=frozen(name)
    data=np.load(W/'tmp'/(name+'_bake.npz'))
    idx=tuple(data['idx'])
    px=tri[data['face']]
    bary=data['bary']
    pos=interp(v,px,bary);norm=unit(interp(n,px,bary))
    ids=px[:,0]
    lab=labels[ids]
    mat=mats[ids]
    detail,weight=projected(pos,norm,tags[ids])
    col=np.zeros_like(pos)
    mask=np.zeros_like(pos)
    mask[:,0]=mat=='knit'
    mask[:,1]=mat=='hair'
    ao=data['ao']
    orm=np.zeros_like(pos)
    orm[:,0]=ao*255
    cls=np.zeros(len(pos),'uint8')
    for k in np.unique(lab):
        sel=lab==k
        m=mat[sel][0]
        flow=None
        if m=='hair' or k=='hook':
            # UV splits retain their original per-corner loft coordinates.
            source=np.where(tags==k)[0]
            flow=interp(roots(k,len(source)),np.searchsorted(source,px[sel]),bary[sel])
        rgb,kind,spec=material(k,m,pos[sel],norm[sel],ao[sel],data['crevice'][sel],detail[sel],flow)
        col[sel]=rgb
        cls[sel]=kind
        orm[sel,1]=np.clip({1:206,2:229,6:100,8:210,9:91}.get(kind,212)+20*(1.-ao[sel])+rgb[:,0]*.02,0,255)
    under=np.char.endswith(lab,'sleeve')&(pos[:,1]<.64)
    mask[under]=0
    col[under]*=[.57,.33,.23]
    for k in np.unique(mat):
        m=mat==k
        print(name,k,int(m.sum()),'weak %',round(float((weight[m]<.35).mean()*100),2),'RGB 10/50/90',np.percentile(col[m],[10,50,90],axis=0).round().astype(int).tolist())
    for k,raw in [('base',col),('mask',255*mask),('orm',orm),('material_classes',cls)]:
        out=T/(name+'_'+k+'.png')
        pixels=np.rint(raw).astype('uint8')
        if out.exists():
            keep=~np.isin(lab,'beard hook shirt Lsleeve Rsleeve'.split())|under
            pixels[keep]=np.asarray(Image.open(out))[idx][keep]
        Image.fromarray(fill(pixels,idx,1024,k!='material_classes')).save(out)
    weak=np.where((weight<.35)[:,None],[227,91,46],[67,154,141])
    Image.fromarray(fill(weak.astype('uint8'),idx,1024,False)).save(B/(name+'_weak.png'))
if __name__=='__main__':
    for name in order:paint(name)
