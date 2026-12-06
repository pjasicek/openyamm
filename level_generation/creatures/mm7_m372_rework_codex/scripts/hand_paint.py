"""Insert the female hand charts in unused MM7 atlas space and transfer the MM7 woman's skin onto them."""
from common import *
from PIL import Image,ImageDraw
from scipy import ndimage,signal
import io
sys.path.insert(0,str(C/'mm7_m372_texpass_claude/scripts'))
import texlib
from texture_quality import islands
g=Glb(oldpath);m=model(oldpath)
oldw={n['name']:w for n,w in zip(m.glb.json['nodes'],m.world({}))}
hand=np.load(P/'work/hand0.npz');co,_,_=hand_fit(hand,'L',oldw)
tri=hand['tri'];uv=hand['uv'];groups=islands(uv,co[tri]);size=512
# Break only the new charts at hand anatomy boundaries. Long palm and finger charts otherwise
# leave most of the available original atlas gaps too narrow at the required skin density.
zones=np.array([b.split('-')[0] if b.startswith('finger') else b.split('.')[0] for b in hand['bones']])
zone_names,ix=np.unique(zones,return_inverse=True)
weights=np.zeros((len(co),len(zone_names)))
for j,k in enumerate(ix):weights[:,k]+=hand['weights'][:,j]
groups=groups*(len(zone_names)+1)+weights[tri].mean(1).argmax(1)

def bitmap(tris,shape):
    im=Image.new('1',tuple(shape),0);draw=ImageDraw.Draw(im)
    for t in tris:draw.polygon([tuple(x) for x in t],fill=1)
    return np.array(im)
occupied=np.zeros((size,size),bool)
for lev in (0,1):
    d=g.prim(lev,0);sel=hands(d['POSITION'],d['idx']);keep=~sel[d['idx'][:,0]]
    occupied|=bitmap(d['TEXCOORD_0'][d['idx'][keep]]*size,(size,size))
occupied=ndimage.binary_dilation(occupied,iterations=2)
def pack(scale,occupied):
    occ=occupied.copy();out=uv.copy();trans={}
    labels=sorted(set(groups),key=lambda j:-np.prod(np.ptp(uv[groups==j].reshape(-1,2),axis=0)))
    for group in labels:
        u=uv[groups==group];minimum=u.min((0,1));placed=False
        for island_scale in np.arange(scale,.049,-.015):
            local=(u-minimum)*island_scale*size+2
            for rotate in [False,True]:
                q=local[...,::-1] if rotate else local
                extent=np.ceil(q.max((0,1))).astype(int)+3
                if max(extent)>=size:continue
                shape=ndimage.binary_dilation(bitmap(q,extent),iterations=2)
                matches=signal.fftconvolve(occ.astype('f'),shape[::-1,::-1].astype('f'),mode='valid')
                valid=np.argwhere(matches<.25)
                if not len(valid):continue
                y,x=valid[0];occ[y:y+extent[1],x:x+extent[0]]|=shape
                out[groups==group]=(q+[x,y])/size
                trans[group]=(minimum,rotate,np.array([x+2,y+2])/size,island_scale)
                placed=True;break
            if placed:break
        if not placed:return None
    return out,trans,occ
rough=np.load(P/'work/hand1.npz')
cid,_=projection(np.c_[rough['uv'].mean(1),np.zeros(len(rough['tri']))],np.c_[uv.reshape(-1,2),np.zeros(uv.size//2)],
                 np.arange(uv.size//2).reshape(-1,3))
charts={}
d=g.prim(0,0);pos=d['POSITION'];handmask=hands(pos,d['idx']);imgs=[]
for i in range(4):
    v=g.j['bufferViews'][g.j['images'][i]['bufferView']];o=v.get('byteOffset',0)
    imgs.append(np.array(Image.open(io.BytesIO(g.bin[o:o+v['byteLength']]))))
for side,sign in [('L',1),('R',-1)]:
    co,_,_=hand_fit(hand,side,oldw)
    for scale in np.arange(.50,.059,-.01):
        result=pack(scale,occupied)
        if result:break
    assert result,'No room for hand charts'
    new_uv,tr,occupied=result;rough_uv=rough['uv'].copy()
    for group,(lo,swap,offset,island_scale) in tr.items():
        u=rough_uv[groups[cid]==group]-lo
        rough_uv[groups[cid]==group]=(u[...,::-1] if swap else u)*island_scale+offset
    charts['lod0'+side]=new_uv;charts['lod1'+side]=rough_uv
    sel=handmask&(pos[:,0]*sign>0);oldtri=d['idx'][sel[d['idx'][:,0]]]
    for i,img in enumerate(imgs):
        v=g.j['bufferViews'][g.j['images'][i]['bufferView']];o=v.get('byteOffset',0)
        original=np.asarray(Image.open(io.BytesIO(g.bin[o:o+v['byteLength']])));S=len(img)
        face,bary=texlib.raster(new_uv,S);mask=face>=0
        q=np.einsum('vij,vi->vj',co[tri[face[mask]]],bary[mask]);ids,w=projection(q,pos,oldtri)
        original_uv=np.einsum('vij,vi->vj',d['TEXCOORD_0'][oldtri[ids]],w)
        a=texlib.bilinear(original,original_uv).round().astype(np.uint8)
        if i==2:a[:,:3]=[128,128,255]
        img[mask]=a;dd,ix=ndimage.distance_transform_edt(~mask,return_indices=True)
        pad=(dd<=max(1,S//512))&~mask;img[pad]=img[ix[0][pad],ix[1][pad]]
    print(side,'reprojected from own MM7 hand, chart scale',scale,'surface atlas share',mask.mean(),flush=True)
np.savez(P/'work/hand_uv.npz',**charts)
for i,img in enumerate(imgs):Image.fromarray(img).save(P/f'work/hand_atlas{i}.png')
