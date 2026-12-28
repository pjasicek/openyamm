"""Pre-UV geometry trials only. Collapse each level directly from the weighted surface."""
import numpy as np, bpy, json, bmesh
from pathlib import Path
P=Path(__file__).resolve().parents[1]
bones,parts=json.loads((P/'work/mesh.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
data={}
def hem(level,points):
    # Keep a continuous outer panel and the return edge at the hem. A generic
    # reduction can collapse the front and lining together.
    n=[18,12,12,12,12,9,6][level]
    rows=[0,2,4,6,8,10,12,14] if level==0 else [0,3,5,8,10,13]
    v=points[rows,::36//n,:].reshape(-1,3)
    f=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            f.extend([[a,a+n,b],[b,a+n,b+n]])
    for j in range(1,n-1):
        f.extend([[0,j,j+1],[len(v)-n,len(v)-n+j+1,len(v)-n+j]])
    return v,np.array(f)
for group,ps,budgets in [('body',parts[:-1],[3980,1580,886,1190,990,596,346]),('club',parts[-1:],[190,94,46])]:
    v=[];f=[];regions=[]
    for label,vs,fs,c,w in ps:
        if label=='Robe':
            rings=np.asarray(vs).reshape(-1,36,3)
            continue
        f.extend(np.asarray(fs)+len(v))
        v.extend(vs);regions.extend([label]*len(fs))
    mesh=bpy.data.meshes.new(group)
    mesh.from_pydata((np.array(v)/1000).tolist(),[],np.array(f).tolist())
    obj=bpy.data.objects.new(group,mesh)
    bpy.context.collection.objects.link(obj)
    if group=='body':
        # Interpolate finger influences along the edges that actually collapse.
        # The neighbouring finger may be closer in the open hand.
        groups={b:obj.vertex_groups.new(name=b) for b in bones}
        offset=0
        for label,vs,fs,c,w in ps:
            if label=='Robe':continue
            if label.endswith('Palm') or label=='Doublet':
                for j,weights in enumerate(w):
                    for bone,value in weights.items():groups[bone].add([offset+j],value,'REPLACE')
            offset+=len(vs)
    for i,face in enumerate(mesh.polygons):face.material_index=list(dict.fromkeys(regions)).index(regions[i])
    mod=obj.modifiers.new('Trial','DECIMATE')
    mod.use_collapse_triangulate=True
    for i,target in enumerate(budgets):
        if group=='body':
            rv,rf=hem(i,rings)
            target-=len(rf)
        budget=target
        for trial in range(5):
            mod.ratio=budget/len(f)
            deps=bpy.context.evaluated_depsgraph_get()
            o=obj.evaluated_get(deps)
            m=o.to_mesh()
            vertices=np.array([v.co[:] for v in m.vertices])*1000
            faces=np.array([p.vertices[:] for p in m.polygons])
            groupId=np.array([p.material_index for p in m.polygons])
            piece=np.empty(len(vertices),dtype='U14')
            piece[faces.ravel()]=np.repeat(np.array(list(dict.fromkeys(regions)))[groupId],3)
            if group=='body':
                hands=np.zeros((len(vertices),len(bones)))
                for pt in m.vertices:
                    for wg in pt.groups:hands[pt.index,wg.group]=wg.weight
            o.to_mesh_clear()
            # A collapsed closed shell may leave a pair of opposed triangles.
            _,rev,count=np.unique(np.sort(faces,axis=1),axis=0,return_inverse=True,return_counts=True)
            faces=faces[count[rev.ravel()]==1]
            used,ix=np.unique(faces,return_inverse=True)
            piece=piece[used]
            vertices=vertices[used]
            if group=='body':hands=hands[used]
            faces=ix.reshape(-1,3)
            if abs(len(faces)-target)<5:break
            budget+=target-len(faces)
        if group=='body':
            faces=np.vstack([faces,rf+len(vertices)])
            vertices=np.vstack([vertices,rv])
            piece=np.r_[piece,np.repeat("Robe",len(rv))]
        print(group,i+1,len(faces))
        key=group+str(i+1)
        if group=='body':
            data[key+'hands']=hands[np.char.endswith(piece[:len(hands)],'Palm')|(piece[:len(hands)]=='Doublet')]
        data[key+'region']=piece
        data[key+'v']=vertices; data[key+'f']=faces
np.savez(P/'work/levels.npz',**data)
