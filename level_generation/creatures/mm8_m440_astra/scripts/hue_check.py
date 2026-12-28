"""Only base colour PNGs and the offsets and lengths needed to store them may differ."""
from hashlib import sha256
from PIL import Image
from view import G, io, np, P, new

def compare(asset, allowed):
    before, after = [G('',root/asset) for root in (P/'work/b2',new)]
    names = {im['bufferView']:im['name'] for im in before.j['images']}
    changed = set()
    print(asset)
    for g in (before,after):
        assert len(g.j['buffers'])==1 and g.j['buffers'][0].pop('byteLength')==len(g.b)
        end = 0
        for view in g.j['bufferViews']:
            start = view['byteOffset']
            assert start == end+(-end%4) and not any(g.b[end:start])
            end = start+view['byteLength']
        assert end<=len(g.b)<=end+3 and not any(g.b[end:])
    views = zip(before.j['bufferViews'],after.j['bufferViews'],strict=True)
    for i,(left,right) in enumerate(views):
        def payload(g,view):
            start = view.pop('byteOffset')
            return g.b[start:start+view['byteLength']]
        x,y = payload(before,left),payload(after,right)
        if x==y:
            if i in names:print(names[i],'unchanged',sha256(x).hexdigest())
            continue
        name = names[i]
        assert name in allowed
        changed.add(name)
        for img,view in ((x,left),(y,right)):
            assert view.pop('byteLength')==len(img)
        assert y==(P/'work/paint'/(name.removeprefix('m440_')+'.png')).read_bytes()
        src,dst = [Image.open(io.BytesIO(data)) for data in (x,y)]
        assert src.mode==dst.mode=='RGB' and src.size==dst.size
        delta = np.asarray(dst,dtype=np.int16)-np.asarray(src,dtype=np.int16)
        error = abs(delta@[.2126,.7152,.0722]).max()
        assert error<=.107
        print(name,src.size,np.any(delta,axis=2).sum(),'changed pixels including gutters',
              'maximum luma change',round(error,4))
        print('  B2',sha256(x).hexdigest())
        print('  B3',sha256(y).hexdigest())
    assert changed==allowed and before.j==after.j
    print(len(before.j['accessors']),'accessors,',len(before.j['bufferViews'])-len(changed),
          'unchanged buffer views. Remaining JSON identical. Alignment bytes zero.')

compare('mm8_m440.glb',{'m440_body_color','m440_head_color'})
compare('mm8_m440_club_astra.glb',{'m440_club_color'})
