"""Direct cuts of the frozen bind. Keep original IDs through QEM, including common borders."""
import json,numpy as np,pymeshlab as ml
from pathlib import Path
P=Path(__file__).resolve().parents[1]
w=P/'work'
d=np.load(w/'bound.npz')
V,T,tag=d['v'].astype(float),d['tri'],d['tag']
sec=json.loads((w/'sections.json').read_text())
parts=np.full(len(T),'torso',dtype='U12')
parts[np.load(w/'head_uv.npz')['which']]='head'
parts[np.isin(tag,['Foot','Leg'])]='feet'
parts[tag=='Hand']=np.where(V[T[tag=='Hand'],0].mean(1)>0,'fist','free')
parts[np.isin(tag,['Border','Cloak','Binding'])]='cape'
parts[tag=='Chain']='chain'
parts[(np.isin(tag,['Skirt','Lining'])|((tag=='Gold')&(V[T,2].mean(1)<.5)))]='skirt'
# The head set includes bare shoulders. The torso keeps the keyhole and both armholes.
shares={'head':[1720,672,312],'feet':[412,174,90],'fist':[256,104,64],'free':[268,108,62],
        'cape':[812,400,208],'chain':[94,36,16],'skirt':[510,254,146],'torso':[1020,554,316]}
def cut(p,t,n,quality=None):
    rows,faces=np.unique(t,return_inverse=True)
    s=ml.MeshSet()
    ids=np.column_stack([np.arange(len(rows),dtype=float),np.zeros(len(rows))])
    q=np.ones(len(rows)) if quality is None else quality[rows]
    s.add_mesh(ml.Mesh(vertex_matrix=p[rows],face_matrix=faces.reshape(-1,3).astype('i'),
                     v_scalar_array=q,v_tex_coords_matrix=ids))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=n,qualitythr=.3,
        preserveboundary=True,optimalplacement=False,preservenormal=True,planarquadric=True,
        preservetopology=True,qualityweight=quality is not None)
    a=s.current_mesh()
    idx=rows[a.vertex_tex_coord_matrix()[:,0].astype(int)]
    assert np.allclose(p[idx],a.vertex_matrix(),rtol=0,atol=1e-8)
    return idx[a.face_matrix()]
def main():
    np.save(w/'parts.npy',parts)
    q=np.ones(len(V))
    for k,factor in [('Belt',2),('Cuff',2.8),('Border',3),('Foot',1.8)]:
        q[np.unique(T[tag==k])]=factor
    q[np.ravel(sec['hole'])]=4
    q[np.argmax(V[:,2])]=8
    for level in range(3):
        data={}
        for part,n in shares.items():
            t=T[parts==part]
            focus=q.copy()
            if part=='cape' and level:
                # The seated skirt needs a supporting break in both layers halfway down the back.
                focus[:]=1
                focus[np.unique(T[tag=='Border'])]=2.5
                for layer in ['cloak','lining']:
                    ids=np.array(sec[layer])
                    focus[ids[7,9:18]]=4
                    focus[ids[8,9:18]]=4*.62
            data[part]=cut(V,t,n[level],focus)
            print(part,len(t),len(data[part]),end=' | ')
        a=np.vstack(list(data.values()))
        edges=np.sort(np.vstack([a[:,[i,(i+1)%3]] for i in range(3)]),axis=1)
        _,count=np.unique(edges,axis=0,return_counts=True)
        print('total',len(a),np.unique(count,return_counts=True),flush=True)
        x=np.load(w/'wand.npz')
        data['wand']=cut(x['v']*.001,x['tri'],[346,178,94][level])
        np.savez(w/f'cuts{level+1}.npz',**data)
if __name__=='__main__':main()
