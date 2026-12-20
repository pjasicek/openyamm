"""Direct decimation from the frozen source, with separate closed-edge budgets."""
from review import *
from paint_view import pose
from bind import stage5,stage6
from scipy.sparse import coo_matrix,csgraph
import pymeshlab as ml
import sys
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from unwrap_lods import unwrap
folder=work/'s4'
if stage5:pose=np.load(work/'s5/open.npy')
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

def shells(t):
    return csgraph.connected_components(coo_matrix((np.ones(t.size),
           (t.ravel(),np.roll(t,1,1).ravel()))),directed=False)[1][t[:,0]]

shell=shells(T)
parts=np.full(len(T),'detail',dtype='U14')
budgets={
    'head':(804,418,176),'neck':(254,165,122),'arms':(580,258,128),
    'bells':(644,336,248),'skirt':(640,365,210),'veil':(560,252,144),
    'band':(100,0,0),'wire':(164,0,0),'waist':(188,144,70),'beads':(10,0,0)}
for k,labels in dict(neck='Bodice Neck Skin',arms='Arm Hand Nail',bells='Sleeve Lining',
                     skirt='Skirt Underskirt Hem Stocking Shoe Sole',veil='Roll Veil',beads='Bead Necklace').items():
    parts[np.isin(tags,labels.split())]=k
parts[tags=='Veil inside']='veil'
parts[tags=='Seam']='seam'
budgets['seam']=(0,0,0)
parts[(shell==shell[tags=='Face'][0])&(parts=='detail')]='head'
for i in np.unique(shell[parts=='detail']):
    m=shell==i
    v=V[T[m]]
    if v[:,:,2].mean()<1170:key='waist'
    elif np.ptp(v[:,:,2])>30:key='wire'
    else:key='band'
    parts[m]=key
assert set(parts)==set(budgets)
np.save(folder/'parts.npy',parts)

def check(t):
    edges=np.c_[t.ravel(),np.roll(t,1,1).ravel()]
    _,n=np.unique(np.sort(edges,1),axis=0,return_counts=True)
    assert n.min()==n.max()==2,np.unique(n,return_counts=True)
    assert len(np.unique(edges,axis=0))==len(edges)
    assert len(np.unique(np.sort(t,axis=1),axis=0))==len(t)
    a,b,c=V[t].transpose(1,0,2)
    assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-6

def run(l):
    q=np.ones(len(V))
    for k,g in [('Lining',.5),('Hem',2),('Sole',3),('Hand',.65),('Stocking',.4),('Veil inside',.35)]:
        q[np.unique(T[tags==k])]=g
    for side in [sections['bell'][3]]:
        mirror=dict(zip(sections['arm'],sections['mirror']))
        q[side+[mirror[i] for i in side]]=6
    q[np.argmax(V[:,2])]=7
    rows=[]
    for key,limits in budgets.items():
        budget=limits[l-1]
        if not budget:continue
        src=np.flatnonzero(parts==key)
        if key=='beads':
            # Keep the front and back poles, plus the same equator on every bead.
            gems=[]
            for i in np.unique(shell[src]):
                v=np.unique(T[shell==i])
                ring=v[abs(V[v,1]-V[v,1].mean())<.2]
                if len(v)==18:ring=v[[0,2,3,5]]
                x,_,z=V[ring].mean(0)
                ring=ring[np.argsort(np.arctan2(V[ring,2]-z,V[ring,0]-x))]
                assert len(ring) in (4,8)
                for a,b in zip(ring,np.roll(ring,-1)):
                    gems.extend([[a,b,v[4]],[b,a,v[1]]])
            f=np.array(gems)
        elif key=='bells':
            left=[]
            from scipy.spatial import cKDTree
            limits=[('Sleeve',[248,104,72]),('Lining',[74,64,52])] if stage5 else [
                ('Sleeve',[192,104,72]),('Lining',[130,64,52])]
            for name,count in limits:
                side=T[(tags==name)&(V[T,0].mean(1)>0)]
                priority=np.ones(len(V))
                priority[sections['bell'][2]]=2
                priority[np.array(sections['bell'][2])[[11,15,19]]]=3
                # Let the inner wall simplify first to keep the pale rim narrow from behind.
                if name=='Lining' and stage5:
                    rim,inside=sections['bell'][7:9]
                    priority[rim],priority[inside]=[(4,.25),(.1,2),(1,.25)][l-1]
                    if l<3:
                        priority[inside[9:16]]*=12
                        priority[rim[11:]]*=4
                elif name=='Lining':
                    # Preserve the return at the folded lip so the inside stays behind the outer wall.
                    priority[sections['bell'][7]]=2 if l==1 else (1 if stage6 else .25)
                reduced=cut(pose,side,count[l-1],priority)
                assert np.isin(sections['bell'][3],reduced).all()
                left.append(reduced)
            left=np.vstack(left)
            reverse=left[:,::-1]
            dist,right=cKDTree(V).query(V[reverse]*[-1,1,1])
            assert dist.max()<.01,dist.max()
            f=np.vstack([left,right])
        elif key in ('waist','band','wire'):
            f=np.vstack([cut(V,T[shell==i],max(52 if key=='waist' and np.sum(shell==i)==84 else 8,
                                                  int(budget*np.sum(shell==i)/len(src))))
                          if budget<len(src) else T[shell==i] for i in np.unique(shell[src])])
        else:f=cut(pose if key in ('arms','skirt') else V,T[src],budget,q if key=='skirt' else None)
        rows.append((key,f))
        print(key,len(f),end=' ',flush=True)
    check(np.vstack([t for key,t in rows]))
    print('total',sum(len(t) for key,t in rows),flush=True)
    for part,size in [('body',2048>>l),('head',max(256,1024>>l))]:
        faces=[]
        groups=[]
        for key,t in rows:
            head=(key in ('head','band'))|((key in ('wire','beads'))&(V[t,2].mean(1)>1444))
            if key=='beads':head=np.isin(t[:,0],T[tags=='Bead'])
            keep=t[np.broadcast_to(head if part=='head' else np.logical_not(head),len(t))]
            if len(keep):
                faces.append(keep)
                groups.extend([key]*len(keep))
        f=np.vstack(faces)
        packing=V[f].copy()
        if l>1 and part=='body':
            # Additional coverage where the two rows change from geometry to paint.
            packing[np.array(groups)=='veil']*=2.3
            packing[np.array(groups)=='neck']*=2.3
        uv=unwrap(packing.reshape(-1,3)*.001,np.arange(f.size).reshape(-1,3),size)
        assert np.isfinite(uv).all() and (abs(np.linalg.det(uv[:,1:]-uv[:,:1]))>1e-12).all()
        np.savez(folder/f'{part}{l}.npz',tri=f,groups=groups,uv=uv,size=size)
if __name__=='__main__':
    for level in sys.argv[1:] or [1,2,3]:run(int(level))
