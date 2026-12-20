"""Audit the new maps on the frozen cuts using stage 4's area integrals."""
from means4 import D, evaluate, read_atlas, maps, np, lru_cache, json
from means4 import head, regions, v, geometry, bary, Image, linear, srgb
from finish4b import stage, out, dst

@lru_cache(None)
def images(level,i):
    return read_atlas(dst if level<=1 else stage/f'lod{level}',i)

def balance(a,level):
    # A few distant triangles sample across a boundary or borrow an island. Protect the
    # existing colour of mail and leather texels and compensate for the changed plate area.
    path = stage/f'lod{level}/m406_basecolor.png'
    rgb = np.array(Image.open(path))
    old = np.array(Image.open(D/f'lod{level}/m406_basecolor.png'))
    n = len(rgb)
    f,q = a['faces'],a['uv']
    def support(group):
        take = (f[:,0]>=0)&~head&(regions==group)
        area = geometry(v[f[take]])[2]
        p = (bary(16)@q[take]*n-.5).clip(0,n-1.001)
        ix = p.astype(int)
        dx = p-ix
        weight = np.zeros((n,n))
        for i,j in [(0,0),(0,1),(1,0),(1,1)]:
            w = np.prod(1-abs(dx-[i,j]),-1)
            np.add.at(weight,(ix[...,1]+j,ix[...,0]+i),w*area[:,None])
        return weight
    metal = {key:support(key) for key in ('Steel','Gold')}
    other = support('Mail')+support('Leather')
    protected = other>sum(metal.values())
    rgb[protected] = old[protected]
    changed = (rgb!=old).any(2)
    for _ in range(3):
        images.cache_clear()
        Image.fromarray(rgb).save(path)
        stats = evaluate(f,q,level,images=images)
        for key,w in metal.items():
            r = stats[key]
            use = changed & (w>.5*sum(metal.values()))
            delta = (linear(r['near'])-linear(r['far']))*w.sum()/w[use].sum()
            rgb[use] = np.uint8(srgb(linear(rgb[use])+delta).clip(0,255)+.5)
    Image.fromarray(rgb).save(path)
    images.cache_clear()

if __name__=='__main__':
    maps(dst,stage)
    for level,count in enumerate([5000,2016,1200],1):
        a = np.load(D/f'mesh{count}.npz')
        if level>=2:
            balance(a,level)
        stats = evaluate(a['faces'],a['uv'],level,images=images)
        (out/f'means{level}.json').write_text(json.dumps(stats,indent=2))
        for k,r in stats.items():
            error = max(r['linear_Y_error'],r['sRGB_error'])
            if error>.02 or k in ('Steel','Gold'):
                print(level,k,round(error*100,2),r['near'],r['far'],flush=True)
        assert all(max(r['linear_Y_error'],r['sRGB_error'])<.03 for r in stats.values())
