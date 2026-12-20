"""Read the actual exported meshes, ramp masks and matching staff levels. Compare in fixed cameras."""
from textured import *
final=Glb(P/'export/mm7_m322_astra.glb')
old=Glb(W/'original_s3/export/mm7_m322_astra.glb')
model=Model(final)
sword=next(i for i,node in enumerate(final.json['nodes']) if node['name']=='Sword')
ext='KHR_materials_variants'
def primitive(g,level):
    return g.json['meshes'][level]['primitives']

@lru_cache(None)
def mip(g,index,j):
    if j==0:return image(g,dict(index=index))
    a=mip(g,index,j-1).astype('f')
    # Treat the fourth mask channel as a region, never as opacity.
    if a.shape[2]==3:
        a=tt.srgb_to_linear(a/255)
    b=a.reshape(len(a)//2,2,a.shape[1]//2,2,-1).mean((1,3))
    if a.shape[2]==3:b=255*tt.linear_to_srgb(b)
    return np.rint(b).astype('uint8')

@lru_cache(None)
def pose_mesh(g,level,role,f):
    world=model.world(model.sample(role,f/60))
    palette=world[model.joints]@model.inverse_binds
    vs,ts,ns,uvs,groups=[],[],[],[],[]
    for i,prim in enumerate(primitive(g,level)+primitive(prop,level%4)):
        static=i==len(primitive(g,level))
        obj=prop if static else g
        def attr(s):return obj.accessor(prim['attributes'][s])
        v=attr('POSITION')
        t=obj.accessor(prim['indices']).astype(int).reshape(-1,3)
        if static:
            mat=world[sword]
            pos=v@mat[:3,:3].T+mat[:3,3]
            n=attr('NORMAL')@mat[:3,:3].T
        else:
            mats=np.einsum('nk,nkij->nij',attr('WEIGHTS_0'),palette[attr('JOINTS_0').astype(int)])
            pos=np.einsum('nij,nj->ni',mats[:,:3,:3],v)+mats[:,:3,3]
            n=np.einsum('nij,nj->ni',mats[:,:3,:3],attr('NORMAL'))
        uvs.append(attr('TEXCOORD_0')[t])
        groups.append(np.full(len(t),i))
        ts.append(t+sum(map(len,vs)))
        ns.append(unit(n[:,[0,2,1]]*[1,-1,1])[t])
        vs.append(pos[:,[0,2,1]]*[1000,-1000,1000])
    return np.vstack(vs),np.vstack(ts),np.vstack(ns),np.vstack(uvs),np.concatenate(groups)

def shot(level,angle,at,s,w,h,look=0,k='Standing',f=0,g=final,mips=None,ss=2):
    v,t,n,st,groups=pose_mesh(g,level,k,f)
    b=basis(angle)
    # Back-face cull in screen space, including the thin strips at the grip.
    a,c,d=v[t].transpose(1,0,2)
    visible=(np.cross(c-a,d-a)@b[2])<0
    cam=view(v,t[visible],n[visible],b,at,s,w,h,0,st[visible],groups[visible],ss)
    if level>=4:
        return cam([[np.full((2,2,3),156)],[np.full((2,2,3),115)]])
    maps,ramps=[],[]
    for i,p in enumerate(primitive(g,level)):
        mat=g.json['materials'][p['extensions'][ext]['mappings'][look]['material']]
        e=mat['extras']
        # Approximate the orthographic footprint with a common mip per set.
        density=[(2.12,.87),(2.12,.87),(.43,.17),(.19,.07)][level][i]
        j=max(0,round(np.log2(density/s))) if mips is None else mips
        maps.append([mip(g,r['index'],j) for r in (mat['pbrMetallicRoughness']['baseColorTexture'],e['openyamm_region_mask'])])
        ramps.append(e['openyamm_region_ramps'])
    return cam(maps+[[stick]],ramps)

def comparison():
    hair=[]
    for i in (0,4,8):
        for j in (0,2):
            for g,rev in ((old,'S3'),(final,'S4')):
                im=shot(0,180,[0,80,1481],1.04,254,585,i,g=g,mips=j)
                hair.append((f'{rev}   ·   {"ABC"[i//3]}{i%3+1}   ·   mip {j}',im))
    sheet('s4/hair',4,hair)
    hips=[]
    for i in (3,6):
        for a in (0,180):
            for g,rev in ((old,'S3'),(final,'S4')):
                im=shot(0,a,[0,0,948],.91,370,319,i,g=g)
                hips.append((f'{rev}   ·   {"BC"[i//3-1]}1   ·   {a}°',im))
    sheet('s4/cloth',4,hips)
    skin=[]
    for a in (0,-52):
        for g,rev in ((old,'S3'),(final,'S4')):
            skin.append((rev,shot(0,a,[0,0,1527],1.1,375,546,g=g)))
    sheet('s4/skin',4,skin)
def switches():
    faces=[]
    for size,levels in ((450,(0,1)),(180,(1,2))):
        for angle in (0,-38):
            for level in levels:
                s=size/1750
                n=round(280*s)
                im=shot(level,angle,[0,-25,1615],s,n,n,ss=4)
                faces.append((f'{size} px  ·  L{level}  ·  {angle}°',im.resize((270,270),Image.Resampling.NEAREST)))
    sheet('s4/faces',4,faces)
    # Magnified geometry and texture diagnostics alongside the true switch samples.
    close=[]
    for label,angle,at,s,look in [('Face',0,[0,-40,1613],1.13,0),('Grip',60,[278,-210,1043],1.42,3),
                                  ('Back',180,[0,90,1490],.55,4),('Cloth',-48,[-50,0,1063],.65,6)]:
        for i in range(4):close.append((f'{label}   ·   L{i}',shot(i,angle,at,s,300,324,look)))
    sheet('s4/detail_lods',4,close)
    for level,size in enumerate((450,180,72),1):
        poses=[('Walking',10,-39),('Walking',42,173),('Jog',23,30)]
        views=[]
        for role,f,a in poses:
            for j in (level-1,level):
                im=shot(j,a,[0,0,875],size/1750,round(.73*size),round(1.09*size),3,role,f,ss=3)
                card=Image.new('RGB',(max(210,im.width),im.height),'#2b333d')
                card.paste(im,((card.width-im.width)//2,0))
                views.append((f'L{j}  ·  {role}  {f}/60 s',card))
        sheet('s4/motion_'+str(size),6 if level>1 else 2,views)
    sheet('s4/shadows',4,[(f'Shadow {i}  ·  {role}',shot(i+4,a,[0,0,875],.23,294,454,k=role,f=f))
                           for role,f,a in [('Walking',10,-39),('Jog',14,153)] for i in range(4)])
if __name__=='__main__':
    comparison()
    switches()
