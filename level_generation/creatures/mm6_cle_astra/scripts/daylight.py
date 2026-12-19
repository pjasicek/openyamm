"""House tier preview with the male peasant's old-vs-new exposure calibration.
The measured scene fixes daylight strength. No invented white balance or per-tier lights."""
from clay import clay,unit,Image,P,work,np
import sys,io,json,colorsys
from scipy.ndimage import map_coordinates
sys.path[:0]=[str(P.parent/'claude_shared'),str(P.parent/'claude_shared/floor')]
from glb_pose import Model,Glb
from tier_textures import apply,LUMA,linear_to_srgb,srgb_to_linear
out=P/'review/s4'
ext='KHR_materials_variants'
def sample(g,ref,uv):
    d=g.json
    image=d['images'][d['textures'][ref['index']]['source']]
    view=d['bufferViews'][image['bufferView']]
    k=view.get('byteOffset',0)
    im=np.asarray(Image.open(io.BytesIO(g.bin[k:k+view['byteLength']])))
    coord=(uv*im.shape[1::-1]-.5).T[::-1]
    return np.stack([map_coordinates(c,coord,order=1,mode='nearest') for c in im.transpose(2,0,1)],1)/255.

def load(path,level,role='Standing',time=0):
    g=Glb(path)
    node,=[n for n in g.json['nodes'] if 'mesh' in n]
    mesh=g.json['meshes'][node['mesh']]
    if level:
        node['mesh']=mesh['extras']['openyamm_lods'][level-1]
        mesh=g.json['meshes'][node['mesh']]
        mesh['name']=node['name']
    m=Model(g)
    w=m.world(m.sample(role,time) if m.clips else {})
    return g,m,w,mesh
def draw(path,level=0,back=False,h=1040,role='Standing',time=0,lining=False):
    g,m,w,mesh=load(path,level,role,time)
    staff=work/'before_install/mm6_cle_staff.glb' if 'before_install' in str(path) else P/'export/mm6_cle_staff_astra.glb'
    pole,prop,rest,rod=load(staff,level)
    shaft=w[[n.get('name') for n in g.json['nodes']].index('Staff')]
    width=int(h*.74)
    pts=[]
    batches=[]
    for src,model,mat,lod in [(g,m,w,mesh),(pole,prop,rest,rod)]:
        for i,((v,t),p,part) in enumerate(zip(model.skinned_positions(mat),lod['primitives'],model.primitives)):
            attrs=p['attributes']
            n=src.accessor(attrs['NORMAL'])
            if src is pole:
                v=v@shaft[:3,:3].T+shaft[:3,3]
                n=n@shaft[:3,:3].T
            else:
                r=(mat[model.joints]@model.inverse_binds)[:,:3,:3]
                n=np.einsum('vk,vkij,vj->vi',part['weights'],r[part['joints']],n)
            uv=src.accessor(attrs['TEXCOORD_0'])
            if lining:
                if i or src is pole:continue
                atlas=np.load(work/'body_uv.npz')
                t=t[np.isin(atlas['tags'],['Skirt','Lining','Binding'])&(v[t].mean(1)[:,2]<0)]
            sign=-1 if back else 1
            q=(v-[.115,.81,0])*[sign,1,sign]
            pix=q*[h/1.76,-h/1.76,-1]+[width/2,h/2,3]
            pts.append(pix[t])
            batches.append((src,p,n[t]*[sign,1,sign],uv[t],v[t]))
    tri=np.concatenate(pts)
    buf=np.ascontiguousarray(np.dstack((tri,np.broadcast_to(np.arange(len(tri))[:,None],tri.shape[:2]))),'f')
    idx=np.full((h,width),-1,'f')
    z=np.full_like(idx,20.)
    clay(width,h,idx.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
    idx=idx.round().astype(int)
    start=0
    views=np.zeros((3,h,width,3),'f')
    xyz=np.zeros((h,width,3),'f')
    groups=np.zeros((h,width,4),'f')
    for src,p,n,uv,v in batches:
        y,x=np.where((idx>=start)&(idx<start+len(v)))
        face=idx[y,x]
        j=face-start
        start+=len(v)
        a=tri[face,:,:2]
        ab=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-a[:,0],np.linalg.inv(a[:,1:]-a[:,:1]))
        weights=np.c_[1-ab.sum(1),ab]
        def interp(q):return np.einsum('ij,ijk->ik',weights,q[j])
        tex=interp(uv)
        xyz[y,x]=interp(v)
        N=unit(interp(n))
        d=src.json
        item=d['materials'][p['material']]
        maps=item['pbrMetallicRoughness']
        base=sample(src,maps['baseColorTexture'],tex)[:,:3]
        mask=item.get('extras',{}).get('openyamm_region_mask')
        if mask:
            rgba=sample(src,mask,tex)
            groups[y,x,:rgba.shape[1]]=rgba
        # Matte outdoor terms from fs_model.sc. Approximate sun direction and
        # environment reflection, no cascade or point lights in this preview.
        sun=unit(np.array([-.57,.71,.49]))
        light=.72*(.65+.35*np.maximum(N[:,1],0))+.39*np.maximum(N@sun,0)
        light*=.96*(.78+.22*np.minimum(1,abs(N[:,2])/.55))
        for i in range(3):
            col=base
            if mask:
                mapping=next(a for a in p['extensions'][ext]['mappings'] if i in a['variants'])
                ramps=d['materials'][mapping['material']]['extras']['openyamm_region_ramps']
                col=apply(base,groups[y,x],ramps)
            views[i,y,x]=srgb_to_linear(col)*light[:,None]
    return views,xyz,groups,idx>=0
def display(a,gain):
    rgb=a*gain
    peak=rgb.max(-1)
    rgb*=np.minimum(1,(.8+.2*(1-np.exp(-np.maximum(peak-.8,0)/.2)))/np.maximum(peak,.001))[...,None]
    return 255*linear_to_srgb(rgb)
def patches(q,mask,old=False):
    x,y,z=q.transpose(2,0,1)
    chest=(abs(x)<.086)&(y>1.007)&(y<1.098)
    bib=(x<-.049)&(x>-.11)&(y>1.203)&(y<1.253)&(mask[:,:,2 if old else 1]>.99)
    return dict(tunic=chest,bib=bib,face=(abs(x)<.047)&(y>1.396)&(y<1.46),
                neck=(abs(x)<.034)&(y>1.354)&(y<1.38),hair=(x<-.051)&(x>-.078)&(y>1.481)&(y<1.53))
def means(a,xyz,mask,gain):
    return {k:np.round(display(a[:,m],gain).mean(1)@LUMA,2) for k,m in patches(xyz,mask).items()}
def calibration():
    a,xyz,mask,_=draw(work/'before_install/mm6_cle.glb')
    game=json.loads((P/'review/s3/brightness.json').read_text())
    ratio=[]
    for k,m in patches(xyz,mask,True).items():
        if k not in ('bib','tunic'):continue
        obs=np.array([game[t][k]['Y'] for t in 'ABC'])
        orig=display(a[:,m],1).mean(1)@LUMA
        print('previous',k,orig,'in game',obs,'mask',mask[m].mean(0))
        ratio.extend((obs/orig)**2.2)
    return float(np.median(ratio))
if __name__=='__main__':
    gain=calibration()
    print('gain',gain,flush=True)
    file=work/'mapped.glb' if 'test' in sys.argv else P/'export/mm6_cle.glb'
    from sheets4 import bg,sheet
    master=np.asarray(Image.open(P/'references_hd/01_front.png'))[:,:,:3]
    compare={}
    for k,(x,y,r,b) in dict(face=(236,120,274,151),neck=(238,155,274,163),hair=(223,93,237,114),
                              bib=(215,193,240,221),tunic=(223,242,285,282)).items():
        compare[k]=master[2*y:2*b,2*x:2*r].mean((0,1))
    report=dict(gain=gain,master={k:c.tolist() for k,c in compare.items()},levels={},head={},dye={})
    pairs=[]
    for level in range(4):
        for back in (False,True):
            a,xyz,mask,keep=draw(file,level,back)
            im=display(a,gain)
            im[:,~keep]=[44,49,56]
            shots=[Image.fromarray(row.round().clip(0,255).astype('uint8')) for row in im]
            if not back:
                row=means(a,xyz,mask,gain)
                report['levels'][level]={k:v.tolist() for k,v in row.items()}
                print('level',level,row,flush=True)
                for k,ref in [('tunic',[92,74,110]),('bib',[111,177,59])]:
                    assert np.max(abs(row[k]/ref-1))<.12,(k,level)
                if level==0:
                    ref=(compare['tunic']+compare['bib'])@LUMA
                    cloth=row['tunic'][1]+row['bib'][1]
                    for k in ('face','neck','hair'):
                        change=(row[k][1]/cloth)/(compare[k]@LUMA/ref)-1
                        m=patches(xyz,mask)[k]
                        color=im[1,m].mean(0)
                        report['head'][k]=dict(rgb=color.tolist(),relative_pct=round(float(change*100),3))
                        assert abs(change)<.10
            if level==0:
                sheet('tiers_'+('back' if back else 'front'),[(s.resize((395,534),Image.Resampling.LANCZOS),
                     f'{t}    /    '+('Back' if back else 'Front')) for s,t in zip(shots,'ABC')],3)
                for i,t in [(0,'A'),(2,'C')]:
                    native=Image.open(P.parent/f'mm6_cle/native_variants/clesta{4 if back else 0}_{674+i}.png').convert('RGBA')
                    native=native.crop(native.getbbox())
                    native=native.resize((round(430*native.width/native.height),430),Image.Resampling.NEAREST)
                    cell=Image.new('RGB',(354,478),bg)
                    cell.paste(native,((354-native.width)//2,24),native)
                    pairs.extend([(cell,f'{t}   /   Native   {674+i}'),(shots[i].resize(cell.size,Image.Resampling.LANCZOS),f'{t}   /   Cleric')])
            else:pass
            if not back:
                fronts=[(s.resize((303,410),Image.Resampling.LANCZOS),f'{t}   /   LOD {level}') for s,t in zip(shots,'ABC')]
                if level==0:all_lods=[]
                all_lods.append(fronts)
    sheet('LOD',list(sum(zip(*all_lods),())),4)
    sheet('cloaks',pairs,4)
    a,xyz,mask,keep=draw(file,lining=True)
    im=display(a,gain)
    im[:,~keep]=[44,49,56]
    sheet('lining',[(Image.fromarray(s.astype('uint8')).crop((162,435,477,832)),f'{t}    /    Inside back panel') for s,t in zip(im,'ABC')],3)
    ramps=json.loads((P/'textures/cle_ramps.json').read_text())['materials'][0]['ramps']
    for k in ['cle_a','cle_c']:
        tint=linear_to_srgb(np.array(ramps[k][1]['colors']))
        hsv=np.array([colorsys.rgb_to_hsv(*c) for c in tint])
        hue=hsv[:,0]*360
        report['dye'][k]=dict(hue=hue.tolist(),min_saturation=float(hsv[:,1].min()))
        assert np.ptp(hue)<6 and hsv[:,1].min()>.70
    (out/'light.json').write_text(json.dumps(report,indent=2))
