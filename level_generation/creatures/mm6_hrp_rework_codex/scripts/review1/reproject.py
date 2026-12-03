"""Refill the signed far charts from the signed near triangles by UV correspondence, preserving geometry."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

p=Path(__file__).resolve().parents[2]
sys.path.append(str(p/'scripts'))
from glb import Glb,png
from transfer_textures import material_maps,normalize,transfer
from build_lods import extend_uv

src=p/'work/review1/signed.glb'
g=Glb(src)
d=g.doc
stats=[]
for level in [2,3]:
    for k,(near,far) in enumerate(zip(d['meshes'][0]['primitives'],d['meshes'][level]['primitives'])):
        def geometry(pr):
            at=pr['attributes']
            return (g.accessor(pr['indices']).reshape(-1,3),*(g.accessor(at[key]).astype('f8')
                    for key in ['POSITION','NORMAL','TEXCOORD_0']))
        tri,pos,norm,uv=geometry(near)
        faces,x,fn,outuv=geometry(far)
        _,island=connected_components(coo_matrix((np.ones(tri.size),(tri.ravel(),np.roll(tri,1,axis=1).ravel())),
                                                 shape=(len(pos),)*2),directed=False)
        charts={i:np.flatnonzero(island[tri[:,0]]==i) for i in np.unique(island[tri[:,0]])}
        tree=cKDTree(pos)
        dist,neighbors=tree.query(x,k=24)
        dest=np.empty((len(faces),3,2))
        for i,face in enumerate(faces):
            normal=normalize(np.cross(x[face[1]]-x[face[0]],x[face[2]]-x[face[0]]))
            candidates=[a[b<=b[0]+1e-5] for a,b in zip(neighbors[face],dist[face])]
            votes={}
            for group in candidates:
                for j in group:
                    chart=island[j]
                    votes[chart]=votes.get(chart,0)+1+.05*(norm[j]@normal)
            chosen=max(votes,key=votes.get)
            for c,group in enumerate(candidates):
                matches=group[island[group]==chosen]
                dest[i,c]=uv[matches[np.argmax(norm[matches]@normal)]] if len(matches) and dist[face[c],0]<1e-5 else extend_uv(x[face[c]],charts[chosen],tri,pos,uv)
        maps=material_maps(d['materials'][far['material']])
        dim=g.image(d['textures'][maps['basecolor']]['source']).width
        pictures,coverage=transfer(d,g.bin,near,far,faces,outuv[faces],dim,param_uv=dest)
        for key,picture in pictures.items():
            index=d['textures'][maps[key]]['source']
            g.set_image(index,png(picture))
        stats.append(dict(level=level,part=k,size=dim,fill=coverage,correspondence=transfer.param_share))
        print(stats[-1],flush=True)
(p/'review/review1/reproject.json').write_text(json.dumps(stats,indent=2))
g.save(p/'work/review1/param.glb')
