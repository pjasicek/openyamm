"""Disambiguate the L1/L2 shared shoulder plate using its original welded shell, independent of vertex weights."""
from common import *
from surface import *
from clearance import pierces
from scipy.spatial import cKDTree
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import Creature
ref=Creature(OLD);tree=cKDTree(ref.rest)
labels=np.empty(len(ref.rest),object)
for joint,ids in zip(ref.comp_joint,ref.comp_verts):labels[ids]=joint
versions={}
for side in ('before','after'):
    path=P/f'work/stage/roots/{side}/worlds/mm6/models/mm6_spi1.glb'
    m=Model(Glb(path));surf=surfaces(m)[0]
    dist,ids=tree.query(surf.xyz);assert dist.max()<.000001
    name=labels[ids].astype(str)
    assert np.all(name[surf.tri]==name[surf.tri[:,:1]])
    la,lb=[surf.tri[np.char.endswith(name[surf.tri[:,0]],'_'+leg)] for leg in ['L1','L2']]
    rows={}
    for c in m.clips:
        end=m.clip_times(c)[-1];counts={}
        for i,t in enumerate(np.linspace(0,end,97)):
            xyz=surf.skin(palette(m,c,t));a,b=xyz[la],xyz[lb]
            alo,ahi=a.min(1),a.max(1);blo,bhi=b.min(1),b.max(1)
            use=np.flatnonzero(((ahi>=blo.min(0))&(alo<=bhi.max(0))).all(1))
            ia,j=np.where(((ahi[use,None]>=blo)&(alo[use,None]<=bhi)).all(2));ia=use[ia]
            if not len(ia):continue
            hit=pierces(a[ia],b[j])|pierces(b[j],a[ia])
            for pair in set(zip(name[la[ia[hit],0]],name[lb[j[hit],0]])):
                counts.setdefault('/'.join(pair),[]).append(round(float(t),6))
        rows[c]=counts
    versions[side]=dict(cook_sha256=sha(path),shell_pairs=rows)
save(P/'review/shared-shoulder-contacts.json',versions)
