"""Write the fitted skin and exact donor frames, sharing each material's geometry across the nine MM7 palettes."""
import copy,json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'mm6_pfem_rebuild_claude/scripts'))
from glbio import Glb
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import matrix_quaternion

D=np.load(P/'work/04_mesh.npz')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pos=D['p'].copy(); joints=D['j'].copy(); weights=D['w'].copy(); tri=D['tri']
_,shell=connected_components(coo_matrix((np.ones(tri.size),(tri.ravel(),np.roll(tri,1,1).ravel())),
    shape=(len(pos),len(pos))),directed=False)
pants=(shell==12); tunic=(shell==0)
assert pants.sum()==271 and tunic.sum()==672
# Extend each continuous graft underneath its rolled sleeve to cover the original cut.
for component,hand in [(71,11),(72,34)]:
    ids=np.flatnonzero(shell==component)
    wrist=D['rest'][hand,:3,3];axis=D['rest'][hand-1,:3,3]-wrist
    axis/=np.linalg.norm(axis)
    along=(pos[ids]-wrist)@axis
    blend=np.clip((along-.018)/.072,0,1);blend=blend*blend*(3-2*blend)
    # The donor stub is wrist-thick to its cut. Flare it toward the measured 4 cm native forearm.
    radial=(pos[ids]-wrist)-np.outer(along,axis)
    widen=np.clip((along+.008)/.083,0,1)
    pos[ids]+=radial*(.65*widen[:,None])+blend[:,None]*axis*.055
# Bring the covered trouser fabric under the tunic. Keep the exposed thigh and boot silhouette.
for side in [-1,1]:
    ids=np.where(pants&(pos[:,0]*side>=0))[0]
    depth=np.clip((pos[ids,1]-.59)/.15,0,1)
    pos[ids,0]+=(side*.098-pos[ids,0])*.48*depth
    pos[ids,2]*=1-.49*depth
# The free hem tracks the adjacent trouser leg at each side. The centre keeps a smooth cloth bridge.
for v in np.where(tunic&(pos[:,1]<.90))[0]:
    x,y,z=pos[v]; left=np.clip(.5+x/.105,0,1); left=left*left*(3-2*left)
    old=np.zeros(len(D['bones']));np.add.at(old,joints[v],weights[v])
    target=np.zeros_like(old);target[[54,58]]=[left,1-left]
    mix=np.clip((.90-y)/.12,0,1)
    blend=old*(1-mix)+target*mix
    keep=np.argsort(blend)[-4:][::-1];joints[v]=keep;weights[v]=blend[keep]/blend[keep].sum()
    pos[v,2]+=np.sign(z)*.010*mix
# Rivets, the buckle and the hanging strap must follow the fabric immediately beneath them.
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles
from scipy.spatial import cKDTree
cloth=tri[(shell[tri[:,0]]==0)&~D['head']]
a,b,c=pos[cloth].transpose(1,0,2);tree=cKDTree((a+b+c)/3)
small=[i for i in np.unique(shell) if (shell==i).sum()<90 and i not in (1,4,10,34,39,50,64,68)]
for v in np.flatnonzero(np.isin(shell,small)):
    near=tree.query(pos[v],k=24)[1]
    foot,bary=closest_on_triangles(np.repeat(pos[v:v+1],len(near),axis=0),a[near],b[near],c[near])
    k=np.linalg.norm(foot-pos[v],axis=1).argmin();corners=cloth[near[k]]
    mix=np.zeros(len(D['bones']))
    np.add.at(mix,joints[corners].ravel(),(weights[corners]*bary[k,:,None]).ravel())
    keep=np.argsort(mix)[-4:][::-1];joints[v]=keep;weights[v]=mix[keep]/mix[keep].sum()
# The continuous graft replaces the old cut forearm and two stray fingertips.
live=~np.isin(shell[tri[:,0]],[1,4,64,68])
src=Glb(P/'work/before_rework/mm7_m352.glb')
old=src.j; g=Glb(P/'work/before_rework/mm7_m352.glb'); g.bin=bytearray()
doc=g.j={'asset':{'version':'2.0','generator':'OpenYAMM MM7 PeasantMale rework'},'scene':0,'scenes':[{'nodes':[]}],
         'bufferViews':[],'accessors':[],'buffers':[{}],'materials':[],'skins':[],'nodes':[],'meshes':[]}
def image(path):
    blob=path.read_bytes()
    g.bin.extend(b'\0'*(-len(g.bin)%4))
    view={'buffer':0,'byteOffset':len(g.bin),'byteLength':len(blob)}; g.bin.extend(blob)
    i=len(doc['bufferViews']);doc['bufferViews'].append(view)
    k=len(doc.setdefault('images',[]));doc['images'].append({'bufferView':i,'mimeType':'image/png','name':path.stem})
    doc.setdefault('textures',[]).append({'source':k})
    return {'index':k}
bones=list(map(str,D['bones']));rest=D['rest'];parent=D['parent']
for name,world,p in zip(bones,rest,parent):
    m=np.linalg.solve(rest[p],world) if p>=0 else world
    doc['nodes'].append({'name':name,'rotation':matrix_quaternion(m[:3,:3]).tolist(),'translation':m[:3,3].tolist()})
for i,p in enumerate(parent):
    if p<0: doc['scenes'][0]['nodes'].append(i)
    else: doc['nodes'][p].setdefault('children',[]).append(i)
doc['skins']=[{'joints':list(range(len(bones))),'inverseBindMatrices':g.add(np.linalg.inv(rest).transpose(0,2,1),5126,'MAT4')}]
doc['scenes'][0]['nodes'].append(len(bones));doc['nodes'].append({'name':'M352','mesh':0,'skin':0})
prims=[];doc['meshes']=[{'name':'M352','primitives':prims}]
textured='--textured' in sys.argv
for group,flag in [('body',False),('head',True)]:
    sel=(D['head']==flag)&live;t=D['tri'][sel];uv=D['uv'][sel]
    data=np.c_[t.ravel(),uv.reshape(-1,2)]
    keys,inv=np.unique(data,axis=0,return_inverse=True)
    v=keys[:,0].astype(int)
    a={'POSITION':g.add(pos[v],5126,'VEC3',34962),'NORMAL':g.add(D['n'][v],5126,'VEC3',34962),
       'TEXCOORD_0':g.add(keys[:,1:],5126,'VEC2',34962),'JOINTS_0':g.add(joints[v],5123,'VEC4',34962),
       'WEIGHTS_0':g.add(weights[v],5126,'VEC4',34962)}
    m0=len(doc['materials']);prim={'attributes':a,'indices':g.add(inv,5123,'SCALAR',34963),'material':m0}
    prims.append(prim)
    if textured:
        maps={k:image(P/f'textures/{group}_{k}.png') for k in ['color','mr','normal','mask']}
        for variant in old['materials'][:9]:
            mat=copy.deepcopy(variant);mat['name']=variant['name']+'_'+group
            mat['pbrMetallicRoughness'].update(baseColorTexture=maps['color'],metallicRoughnessTexture=maps['mr'])
            mat['normalTexture']=maps['normal'];mat['extras']['openyamm_region_mask']=maps['mask'];doc['materials'].append(mat)
        prim['extensions']={'KHR_materials_variants':{'mappings':[{'material':m0+i,'variants':[i]} for i in range(9)]}}
    else: doc['materials'].append({'name':'M352_'+group,'pbrMetallicRoughness':{'metallicFactor':0}})
if textured:
    doc['extensions']={'KHR_materials_variants':old['extensions']['KHR_materials_variants']}
    doc['extensionsUsed']=['KHR_materials_variants']
assert len(bones)==75 and sum(len(D['tri'][D['head']==u]) for u in (False,True))==6735
g.save(P/'work/05_body.glb')
