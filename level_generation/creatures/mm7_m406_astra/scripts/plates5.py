"""Camera-locked comparisons, evaluated from the actual GLBs in the Stage 4 studio."""
from sheets4 import studio,steel,table,titled,sheet
from maps4 import *
from glb_pose import Model
from ladder5 import cuts
import photos
from scipy.spatial import cKDTree
D=W/'s5'
out=P/'review/s5'
studio.tex=P/'textures/s4c'
views={'front':(0,-1,.25),'back':(0,1,.3),'left':(1,0,.2),'right':(-1,0,.2),'q34':(.75,-.75,.35),'top':(.1,-.2,1)}
def setup(tag,sword,pose=None):
    g=Glb(tag if pose else W/'s4c/reviewed.glb' if tag=='source' else D/f'{tag}.glb')
    model=Model(g)
    world=model.world(model.sample(*(pose or ('Standing',0))))
    palette=world[model.joints]@model.inverse_binds
    vert=[];tri=[];ns=[];uvs=[];parts=[]
    for i,pr in enumerate(g.json['meshes'][0]['primitives']):
        vals={k:g.accessor(x) for k,x in pr['attributes'].items()}
        f=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        skin=np.einsum('ij,ijkl->ikl',vals['WEIGHTS_0'],palette[vals['JOINTS_0'].astype(int)])
        p=np.einsum('ijk,ik->ij',skin[:,:3,:3],vals['POSITION'])+skin[:,:3,3]
        n=photos.unit(np.einsum('ijk,ik->ij',skin[:,:3,:3],vals['NORMAL']))
        tri.append(f+sum(map(len,vert)))
        vert.append(p@C.T*1000)
        ns.append(n[f]@C.T)
        uvs.append(vals['TEXCOORD_0'][f])
        parts.append(np.full(len(f),i))
        if not pose:
            src=cKDTree(v).query(vals['POSITION']@C.T*1000)[1]
            assert np.max(abs(vert[-1]-ref[src]))<.04
    count=sum(map(len,tri))
    if sword:
        node=next(i for i,n in enumerate(g.json['nodes']) if n.get('name')=='Sword')
        M=world[node]
        pr=blade.json['meshes'][0]['primitives'][0]
        vals={k:blade.accessor(x) for k,x in pr['attributes'].items()}
        f=blade.accessor(pr['indices']).astype(int).reshape(-1,3)
        tri.append(f+sum(map(len,vert)))
        vert.append((vals['POSITION']@M[:3,:3].T+M[:3,3])@C.T*1000)
        ns.append(vals['NORMAL'][f]@M[:3,:3].T@C.T)
        uvs.append(vals['TEXCOORD_0'][f])
        parts.append(np.full(len(f),2))
        if not pose:assert np.max(abs(vert[-1]-np.load(W/'Standing_prop.npy')[0]))<.05
    studio.v=np.vstack(vert)
    studio.t=np.vstack(tri)
    studio.n=np.vstack(ns)
    studio.bd={'head':np.concatenate(parts)}
    studio.uv=np.vstack(uvs)
    studio.uv[:,:,1]=1-studio.uv[:,:,1]
    pts=studio.v[studio.t]
    studio.basis=np.linalg.pinv(studio.uv[:,1:]-studio.uv[:,:1])@(pts[:,1:]-pts[:,:1])
    return count
def clay(*cam):
    return photos.photo(dict(v=studio.v,tri=studio.t,n=studio.n),*cam[:5],elevation=cam[5])[0]
def texture(cam,tier='b'):
    return studio.view(tier,*cam,prop=steel)
ref=np.load(W/'s4/Standing_actual.npy')[0]
height=np.ptp(ref[:,2])
center=(ref.min(0)+ref.max(0))/2
def score(tag):
    setup(tag,False)
    for name,(x,y,z) in views.items():
        yaw,el=np.rad2deg([np.arctan2(x,-y),np.arctan2(z,np.hypot(x,y))])
        cam=(yaw,512,512,center,height*1.12,el)
        clay(*cam).save(D/f'{tag}_{name}_sil.png')
        texture(cam).save(D/f'{tag}_{name}_tex.png')
def details():
    face=ref[T[tags=='Eye']].mean((0,1))-[0,-55,19]
    left,right=[ref[h].mean(0) for h in s['hands']]
    hem=ref[np.unique(T[np.isin(tags,['Panel','Blue'])])].mean(0)
    knee=ref[T[tags=='Gold']].mean((0,1))
    print(face,left,right,hem,knee,flush=True)
    grouping={'portrait':[('Front',0,face,290,0),('Three-quarter',45,face,290,0),('Profile',90,face,290,0)],
       'hands':[('Free hand',32,left,266,10),('Sword hand',-28,right,285,8)],
       'armour':[('Knees',0,knee,520,3),('Greaves',25,knee-[0,0,227],535,4)],
       'cloth':[('Front hem',0,hem,463,3),('Rear hem',180,hem,463,3),('Coif',180,face+[0,30,-21],350,0)]}
    rows={key:[] for key in grouping}
    tiers=[]
    for tag in ['source',*cuts]:
        n=setup(tag,True)
        label=('4c' if tag=='source' else 'Conservative' if tag=='safe' else tag+' target')+f'  /  {n:,}'
        print(label,flush=True)
        for key,angles in grouping.items():
            col=[]
            for name,yaw,focus,span,elev in angles:
                cam=(yaw,368,320,focus,span,elev)
                col.append(titled(texture(cam),label+'    '+name))
                col.append(photos.background(clay(*cam)))
            rows[key].append(table(col))
        cam=(0,340,474,center,height*474/450,0)
        tiers.append(sheet([titled(texture(cam,k),label+'    '+k.upper()) for k in 'abc'],3))
    for key,cols in rows.items():sheet(cols,len(cols)).save(out/(key+'.png'))
    table(tiers).save(out/'tiers_450.png')
if __name__=='__main__':
    if 'score' in sys.argv:
        for tag in ['source',*cuts]:score(tag)
    else:details()
