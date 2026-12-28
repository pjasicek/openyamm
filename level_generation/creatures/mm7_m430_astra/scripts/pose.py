"""Evaluate the exported skin, attachment and additive look in Blender space."""
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation
from fk import G
import fast
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
import os
final=os.environ.get('WIGHT_FINAL')=='1'
from retouch import revised
B=P/('review/stopB2' if final else 'review/stopB')
B.mkdir(exist_ok=True)
body=G('',P/'export/mm7_m430.glb')
knife=G('',P/'export/mm7_m430_dagger_astra.glb')
clips=[a['name'] for a in body.j['animations']]
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
def read(level=0):
    global points,colors,faces,labels,joints,weights,gear,verts,weld,shared
    v=[];f=[];c=[];m=[];j=[];w=[];off=0
    for g in (body,knife):
        for p in g.j['meshes'][level]['primitives']:
            a=p['attributes'];mat=g.j['materials'][p['material']]
            x=g.acc(a['POSITION']);tri=g.acc(p['indices']).astype(int).reshape(-1,3)
            v.append(x);f.append(tri+off);off+=len(x)
            m.extend([mat['name']]*len(tri));c.extend([mat['pbrMetallicRoughness']['baseColorFactor'][:3]]*len(tri))
            if g==body:j.append(g.acc(a['JOINTS_0']));w.append(g.acc(a['WEIGHTS_0']))
        if g==body:gear=off
    colors=np.array(c);faces=np.vstack(f);labels=np.array(m)
    points=np.c_[np.vstack(v),np.ones(off)];joints=np.vstack(j);weights=np.vstack(w)
    shared,weld=np.unique(points,axis=0,return_index=True,return_inverse=True)[1:]
    verts=np.empty(off,'U18');verts[faces]=labels[:,None]
if final:
    clay=body,knife
    body=G('',P/'ready/mm7_m430.glb')
    knife=G('',P/'ready/mm7_m430_dagger_astra.glb')
    from surface_view import draw,load_mesh
    def read(level=0):
        global points,colors,faces,labels,joints,weights,gear,verts,weld,shared,paint
        v=[];f=[];m=[];j=[];w=[];off=0
        paint=load_mesh(body,knife,level)
        old=np.load(P/'work'/f'surface{level}.npz')
        for g in (body,knife):
            for p in g.j['meshes'][level]['primitives']:
                attr=p['attributes']
                name=g.j['materials'][p['material']]['name'].removesuffix('_a')
                ids=np.load(P/'work/frozen'/(name+'.npz'))['fid']
                x=g.acc(attr['POSITION'])
                tri=g.acc(p['indices']).astype(int).reshape(-1,3)
                assert np.array_equal(x[tri]@C.T,revised(level,old)[old['f'][ids]])
                v.append(x);f.append(tri+off);off+=len(x)
                m.extend(old['labels'][ids])
                if g==body:j.append(g.acc(attr['JOINTS_0']));w.append(g.acc(attr['WEIGHTS_0']))
            if g==body:gear=off
        faces=np.vstack(f);labels=np.array(m);colors=None
        points=np.c_[np.vstack(v),np.ones(off)];joints=np.vstack(j);weights=np.vstack(w)
        shared,weld=np.unique(points,axis=0,return_index=True,return_inverse=True)[1:]
        verts=np.empty(off,'U18');verts[faces]=labels[:,None]
read()
sk=body.j['skins'][0]
names=[body.n[i]['name'] for i in sk['joints']]
ib=body.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def motion(clip,look=None,sample=None):
    t,W=body.world(clip,sample)
    if look:
        yaw,pitch=look
        r=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
        half=Rotation.from_rotvec(r.as_rotvec()/2).as_matrix()
        for key in ['B_Neck','B_Head']:
            center=W[key][:,:3,3].copy()
            for k in (['B_Neck','B_Head','LockCrown'] if key=='B_Neck' else ['B_Head','LockCrown']):
                W[k][:,:3,3]=(W[k][:,:3,3]-center)@half.T+center
                W[k][:,:3,:3]=half@W[k][:,:3,:3]
    mats=np.stack([W[n] for n in names],1)@ib
    def pose(i):
        x=np.einsum('vk,vkij,vj->vi',weights,mats[i][joints,:,:],points[:gear])
        return np.vstack([x,points[gear:]@W['Dagger'][i].T])[:,:3]@C.T
    return t,pose,{k:v[:,:3,3]@C.T for k,v in W.items()},W
def pic(v,az=0,el=0,at=(0,0,.89),size=1.96,res=340,persp=None,ss=2,tier=0):
    if final:return draw(paint,v,az,el,at,size,res,persp,ss,tier)
    n=fast.vnormals(v[shared],weld[faces])[weld]
    a=fast.draw(v,faces,colors,az,el,at,size,res,ss=ss,persp=persp,N=n)
    return Image.fromarray((a*255).astype('u1'))
def tile(rows,name):
    w=max(sum(a.width for a in row) for row in rows)
    b=Image.new('RGB',(w,sum(row[0].height for row in rows)),'#202733')
    y=0
    for row in rows:
        x=0
        for a in row:b.paste(a,(x,y));x+=a.width
        y+=row[0].height
    b.save(B/(name+'.jpg'),quality=95)
    if not final and name in ['turnaround','clip_Attack','clip_Death','corpse','a3_sleeve']:
        b.save(B/('a3_'+name.removeprefix('clip_').removeprefix('a3_')+'.png'))
