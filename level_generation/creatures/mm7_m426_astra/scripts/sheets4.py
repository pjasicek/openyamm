"""Switch tests and reference plates from the two reopened shipping files."""
from plates3 import *
from export4 import actor,prop,scale4
r4=P/'review/s6'
g,h=Glb(actor),Glb(prop)
model=Model(g)
joint=next(j for j,n in enumerate(g.json['nodes']) if n['name']=='Staff')
def panel(label,items,n):
    sheet('s6/'+label,*([x[0] for x in items],n,[x[1] for x in items]))
@functools.lru_cache(maxsize=30)
def maps(iswand,i,pair=(g,h)):
    file=pair[int(iswand)]
    mat=file.json['materials'][i]
    pbr=mat['pbrMetallicRoughness']
    extras=mat['extras']
    mask=extras.get('openyamm_region_mask')
    return (read(file,pbr['baseColorTexture']),read(file,mask) if mask else None,
            extras.get('openyamm_region_ramps'),read(file,mat['normalTexture']) if 'normalTexture' in mat else None)
def posed(name='Standing',j=0,tier=0,level=0,pair=(g,h)):
    tr=model.world(model.sample(name,j/60))
    for file in pair:
        for p in file.json['meshes'][level]['primitives']:
            a=p['attributes']
            idx=file.accessor(p['indices']).astype(int).reshape(-1,3)
            v=file.accessor(a['POSITION'])
            n=file.accessor(a['NORMAL'])
            if file==pair[0]:
                bones=file.accessor(a['JOINTS_0']).astype(int)
                w=file.accessor(a['WEIGHTS_0'])
                M=np.einsum('ij,ijkl->ikl',w,(tr[model.joints]@model.inverse_binds)[bones])
                v=np.einsum('ijk,ik->ij',M[:,:3,:3],v)+M[:,:3,3]
                n=np.einsum('ijk,ik->ij',M[:,:3,:3],n)
            else:
                v=v@tr[joint,:3,:3].T+tr[joint,:3,3]
                n=n@tr[joint,:3,:3].T
            material=next(m['material'] for m in p['extensions'][ext]['mappings'] if tier in m['variants'])
            m=maps(file==pair[1],material,pair)
            u=file.accessor(a['TEXCOORD_0'])[idx]
            yield v[idx]@C*1000,n[idx]@C,u,np.arange(len(idx)),m
def switches():
    for level,height in enumerate([450,180,72],1):
        pics=[]
        for clip,j,angle,tilt in [('Standing',0,0,0),('Walking',10,149,0),('Attack',40,56,0),('Dead',0,66,33)]:
            center=[0,395,145] if clip=='Dead' else [0,-280 if clip=='Attack' else 0,862]
            for k in [level-1,level]:
                width=round((1.35 if clip=='Dead' else 1.15)*height)
                span=1727*(1+16/height)
                pic=render3(posed(clip,j,0,k),angle,(width,height+16),span,center,tilt=tilt,ss=2)
                pics.append((pic,f'{clip}    L{k}'))
        # Give all eight cells the same box at native pixel scale.
        width=max(142,max(x.width for x,_ in pics))
        panel(f'lod_{height}',[(ImageOps.expand(im,border=((width-im.width)//2,0,(width-im.width+1)//2,0),fill=(43,48,55)),txt) for im,txt in pics],4)
        print(height,flush=True)
def ground():
    pics=[]
    for name,times in [('Attack',[20,40,60]),('Cast',[24,48,76])]:
        for j in times:
            pic=render3(posed(name,j),90,(488,350),543,[0,-75,223],ss=2)
            pics.append((pic,f'{name}    {j/60:.3f} s'))
    panel('heels',pics,3)
def fit(im,sz):
    im=im.convert('RGBA')
    im=im.crop(im.getbbox())
    im=im.resize((int(im.width*sz[1]/im.height),sz[1]),Image.Resampling.NEAREST if im.height<400 else Image.Resampling.LANCZOS)
    out=Image.new('RGB',sz,(45,50,59))
    out.paste(im,((sz[0]-im.width)//2,0),im)
    return out
def compare():
    group=[]
    for tier in range(3):
        s='abc'[tier]
        group.append((fit(sprite(0,s),(337,590)),f'Native {s.upper()}'))
        for label,batch in [('Installed',old('m426',tier)),('Astra',posed(tier=tier))]:
            group.append((render3(batch,0,(337,590),1820,[0,0,864],ss=2),label))
    panel('tiers',group,3)
    panel('company',[(render3(a,0,(402,650),1970,(36,0,865),ss=2),k) for k,a in
          [('Peasant F   /   pfem',old('pfem')),('FMP',old('fmp')),('Cleric   /   cle',old('cle')),
           ('Warlock   /   installed',old('m426')),('Warlock   /   Astra',posed())]],5)
def proportion():
    sz=(554,904)
    group=[(fit(im,sz),label) for label,im in [('Native',sprite(0,'a')),('Master 01',Image.open(P/'references_hd/01_front.png'))]]
    for before,label in [(True,'Stage 3'),(False,'Stage 4')]:
        v=np.load(P/'review/before_4/bound.npz')['v']*1000 if before else bind
        batches=[]
        for part in ('head','body'):
            ix,u=layout(part)
            col,mask,ramp,normal=textures(part,'a')
            if before:
                folder=P/'review/before_4/textures'
                stem='m426_head' if part=='head' else 'm426'
                col=np.array(Image.open(folder/f'{stem}_basecolor.png'))
                if mask is not None:
                    ramp=json.loads((folder/'m426_ramps.json').read_text())['materials'][0]['ramps']['m426_a']
                    mask=np.array(Image.open(folder/'m426_region_mask.png'))
            batches.append((v[T[ix]],N[ix],u,ix,(col,mask,ramp,normal)))
        group.append((render3(batches,0,sz,1770,[0,0,885],ss=2),label))
    panel('proportion',group,4)
if __name__=='__main__':
    for name in sys.argv[1:] or ['switches','ground','compare','proportion']:globals()[name]()
