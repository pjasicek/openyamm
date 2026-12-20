"""Contrast on steel within each connected UV island, without leather or gutter pixels."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from paint import work, sample, parts, nd
steel_names = 'Plate Lames Rim Knuckle'.split()
Y = np.array([.2126,.7152,.0722],'f')

def charts():
    a = np.load(work/'body_uv.npz')
    uv = a['uv']*2048
    pos = a['positions']*1000
    steel = np.isin(parts(a),steel_names)
    f = np.unique(uv.reshape(-1,2),axis=0,return_inverse=True)[1].reshape(-1,3)
    graph = coo_matrix((np.ones(f.size),(f.ravel(),np.roll(f,1,1).ravel())))
    ids = connected_components(graph,directed=False)[1][f[:,0]]
    face,_,inside = sample('body',2048)
    for i in np.unique(ids[steel]):
        use = steel & (ids==i)
        area = np.linalg.norm(np.cross(pos[use,1]-pos[use,0],pos[use,2]-pos[use,0]),axis=1).sum()*.5
        mask = inside & use[face]
        density = np.sqrt(mask.sum()/area)
        box, = nd.find_objects(mask,1)
        yield int(i),box,mask[box],density,float(area)

def smooth(rgb,m,density):
    # 20 mm full width at half maximum. Renormalise the kernel at the physical boundary.
    blur = lambda a: nd.gaussian_filter(a,20*density/2.355,mode='constant')
    return blur((rgb@Y)*m)[m]/blur(m.astype('f'))[m]

if __name__=='__main__':
    from finish4b import dst,out,Image,json
    rgb = np.array(Image.open(dst/'m406_basecolor.png'))
    stats = {}
    for i,box,m,density,area in charts():
        y = smooth(rgb[box],m,density)
        stats[i] = dict(area=round(area),mean=float(y.mean()),sd=float(y.std()),spread=float(y.std()/y.mean()))
        print('%2d %8d %3d x %3d   %5.1f  %4.1f  %5.2f%%'%(i,area,*m.shape,y.mean(),y.std(),100*y.std()/y.mean()))
    (out/'spread.json').write_text(json.dumps(stats,indent=2))
    assert stats and all(.08<=x['spread']<=.16 for x in stats.values())
