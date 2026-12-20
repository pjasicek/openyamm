"""Read back the actual exported corners and maps for the native-size studio comparisons."""
from inputs import *
from scipy.spatial import cKDTree
w=work/'s4'
d=np.load(work/'bound.npz')
tree=cKDTree(d['v'])
for name in sys.argv[1:]:
    near=name.isdigit() or name=='full'
    path=w/name
    path.mkdir(exist_ok=True)
    g=Glb((w if name=='full' else path)/('Mep.glb' if near else 'final.glb'))
    doc=g.json
    for level in ([0] if near else range(4)):
        tri,parts,ids,normals,uv=[],[],[],[],[]
        tex=path/f'lit{level}'
        tex.mkdir(exist_ok=True)
        for i,p in enumerate(doc['meshes'][level]['primitives']):
            attrs={k:g.accessor(x) for k,x in p['attributes'].items()}
            face=g.accessor(p['indices']).astype(int).reshape(-1,3)
            err,idx=tree.query(attrs['POSITION']@C.T)
            assert err.max()<1e-7
            tri.extend(face+len(ids))
            parts.extend([i]*len(face))
            ids.extend(idx)
            normals.extend(attrs['NORMAL']@C.T)
            uv.extend(attrs['TEXCOORD_0']*[1,-1]+[0,1])
            if level>=2:
                stem=['mep','mep_head'][i]
                m=doc['materials'][p['material']]
                pair=m['pbrMetallicRoughness']
                for suffix,t in zip(['basecolor','normal','orm','region_mask'],[pair['baseColorTexture'],
                       m['normalTexture'],pair['metallicRoughnessTexture'],m['extras']['openyamm_region_mask']]):
                    im=doc['images'][doc['textures'][t['index']]['source']]
                    b=doc['bufferViews'][im['bufferView']]
                    start=b['byteOffset']
                    (tex/f'{stem}_{suffix}.png').write_bytes(g.bin[start:start+b['byteLength']])
        np.savez(path/f'mesh{level}.npz',tri=tri,parts=parts,ids=ids,normals=normals,uv=uv)
        print(name,level,len(tri),len(set(ids)))
