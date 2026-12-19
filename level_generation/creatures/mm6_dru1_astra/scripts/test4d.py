"""Repeat 4c at its original exposure and compare the other dyes in raw and exposure-matched light."""
from matrix4c import inspect,matrix
from roll4d import *

def compare(tier,folder):
    # Use the same linear luminance for the mean of the 16 dye stops. No per-image adjustments.
    doc=Glb(desktop).json
    pr=doc['meshes'][0]['primitives'][2]
    def brightness(index):
        dye=doc['materials'][pr['material']+index]['extras']['openyamm_region_ramps'][0]
        return np.mean(dye['colors'],axis=0)@[.2126,.7152,.0722]
    exposure=brightness(0)/brightness(tier)
    results={}
    for l in range(4):
        old=Scene(versions['v3'],l,tier)
        new=Scene(desktop,l,tier)
        for clip,frame in [('Standing',0),('Walking',14),('Attack',42)]:
            old.pose(clip,frame)
            new.pose(clip,frame)
            for d in (2,3,5):
                for a in (-50,-25,0,25,50):
                    key=f'LOD{l}/{clip}_{frame:03d}_{d}m_{a:+d}.png'
                    image,tags=new.render(d,a)
                    previous,labels=old.render(d,a)
                    assert np.array_equal(tags,labels)
                    before=inspect(previous,labels)
                    raw=inspect(image,tags)
                    changed=np.any(previous!=image,axis=2)
                    assert not (changed&(tags!=1)).any()
                    # Preserve every raw flag, even outside the repair. No changed pixel may be flagged.
                    details=[]
                    for x,y,label in raw['dark']:
                        details.append(dict(x=x,y=y,label=label,rgb=image[y,x].tolist(),v3=previous[y,x].tolist()))
                        assert not changed[y,x] and image[y,x].max()>25
                    assert not raw['back'] and not raw['magenta']
                    results[key]=dict(v3=before['dark'],candidate=details,back=raw['back'],magenta=raw['magenta'],
                                      changed=int(changed.sum()))
        print('Raw',tier,l,flush=True)
    (folder/'raw.json').write_text(json.dumps(dict(exposure=exposure,frames=results),indent=2)+'\n')
    return exposure

if __name__=='__main__':
    tier=int(sys.argv[1])
    folder=review/('tier_'+'abc'[tier])
    folder.mkdir(exist_ok=True)
    ev=compare(tier,folder) if tier else 1.
    print('Linear light multiplier',ev,flush=True)
    matrix(desktop,folder,tier,ev)
