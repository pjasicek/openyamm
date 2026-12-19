"""Plan each level against the original welded skin. Use the house UV and shadow builder."""
import sys,json,numpy as np,pymeshlab
from pathlib import Path
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
work=P/'work'
s=json.loads((work/'sections.json').read_text())
d=np.load(work/'s2/rig.npz')
V=d['v'][:,[0,2,1]]*[.001,.001,-.001]
skin=d['tri']
parts=d['tags']
budgets={}
def reduce(x,t,count,bound=True):
    ids,faces=np.unique(t,return_inverse=True)
    m=pymeshlab.MeshSet()
    uv=np.c_[ids,np.zeros(len(ids))]
    m.add_mesh(pymeshlab.Mesh(vertex_matrix=x[ids],face_matrix=faces.reshape(-1,3).astype('i'),v_tex_coords_matrix=uv))
    m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(count),qualitythr=.3,
        preserveboundary=bound,optimalplacement=False,preservenormal=True,planarquadric=True,preservetopology=True)
    result=m.current_mesh()
    indices=result.vertex_tex_coord_matrix()[:,0].astype(int)
    assert np.allclose(x[indices],result.vertex_matrix(),atol=1e-8,rtol=0)
    return indices[result.face_matrix()]

def grasp(x,shape,pose,faces,count):
    # Avoid chords across the shaft. Check every new face in both the open bind and the loaded fist.
    b=d['names'].tolist().index('B_Staff')
    staff=pose[b]@d['bind'][b]
    q=((shape*1000-staff[:3,3])@staff[:3,:3])[:,:2]
    def normal(t,p):
        a,b,c=p[t].transpose(1,0,2)
        return np.cross(b-a,c-a)
    t=faces
    while len(t)>count:
        pairs=np.sort(np.vstack([t[:,[i,i-1]] for i in range(3)]),axis=1)
        unique,m=np.unique(pairs,return_counts=True,axis=0)
        edges=np.vstack((unique[m==2],unique[m==2,::-1]))
        edges=edges[~np.isin(edges[:,0],unique[m==1])]
        u,v=edges.T
        cost=np.zeros(len(u))
        for p in (shape,x):
            n=normal(t,p)
            n/=np.maximum(1e-14,np.linalg.norm(n,axis=1)[:,None])
            quad=np.zeros((len(p),3,3))
            for k in range(3):np.add.at(quad,t[:,k],n[:,:,None]*n[:,None,:])
            delta=p[v]-p[u]
            cost+=np.einsum('ni,nij,nj->n',delta,quad[u],delta)+.08*(delta*delta).sum(1)
        near={k:set() for k in np.unique(t)}
        for a,b in pairs:
            near[a].add(b)
            near[b].add(a)
        used=set()
        remap=np.arange(len(x))
        for a,b in edges[np.argsort(cost)]:
            if a in used or b in used or len(near[a]&near[b])!=2:continue
            nbr=np.array(list(near[a]-{b}))
            e=q[nbr]-q[b]
            mu=(-np.sum(e*q[b],1)/np.maximum(1e-12,(e*e).sum(1))).clip(0,1)
            if np.min(np.linalg.norm(q[b]+e*mu[:,None],axis=1))<13.85:continue
            old=t[(t==a).any(1)&~(t==b).any(1)]
            new=np.where(old==a,b,old)
            if any(((normal(old,p)*normal(new,p)).sum(1)<=0).any() for p in (x,shape)):continue
            remap[a]=b
            used.update(near[a]|near[b])
            if len(t)-2*np.sum(remap!=np.arange(len(x)))<=count:break
        if not used:break
        t=remap[t]
        t=t[(t!=np.roll(t,1,1)).all(1)]
    print('Closed grip',len(t),flush=True)
    return t

def simplify(x,t,target,curvature_weight=0):
    level=round(4-target/len(t)*5)
    assert level in (1,2,3)
    def pick(*values):return values[level-1]
    row=budgets.setdefault(level,{})
    dist,ids=cKDTree(V).query(x)
    assert dist.max()<1.e-6
    if len(t)==4626:
        result=reduce(x,t,pick(1580,550,216))
        row['head']=len(result)
        return result
    assert len(t)==7340
    ix=ids[t]
    # Remove matching rows and columns on both sides of each turned edge.
    remap=np.arange(len(V))
    def thin(grid,axis,keep):
        ref=np.asarray(grid).swapaxes(axis,0)
        nearest=np.argmin(abs(np.arange(len(ref))[:,None]-np.asarray(keep)),axis=1)
        remap[ref]=remap[ref[np.asarray(keep)[nearest]]]
    # Far rings minimize squared distance to chords across the seven rows, keeping the Death fold.
    cols=pick([0,1,*np.linspace(2,50,30).round().astype(int),51,52],
              [0,1,3,8,10,13,15,21,24,26,28,30,36,38,40,43,45,49,51,52],
              [0,1,3,8,10,13,16,18,21,24,26,28,30,36,38,40,43,45,49,51,52])
    rows=pick([0,1,2,3,4,5,6],[0,1,2,3,4,5,6],[0,2,3,6])
    for key in ['outer','inner']:
        thin(s[key],1,cols)
        thin(s[key],0,rows)
    for grid in s['bands']:thin(grid,0,rows)
    thin(s['collar'],1,pick([0,1,2,3,4,6,8,10,12,14,16,17,18,19,20],
                            [0,1,2,4,7,10,13,16,18,19,20],[0,1,2,5,10,15,18,19,20]))
    thin(s['collar'],0,pick(range(8),[0,2,3,4,5,7],[0,3,4,7]))
    for block in s['wings']:
        for grid in np.array(block).reshape(2,4,15):
            thin(grid,1,pick([0,2,4,5,6,7,8,9,10,12,14],[0,3,5,7,9,11,14],[0,4,7,10,14]))
            thin(grid,0,pick([0,2,3],[0,2,3],[0,2,3]))
    reverse=np.full(len(V),-1)
    reverse[ids]=np.arange(len(ids))
    groups={}
    def sheet(k,sel):
        f=reverse[remap[ix[sel]]]
        assert f.min()>=0
        groups[k]=f[(f!=np.roll(f,1,1)).all(1)]
    a=ix[:,0]
    sheet('robe',(a>=s['legEnd'])&(a<s['arms']))
    sheet('collar',np.isin(a,s['collar']))
    sheet('wings',np.isin(a,s['wings']))
    rose=s['roses']
    belt=rose[0][0]
    buckle=rose[-1][-1]+1
    groups['belt']=reduce(x,t[(a>=min(rose[0])-64)&(a<belt)],pick(86,50,32),False)
    # The four-triangle collapse inverted 15 shallow rosettes. Keep each domed face on its rim.
    if level==3:
        cap=np.array([[6,8,18],[8,10,18],[10,12,18],[12,6,18],[6,10,8],[6,12,10]])
        groups['rosettes']=reverse[np.asarray(rose)[:,cap].reshape(-1,3)]
    else:
        groups['rosettes']=np.vstack([reduce(x,t[np.isin(a,r)],pick(14,6,6),False) for r in rose])
    groups['pendant']=reduce(x,t[a>=buckle],pick(92,42,20),False)
    hand=np.isin(parts[np.load(work/'body_uv.npz')['which']],['Hand','Nail'])
    for side,label,n in [(-1,'fist',pick(374,158,76)),(1,'hand',pick(278,110,54))]:
        shape=x
        if side<0:
            pose=np.load(work/'s2/Standing_bake.npy')[0]
            m=np.einsum('nk,nkij->nij',d['weights'],pose[d['joints'],:3])
            shape=np.einsum('nij,nj->ni',m,np.c_[d['v'],np.ones(len(V))])[ids]*.001
        section=t[hand&(x[t[:,0],0]*side>0)]
        groups[label]=grasp(x,shape,pose,section,n) if side<0 else reduce(shape,section,n)
    main=((a<s['legEnd'])|((a>=s['arms'])&(a<s['armEnd'])))&~hand
    # The 2.6 mm relief of the chest bands disappears in a free collapse. Keep
    # their width, reducing along the V and folding the gold sidewalls flat at distance.
    facing=np.array([r[:3]+r[-2:] for r in s['chest'][:9]])
    dist,raised=cKDTree(d['v']).query(d['v'][facing[:,1:]]-[0,2.6,0])
    assert dist.max()<2.1
    panel=np.concatenate([facing,raised],axis=1)
    trim=np.isin(ix,panel).all(1)
    assert trim.sum()==136 and main[trim].all()
    thin(panel,0,pick(range(9),[0,2,3,4,5,7,8],[0,3,5,8]))
    if level>1:remap[facing[:,1:]]=remap[raised]
    sheet('chest bands and insert',trim)
    sheet('main',main&~trim)
    torso=groups.pop('main')
    rest=pick(5190,2396,1248)-row.get('head',pick(1580,550,216))-sum(map(len,groups.values()))
    print('Body remainder',rest,flush=True)
    groups['torso and limbs']=reduce(x,torso,rest)
    row.update({name:len(f) for name,f in groups.items()})
    print(level,row,flush=True)
    return np.vstack(list(groups.values()))

def run(staff):
    node='B_Staff' if staff else 'Sorcerer'
    if not staff:lod.collapse=simplify
    output=P/'export/mm6_sor1_staff_astra.glb' if staff else work/'reduced.glb'
    plan='1:.58,2:.35,3:.22' if staff else '1:.6,2:.4,3:.2'
    sys.argv=['build_lods.py',str(work/(node+'.glb')),node,str(output),plan]
    lod.main()
    doc,buf=lod.read_glb(output)
    for level,m in enumerate(doc['meshes'][:4]):
        print(m['name'],lod.triangles(doc,level))
        if staff:
            p=m['primitives'][0]
            y=lod.floats(doc,buf,p['attributes']['POSITION'])[:,1]
            print('Staff range',y.min(),y.max())
            assert abs(y.min()+1.05)<.005 and abs(y.max()-.71)<.005
if __name__=='__main__':
    (P/'export').mkdir(exist_ok=True)
    run(True)
    run(False)
    (P/'review/s4/budgets.json').write_text(json.dumps(budgets,indent=2))
