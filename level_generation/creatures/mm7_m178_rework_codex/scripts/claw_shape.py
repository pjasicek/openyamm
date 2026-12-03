"""Remove the two surplus Meshy branches at their web rings, preserving the four native tips.
Operate on welded connectivity and emit caps with the boundary's original attributes.
"""
from common import *
from study import graph,connected_components,dijkstra
from scipy.spatial import cKDTree
from merge_head_material import compact,append_accessor

def digit_regions(pr,side,handmask):
    xyz,inv,gr=graph(pr);ids=np.unique(inv[handmask])
    sign=1 if side=='L' else -1
    refs=np.array([[.343,.441,.054],[.318,.263,.022],[.414,.187,.008],[.364,.277,-.056],[.352,.322,.078],[.426,.362,-.055]])
    refs[:,0]*=sign
    tips=ids[cKDTree(xyz[ids]).query(refs)[1]]
    seed=ids[np.linalg.norm(xyz[ids]-[sign*.465,.757,.045],axis=1).argmin()]
    gd=dijkstra(gr,indices=seed);groups=[]
    for j in range(len(tips)):
        # Take the earliest topological split that isolates just this actual painted tip.
        best=None
        for cut in np.linspace(.10,gd[tips[j]]-.004,80):
            take=ids[gd[ids]>cut];_,labels=connected_components(gr[take][:,take]);group=take[labels==labels[np.where(take==tips[j])[0][0]]]
            if np.isin(tips,group).sum()==1:
                best=group;break
        groups.append(best)
    return xyz,inv,gd,groups,tips
def trim(path,out):
    g=Glb(path);m=Model(g);old=Glb(BODY);names=[n['name'] for n in g.json['nodes']];report={}
    for l,mesh in enumerate(g.json['meshes']):
        pr=mesh['primitives'][0];attrs=pr['attributes'];xyz=g.accessor(attrs['POSITION']);tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        base=old.json['meshes'][l]['primitives'][0];att=base['attributes'];vs=old.accessor(att['POSITION']);js=old.accessor(att['JOINTS_0']).astype(int);ws=old.accessor(att['WEIGHTS_0']);dom=np.array(m.joints)[js[np.arange(len(vs)),ws.argmax(1)]]
        tree=cKDTree(vs);ix=tree.query(xyz)[1];regions=[]
        for side in 'LR':
            hand=names.index('B_'+side+'_Hand')
            uv,inv,gd,groups,tips=digit_regions(dict(positions=xyz,triangles=tri),side,dom[ix]==hand)
            # If a reduced branch no longer separates, keep that web; deleting it would amputate another digit.
            for k in (4,5):
                if groups[k] is not None:regions.append(groups[k])
        drop=np.isin(inv[tri],np.concatenate(regions)).any(1);kept=tri[~drop];removed=tri[drop]
        directed=lambda t:t[:,[0,1,1,2,2,0]].reshape(-1,2)
        edges=directed(removed);w=inv[edges];und=np.sort(w,1)
        _,ix,ct=np.unique(und,axis=0,return_index=True,return_counts=True)
        ring=edges[ix[ct==1]];other={tuple(e) for e in np.sort(inv[directed(kept)],axis=1)}
        ring=np.array([e for e in ring if tuple(sorted(inv[e])) in other])
        caps=[];edges_by_v={int(inv[a]):(a,b) for a,b in ring}
        while edges_by_v:
            start=next(iter(edges_by_v));k=start;poly=[]
            while k in edges_by_v:
                a,b=edges_by_v.pop(k);poly.append(a);k=int(inv[b])
            if k!=start or len(poly)<3:raise ValueError((l,'open cap',k,start,len(poly)))
            caps.extend([[poly[0],poly[j],poly[j+1]] for j in range(1,len(poly)-1)])
        outfaces=np.concatenate([kept,np.asarray(caps,int).reshape(-1,3)])
        referenced,remap=np.unique(outfaces,return_inverse=True)
        for key,ai in list(attrs.items()):
            val=g.accessor(ai)[referenced];desc=g.json['accessors'][ai]
            attrs[key]=(g.append_accessor(val,desc['type']) if desc['componentType']==5126 else
                    append_accessor(g.json,g.bin,val.astype('u1' if desc['componentType']==5121 else 'u2'),desc,34962))
        outfaces=remap.reshape(-1,3)
        pr['indices']=append_accessor(g.json,g.bin,outfaces.ravel().astype('u2'),dict(type='SCALAR',componentType=5123),34963)
        report[mesh['name']]=dict(before=len(tri),removed=len(removed),cap=len(caps),after=len(outfaces),separated_branches=len(regions))
    g.json,g.bin=compact(g.json,g.bin);g.write(out);save(ROOT/'review/finger-topology.json',report)
if __name__=='__main__':trim(Path(sys.argv[1]),Path(sys.argv[2]))
