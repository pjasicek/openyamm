"""Grade the frozen paint, with a forged finish on greaves, hands and knees."""
from paint import P,work,sample,parts,Image,np,json,nd,gutter_fill,Y
import tier_textures as tiers
from scipy.ndimage import gaussian_filter as blur
from numpy import exp,sin,cos
src=P/'textures'
dst=src/'s4'
dst.mkdir(exist_ok=True)
report={}
def energy(data,m):
    a=data.astype(float)
    if a.ndim==3 and a.shape[-1]==3:a=a@tiers.LUMA
    err=abs(a-sum(np.roll(a,k,i) for i in [0,1] for k in (-1,1))/4)
    return float(err[nd.binary_erosion(m)].mean())

def finish(part):
    head=part=='head'
    stem='m406_head' if head else 'm406'
    a=np.load(work/f'{part}_uv.npz')
    labels=parts(a)
    uv=gutter_fill.uv_triangles(work/f'{part}.glb')
    def read(kind):return np.array(Image.open(src/f'{stem}_{kind}.png'))
    color=read('basecolor').astype('f')
    normal=read('normal')
    orm=read('orm')
    mask=read('region_mask')
    for size in ([1024] if head else [2048,1024]):
        f,xyz,inside=sample(part,size)
        x,y,z=xyz.transpose(2,0,1)
        def sel(names):return np.isin(labels,names.split())[f]
        steel=sel('Plate Knuckle Lames Rim Buckle')
        brass=sel('Gold Rivet')
        glove=sel('Glove')
        if not head:steel|=sel('Sole')&(z>16)
        hit=gutter_fill.coverage(uv,size,size)
        def save(kind,img):
            q=gutter_fill.pad(np.uint8(np.clip(img+.5,0,255)),hit)
            Image.fromarray(q).save(dst/f'{stem}_{kind}.png')
        if head or size==2048:
            if not head:
                # The high-frequency return on armour looks like scales. Preserve soft wear only.
                lum=color@Y
                for m,amount in [(steel,.58),(brass,.58),(glove,.69)]:
                    a0=blur(lum*m,4)/np.maximum(.001,blur(m.astype('f'),4))
                    u,v,h=xyz[m].T
                    d=nd.distance_transform_edt(m)[m]
                    edge=exp(-((d-2)/1.35)**2)
                    shadow=exp(-d/6.5)
                    wear=(a0[m]-np.median(a0[m]))*amount
                    if m is glove:
                        crease=np.abs(sin(.055*h+.057*u+.042*v+.8*sin(.09*v)))
                        q=wear*.68-13*exp(-(crease/.15)**2)+4*sin(.141*u+.185*v)
                        color[m]=[63,39,23]+q[:,None]*[1,.76,.56]
                    elif m is steel:
                        # Broad vertical reflections follow the curved front, with narrow glints at raised lips.
                        w=abs(u)-np.interp(h,[0,100,430,700,990],[197,171,150,117,112])
                        w=np.where(abs(u)>300,.56*abs(u)+.83*v+.31*h,w)
                        q=16*sin(.053*w+.007*h)+12*cos(.081*w-.002*h)+8*sin(.024*v+.017*h)
                        scratch=np.maximum(0,cos(.53*h+.87*u-.17*v))**28*np.maximum(0,sin(.073*v+.094*u))**8
                        value=159+.42*q+.65*wear+23*edge-32*shadow+13*scratch
                        value+=np.where(sel('Rim')[m],16,0)
                        color[m]=value[:,None]+[-4,0,6]
                    else:
                        w=abs(u)-138
                        line=h+.18*w
                        q=1+.19*sin(.047*w+.017*h)+.13*cos(.066*w-.035*h)+.18*exp(-((line-532)/10)**2)
                        # A rolled lip measured along the actual outer boundary, including the wings.
                        from scipy.spatial import cKDTree
                        triangles=a['positions'][np.isin(labels,['Gold','Rivet'])]*1000
                        lines=np.stack((triangles,np.roll(triangles,1,1)),2).reshape(-1,2,3)
                        _,j,count=np.unique(np.sort(lines,axis=1),axis=0,return_index=True,return_counts=True)
                        rim=lines[j[count==1]]
                        points=rim[:,0,None]+np.linspace(0,1,80)[None,:,None]*(rim[:,1,None]-rim[:,0,None])
                        r=cKDTree(points.reshape(-1,3)).query(xyz[m])[0]
                        q+=.34*exp(-((r-3)/1.6)**2)-.33*exp(-r/6)-.16*exp(-((r-7)/2)**2)+wear/190
                        q+=.1*sel('Rivet')[m]
                        color[m]=q.clip(.48,1.48)[:,None]*[188,143.5,41.7]
                # Retain the painted pores and gently warm the cleaned arms.
                color[sel('Arm')]*=[1,.935,.972]
                dye=np.array(Image.fromarray(mask[:,:,0]).resize((size,size),Image.Resampling.NEAREST))
                cloth=sel('Blue Dye Tabard Panel Lining')&(dye<128)
                color[cloth]*=.805
                # A coarser pair of uneven threads survives the desktop mip filter at the close camera.
                fabric=sel('Blue Dye Tabard Panel Lining')
                u=x+.19*y+.9*sin(.12*z+.24*x)
                h=z+.71*sin(.2*x-.12*y)
                warp=.8*u+1.6*sin(.45*u)+.7*cos(.6*h+.23*u)
                weft=.86*h+1.2*cos(.39*h)+.7*sin(.41*u-.17*h)
                thread=1+.063*sin(warp)+.064*cos(weft)+.08*sin(1.09*u+.23*h)*cos(.64*h-.27*u)
                color[fabric]*=thread[fabric,None]
            else:
                color[sel('Face Lid')]*=.916
                color[brass]=color[brass,:1]*[1,.76,.225]
                orm[sel('Dome Band Crest Rim')]=[55,125,128]
            save('basecolor',color)
            rgb=np.array(Image.open(dst/f'{stem}_basecolor.png'))
            checks={'Dome':sel('Dome')} if head else {
                'Belt':sel('Belt'),'Glove':glove,'Greave':steel&(z>100)&(z<455),
                'Cuisse':steel&(z>580)&(abs(x)<242),'Vambrace':steel&(abs(x)>300)&(z>900),
                'Sabaton':steel&(z<=100),'Gauntlet':steel&(abs(x)>330)&(z<900),'Knee':brass}
            for name,m in checks.items():
                report[name]=dict(before=energy(read('basecolor'),m&inside),after=energy(rgb,m&inside))
        if size==1024:
            if not head:
                normal[steel|glove|brass]=[128,128,255]
                orm[steel]=[104,112,68]
                orm[glove]=[45,198,0]
            orm[brass]=[0,90,0]
            save('normal',normal.astype('f'))
            save('orm',orm.astype('f'))
            save('region_mask',mask.astype('f'))
            for name,m in [('Dome',sel('Dome'))] if head else [('Belt',sel('Belt')),('Glove',glove),('Steel',steel)]:
                report.setdefault(name,{})['normal']=energy(normal[:,:,:2],inside&m)
            import colorsys
            gold=np.median(rgb[nd.binary_erosion(brass&inside)] if head else rgb[nd.binary_erosion((np.isin(labels,['Gold']))[sample(part,2048)[0]])],axis=0)
            h,s,_=colorsys.rgb_to_hsv(*(gold/255))
            report['Rivet' if head else 'Knee'].update(hue=h*60*6,saturation=s)
            assert .7<=s<=.78 and 36<=h*360<=42

if __name__=='__main__':
    report['Rivet']={}
    for part in ('head','body'):finish(part)
    ramps=json.loads((src/'m406_ramps.json').read_text())
    for mat in ramps['materials']:
        for tier,old,new in [('a',[61.5,122,77],[56,99,68]),('b',[65,109,216],[63,86,157]),
                             ('c',[236,88,100],[208,80,71])]:
            for stop in mat['ramps']['m406_'+tier]:
                c=tiers.linear_to_srgb(np.array(stop['colors']))*new/old
                stop['colors']=tiers.srgb_to_linear(c.clip(0,1)).round(7).tolist()
    (dst/'m406_ramps.json').write_text(json.dumps(ramps,indent=1))
    print(report,flush=True)
    (P/'review/s4/energy.json').write_text(json.dumps(report,indent=2))
    for k in ['Greave','Cuisse','Sabaton','Vambrace','Gauntlet','Knee','Glove']:
        ref=report['Belt' if k=='Glove' else 'Dome']
        assert report[k]['after']<=1.5*ref['after']
        assert report['Glove' if k=='Glove' else 'Steel']['normal']<=ref['normal']
