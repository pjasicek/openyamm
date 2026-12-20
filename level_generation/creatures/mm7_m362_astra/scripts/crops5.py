"""Equal-scale crops under identical lighting. Sample the embedded textures on both actors."""
from swatches import *
import io,json
from takes import Glb
from pack5 import source,export
from sheets import grid
from scipy.ndimage import map_coordinates
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from tier_textures import LUMA,apply
from texels import sample
out=folder/'s5'
def decode(path,level=0):
    glb=Glb(path)
    doc=glb.json
    def pixels(ref):
        image=doc['images'][doc['textures'][ref['index']]['source']]
        view=doc['bufferViews'][image['bufferView']]
        k=view.get('byteOffset',0)
        return np.array(Image.open(io.BytesIO(glb.bin[k:k+view['byteLength']])))
    vertices,faces,normals,uv,kind,images,relief=[],[],[],[],[],[],[]
    for j,p in enumerate(doc['meshes'][level]['primitives']):
        m=doc['materials'][p['material']]
        attr={k:glb.accessor(i) for k,i in p['attributes'].items()}
        t=glb.accessor(p['indices']).astype(int).reshape(-1,3)
        faces.append(t+sum(map(len,vertices)))
        vertices.append(attr['POSITION'][:,[0,2,1]]*[1000,-1000,1000])
        normals.append((attr['NORMAL'][:,[0,2,1]]*[1,-1,1])[t])
        uv.append(attr['TEXCOORD_0'][t])
        kind.append(np.full(len(t),j))
        images.append((pixels(m['pbrMetallicRoughness']['baseColorTexture']),
                       pixels(m['extras']['openyamm_region_mask']),{'aa':m['extras']['openyamm_region_ramps']}))
        relief.append(pixels(m['normalTexture']))
    return tuple(np.concatenate(a) for a in (vertices,faces,normals,uv,kind)),images,relief

def check_dyes(before,after):
    cfg=json.loads((P/'textures/graded/ramps.json').read_text())
    losses={}
    for i,part in enumerate(('body','head')):
        old,mask,_=before[1][i]
        new=after[1][i][0]
        ao=np.load(work/f's5/{part}_relief.npy')[:,:,0]
        valid=sample(part,len(ao))[2]
        # Compare exactly the same covered, deeply occluded texels in both exports.
        k=valid&(mask[:,:,i]==255)&(ao<.7)
        assert k.sum()>1000
        dye=mask[k]/255
        a,b=old[k]/255,new[k]/255
        values={}
        for name,ramp in cfg['materials'][i]['ramps'].items():
            ratio=(apply(b,dye,ramp)@LUMA).mean()/(apply(a,dye,ramp)@LUMA).mean()
            values[name]=round(100*(1-ratio),2)
        assert len(values)==9 and min(values.values())>0
        losses[part]=dict(count=int(k.sum()),darker_pct=values)
    (out/'dyes.json').write_text(json.dumps(losses,indent=2))

def render(mesh,images,angle,center,span,w,h,look=None,tilt=0,distance=0,ss=2,unlit=False,sun=False,normal_maps=None,coverage=None):
    v,f,n,uv,head=mesh
    a,p=np.radians([angle,tilt])
    view=np.array([np.sin(a)*np.cos(p),-np.cos(a)*np.cos(p),np.sin(p)])
    right=unit(np.cross([0,0,1],view))
    up=np.cross(view,right)
    xyz=(v-center)@np.column_stack([right,up,-view])
    inv=distance/np.maximum(distance+xyz[:,2],1) if distance else np.ones(len(v))
    xyz[:,:2]=xyz[:,:2]*inv[:,None]*[h*ss/span,-h*ss/span]+[w*ss/2,h*ss/2]
    def channel(x):
        buf=np.ascontiguousarray(np.dstack((xyz[f],x)),np.float32)
        res=np.zeros((h*ss,w*ss),np.float32)
        z=np.full_like(res,16000)
        clay(ss*w,ss*h,res.ctypes.data,z.ctypes.data,len(buf),buf.ctypes.data)
        return res
    face=channel(np.broadcast_to(np.arange(1,len(f)+1)[:,None],f.shape)).round().astype(int)-1
    if coverage is not None:coverage.append(face>=0)
    y,x=np.where(face>=0)
    ind=face[y,x]
    inv=inv[f]
    scale=channel(inv)[y,x]
    def attr(arr):
        return np.column_stack([channel(a*inv)[y,x]/scale for a in arr.transpose(2,0,1)])
    t=attr(uv)
    pixels=np.empty((len(x),3),'f')
    if normal_maps is not None:xy=np.empty((len(x),2),'f')
    for j,(rgb,mask,ramps) in enumerate(images):
        k=head[ind]==j
        def fetch(img):
            if img is None:return
            coord=(t[k,::-1]*len(img)-.5).T
            return np.column_stack([map_coordinates(c,coord,order=1,mode='nearest',output='f')
                        for c in img.transpose(2,0,1)])/255
        if normal_maps is not None:xy[k]=fetch(normal_maps[j][:,:,:2])*2-1
        base=fetch(rgb)
        pixels[k]=base if look is None else apply(base,fetch(mask),ramps[look])
    if look and not unlit:
        normal=unit(attr(n))
        if normal_maps is not None:
            from transfer_textures import frame
            edges=v[f[:,1:]]-v[f[:,:1]]
            delta=uv[:,1:]-uv[:,:1]
            tangent,bitangent=frame(edges[ind,0],edges[ind,1],delta[ind,0],delta[ind,1],normal)
            z=np.sqrt(np.maximum(0,1-(xy**2).sum(1,keepdims=True)))
            normal=unit(normal*z+tangent*xy[:,:1]-bitangent*xy[:,1:])
        key=unit(view+up*1.1) if sun else unit(view+up*.86-right*.68)
        sky=normal[:,2]
        light=.55+.13*sky+.53*np.maximum(0,normal@key)
        rim=np.maximum(0,normal@unit(-view+up*.5+right))**2
        pixels*=light[:,None]*[1.02,1,.985]+rim[:,None]*[.28,.34,.43]
    rgb=np.empty((*face.shape,3),np.uint8)
    rgb[:]=[51,59,68]
    rgb[y,x]=(pixels*255+.5).clip(0,255)
    return Image.fromarray(rgb).resize((w,h),Image.Resampling.BOX if sun else Image.Resampling.LANCZOS)

def distance():
    v=np.load(work/'Standing_actual.npy',mmap_mode='r')[0]
    h=np.ptp(v[:,2])
    c=[0,0,v[:,2].min()+h/2]
    motion=np.load(work/'motion.npz')
    r=np.einsum('ij,jkl->ikl',motion['weights'],motion['StandingR'][0])
    panels=[]
    for version,path in zip(['Installed','Stage 5'],[source,export]):
        for level,size in enumerate([450,450,180,72]):
            (_,_,n,uv,j),layers,normals=decode(path,level)
            f=np.vstack([np.load(work/f's4/faces{level}_{i}.npy') for i in [0,1]])
            assert n.shape[:2]==f.shape
            m=v,f,unit(np.einsum('tijk,tik->tij',r[f],n)),uv,j
            def shot(a,center,span,w,h,ss=3):
                return render(m,layers,a,center,span,w,h,'aa',sun=True,ss=ss,normal_maps=normals)
            panel=Image.new('RGB',(427,466),(51,59,68))
            panel.paste(shot(-9,c,h*466/size,213,466,4),(0,0))
            panel.paste(shot(-26,[0,-6,1585],288,214,220),(213,0))
            panel.paste(shot(4,[0,-36,1250],596,214,246),(213,220))
            panels.append((f'{version}     /     LOD {level}     /     {size} px and detail',panel))
    grid('s5/distance',4,panels)

if __name__=='__main__':
    draft='draft' in sys.argv
    compare=[('Installed',decode(source)),('Stage 5',decode(work/'s5/probe.glb' if draft else export)),
             ('M352',decode(P.parents[2]/'assets_source/worlds/mm7/models/mm7_m352.glb'))]
    check_dyes(compare[0][1],compare[1][1])
    tiles=[]
    for name,span,angle,center,man in [
        ('Face',223,-12,[0,-67,1582],[0,-67,1518]),
        ('Throat',211,16,[0,-68,1423],[0,-65,1352]),
        ('Hand',234,57,[389,0,894],[363,-27,848])]:
        for label,(mesh,images,normals) in compare:
            for mode in ['Base colour','Lit clay','Lit colour']:
                clay_mode=mode=='Lit clay'
                sets=[(np.full((2,2,3),177,'u1'),np.zeros((2,2,4),'u1'),{'aa':[]}) for _ in images] if clay_mode else images
                pic=render(mesh,sets,angle,man if label=='M352' else center,span,415,326,
                    look=None if mode=='Base colour' else 'aa',normal_maps=normals if mode!='Base colour' else None)
                tiles.append((f'{name}    /    {label}    /    {mode}',pic))
    grid('s5/skin',3,tiles)
    tiles=[]
    for name,center,span in [('Sleeve',[294,0,1192],496),('Vest',[0,-92,1153],548),
                              ('Trousers',[0,-45,730],439),('Belt',[80,-78,1052],359)]:
        for label,(mesh,images,normals) in compare[:2]:
            pic=render(mesh,images,10,center,span,475,345,'aa',normal_maps=normals)
            tiles.append((f'{name}    /    {label}',pic))
    grid('s5/cloth',2,tiles)
    if not draft:distance()
