"""Matched desktop swatches and close views. Use the same sampled Standing and aim as the look check."""
from seams5d import *

modes=['Paint','Side','Front','Above']
def aim(model,turn):
    m=model.world(model.sample('Standing',0))[model.joints]
    if turn:
        half=Rotation.from_euler('y',turn/2,degrees=True).as_matrix()
        for joint in (4,5):
            chain=[joint]
            for i,parent in enumerate(par):
                if parent in chain:chain.append(i)
            pivot=m[joint,:3,3].copy()
            m[chain,:3,3]-=pivot
            m[chain,:3]=half@m[chain,:3]
            m[chain,:3,3]+=pivot
    return m@model.inverse_binds

def swatches(key,angle=0,turn=0,l=0,scale=2.5,size=(800,980),center=(0,-55,1464),head_only=False):
    path=desktop(key)
    g=Glb(path)
    skin=aim(Model(g),turn)
    width,height=size
    vs=[];ts=[];ns=[];uvs=[];parts=[]
    for i,pr in enumerate(g.json['meshes'][l]['primitives']):
        if head_only and i!=1:continue
        p,a,t=raw(g,l,i)
        b=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],skin[a['JOINTS_0'].astype(int)])[:,:3]
        pos=blender(np.einsum('vij,vj->vi',b,np.c_[a['POSITION'],np.ones(len(b))]))*1000
        ts.append(t+sum(map(len,vs)))
        vs.append(pos)
        ns.append(unit(blender(np.einsum('vij,vj->vi',b[:,:,:3],a['NORMAL']))))
        uvs.append(a['TEXCOORD_0'])
        parts.append((pr,len(t)))
    v,t,n,uv=map(np.vstack,(vs,ts,ns,uvs))
    if turn:center=Rotation.from_euler('z',turn,degrees=True).apply(center)
    q,basis=camera(v,angle,center)
    xyz=q[t]*[scale,-scale,-.001]+[width/2,height/2,6]
    ids=buffer(xyz,np.repeat(np.arange(1,len(t)+1)[:,None],3,1),width,height).astype(int)-1
    y,x=np.where(ids>=0)
    f=ids[y,x]
    a=xyz[f,:,:2]
    pair=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-a[:,0],np.linalg.inv(a[:,1:]-a[:,:1]))
    bary=np.c_[1-pair.sum(1),pair]
    def interp(data):return np.einsum('ij,ijk->ik',bary,data[t[f]])
    coord=interp(uv)
    normals=unit(interp(n))
    colour=np.empty_like(normals)
    mapped=np.empty_like(normals)
    start=0
    for p,count in parts:
        indices=np.where((f>=start)&(f<start+count))[0]
        start+=count
        if not len(indices):continue
        rgb,_,nm=maps(path,g,p)
        strength=g.json['materials'][p['material']]['normalTexture'].get('scale',1.)
        zeros=np.zeros(len(indices))
        colour[indices]=255*srgb(sample([linear(rgb.astype(float)/255)],coord[indices],zeros))
        xy=sample([nm],coord[indices],zeros)[:,:2]/127.5-1
        face=t[f[indices]]
        mapped[indices]=mapped_normal(v[face],uv[face],normals[indices],xy,strength)
    def frame(c):
        im=np.full((height,width,3),background,'B')
        im[y,x]=np.clip(c+.5,0,255)
        return Image.fromarray(im)
    frames=[frame(colour)]
    facing=smooth(abs(normals@basis[2])/.55)
    edge=.65+.35*facing
    for direction in ([-.81,.42,.55],[0,.20,1],[.12,.93,.35]):
        diffuse=np.maximum(0,mapped@(unit(np.array(direction))@basis))
        frames.append(frame(colour*((.57+.56*diffuse)*edge)[:,None]))
    return frames

def sheet(name,title,subtitle,rows):
    table('Druidess     /     '+title,subtitle,rows,name,review)
    print(name,flush=True)

def lights():
    for a,turn in [(0,0),(-40,0),(40,0),(45,45)]:
        old,now=[swatches(key,a,turn) for key in ('old','new')]
        rows=[((label+'    /    v5',label+'    /    5d'),join([o,n],2)) for label,o,n in zip(modes,old,now)]
        sheet('light_'+str(a),'Head at '+str(a)+'°'+('    /    head turned 45°' if turn else ''),
              '5× at 2.5 px/mm    ·    desktop base level    ·    BC7 paint and BC5 normals    ·    diffuse and view-angle shading',rows)

def other_views():
    for l in range(3):
        rows=[]
        for a in (0,-68,68,135,180):
            before,after=[swatches(k,a,l=l,scale=1.6,size=(500,620),head_only=a!=0) for k in ('old','new')]
            row=join([before[0],after[0],before[1],after[1]],4)
            rows.append(((f'{a}°   /   v5 paint','5d paint','v5 side light','5d side light'),row))
        old,now=[swatches(k,[0,-1,-.60],l=l,scale=1.6,size=(500,620),center=(0,-55,1510)) for k in ('old','new')]
        rows.append((('Hood below   /   v5 paint','5d paint','v5 front light','5d front light'),join([old[0],now[0],old[2],now[2]],4)))
        sheet('wrap_'+str(l),'Temples and nape    /    LOD'+str(l),
              'Front includes hood    ·    sides and rear isolate the head to expose normally covered surfaces',rows)
if __name__=='__main__':
    if 'wrap' in sys.argv:other_views()
    else:lights()
