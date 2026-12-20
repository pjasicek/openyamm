"""Keep a mip-safe outer border. Repack folded xatlas charts with stronger normal separation."""
from pathlib import Path
import numpy as np,sys,xatlas
from unwrap_lods import read_glb,source_faces,floats,PADDING
P=Path(__file__).resolve().parents[1]
sys.path.append(str(P.parent/'claude_shared/sparrow_venv/py/lib'/f'python{sys.version_info.major}.{sys.version_info.minor}'/'site-packages'))
import shapely
path=P/'work/s4'/sys.argv[1]
doc,b=read_glb(path/'lods.glb')
dest=path/'guarded'
dest.mkdir(exist_ok=True)
def valid(uv):
    polygons=shapely.polygons(uv)
    i,j=shapely.STRtree(polygons).query(polygons)
    k=i<j
    overlap=shapely.area(shapely.intersection(polygons[i[k]],polygons[j[k]]))
    return overlap.max()<1e-14 and shapely.area(polygons).min()>1e-12
for level in (2,3):
    f=f'lod{level}.npz'
    a=dict(np.load(path/'bake'/f))
    for i,pr in enumerate(doc['meshes'][level]['primitives']):
        size=int(a[f'p{i}_size'])
        uv=a[f'p{i}_uv']
        for penalty in [2,3,5,8,12,20]:
            if valid(uv):break
            points,ids=np.unique(floats(doc,b,pr['attributes']['POSITION']).astype('f'),axis=0,return_inverse=True)
            atlas=xatlas.Atlas()
            atlas.add_mesh(points,ids[source_faces(doc,b,pr)].astype('uint32'))
            chart=xatlas.ChartOptions()
            chart.normal_deviation_weight=penalty
            chart.fix_winding=True
            pack=xatlas.PackOptions()
            pack.padding=PADDING
            pack.bilinear=True
            pack.resolution=size
            atlas.generate(chart_options=chart,pack_options=pack)
            mapping,indices,xy=atlas[0]
            idx=indices.reshape(-1,3)
            assert np.array_equal(mapping[idx],ids[source_faces(doc,b,pr)])
            uv=xy[idx]
        uv=(uv*(1-5/size)+2.5/size).astype('f')
        assert valid(uv)
        a[f'p{i}_uv']=uv
        print(level,i,len(uv),size,round(min(uv.min(),1-uv.max())*size,2),flush=True)
    np.savez(dest/f,**a)
