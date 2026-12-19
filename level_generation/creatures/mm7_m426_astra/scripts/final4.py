"""Cross-check the exported cuts against the painted 60 Hz preview including the physical grip."""
from sheets4 import *
from grasp4 import distance
import shutil
from scipy.spatial import cKDTree
def cuts():
    parts=np.load(work/'parts.npy')
    result={}
    for l in range(4):
        ids=[]
        for file in [g,h]:
            for p in file.json['meshes'][l]['primitives']:
                t=file.accessor(p['indices']).astype(int).reshape(-1,3)
                a=p['attributes']
                v=file.accessor(a['POSITION'])@C*1000/scale4
                uv=file.accessor(a['TEXCOORD_0'])[t]
                assert abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()>1.e-10
                d,k=cKDTree(bind if file==g else wand['v']).query(v)
                assert d.max()<.001
                if file==g:
                    np.testing.assert_array_equal(J[k],file.accessor(a['JOINTS_0']))
                    assert abs(file.accessor(a['WEIGHTS_0'])-W[k]).max()<1.e-6
                    ids.append(k[t])
        tris=np.vstack(ids)
        if l:
            saved=dict(np.load(work/f'cuts{l}.npz'))
            original=np.vstack([x for k,x in saved.items() if k not in ('wand','head')]+[saved['head']])
            assert np.array_equal(tris,original)
        fist=saved['fist'] if l else T[parts=='fist']
        gap=999
        bob=0
        for clip in main:
            q=read_clip(clip)
            local=(q['v'][:,np.unique(fist)]-q['p'][:,len(bones)+1,None])@q['r'][:,len(bones)+1]
            t=np.searchsorted(np.unique(fist),fist)
            gap=min(gap,float(distance(local[:,t].reshape(-1,3,3)).min()-12))
            crown=q['v'][:,:sec['head'],2].max(1)
            top=np.unique(tris[tris<sec['head']])
            bob=max(bob,float((crown-q['v'][:,top,2].max(1)).max()))
        assert gap>=-2
        pixels=bob*scale4*[0,450,180,72][l]/1727
        assert pixels<.5
        result[l]=dict(min_grip_mm=gap*scale4,max_crown_loss_mm=bob*scale4,crown_pixels=pixels)
        print(l,result[l],flush=True)
    (r4/'silhouette.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':cuts()
