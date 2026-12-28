"""Only the actual exported GLB drives pictures and checks."""
from common import *
from scipy.spatial.transform import Rotation
from scipy.sparse import csr_matrix
import importlib.util
spec=importlib.util.spec_from_file_location('raster', W/'fast.py')
fast=importlib.util.module_from_spec(spec)
spec.loader.exec_module(fast)
from PIL import Image,ImageDraw,ImageFont
g=G('',MODEL)
sk=g.j['skins'][0]
IB=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
names=[g.n[i]['name'] for i in sk['joints']]
V=[]; F=[]; rgb=[]; weights=[]; joint=[]; parts=[]
for prim in g.j['meshes'][0]['primitives']:
    a=prim['attributes']
    v=g.acc(a['POSITION'])
    f=g.acc(prim['indices']).reshape(-1,3).astype(int)
    F.append(f+sum(map(len,V)))
    V.append(v)
    mat=g.j['materials'][prim['material']]
    color=mat['pbrMetallicRoughness']['baseColorFactor'][:3]
    rgb.extend([color]*len(f))
    weights.append(g.acc(a['WEIGHTS_0']))
    joint.append(g.acc(a['JOINTS_0']))
    parts.extend([mat['name']]*len(v))
V=np.vstack(V); F=np.vstack(F); rgb=A(rgb)
K=np.vstack(joint); B=np.vstack(weights)
dom=A(names)[K[np.arange(len(K)),B.argmax(1)]]
parts=A(parts)
M=csr_matrix((B.ravel(),(np.arange(len(V)).repeat(4),K.ravel())),shape=(len(V),len(names)))
H=np.c_[V,np.ones(len(V))]
roles=[a['name'] for a in g.j['animations']]

def skin(world,i,yaw=0,pitch=0):
    mats=np.stack([world[n][i] for n in names])
    if yaw or pitch:
        turn=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
        half=Rotation.from_rotvec(turn.as_rotvec()/2).as_matrix()
        for key in ['B_Neck','B_Head']:
            k=names.index(key)
            mask=[names.index(q) for q in ('B_Head','EarRest','HairPress')]
            if key=='B_Neck':mask.append(k)
            base=mats[k,:3,3].copy()
            mats[mask,:3,3]=(mats[mask,:3,3]-base)@half.T+base
            mats[mask,:3,:3]=half@mats[mask,:3,:3]
    blend=(M@((mats@IB)[:,:3].reshape(len(names),12))).reshape(-1,3,4)
    return np.einsum('vij,vj->vi',blend,H)

def draw(x,az=0,el=0,at=(0,.88,0),size=1.96,res=400,persp=None,ss=2):
    if 'images' in g.j:
        from texture import render
        return render(x,az,el,at,size,res,persp,ss)
    convert=lambda p:A(p)[...,[0,2,1]]*[1,-1,1]
    im=fast.draw(convert(x),F,rgb,az,el,convert(at),size,res,ss=ss,persp=persp)
    return Image.fromarray((im*255).astype('uint8'))

def board(path,views,cols):
    w,h=views[0][0].size
    out=Image.new('RGB',(w*cols,(h+24)*((len(views)+cols-1)//cols)),(31,35,42))
    d=ImageDraw.Draw(out)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    for i,(pic,title) in enumerate(views):
        x,y=i%cols*w,i//cols*(h+24)
        out.paste(pic,(x,y+24))
        d.text((x+8,y+3),title,font=font,fill=(227,222,210))
    out.save(OUT/(path+'.png'))
