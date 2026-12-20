"""Indexed MM7 standing and walking samples, using the original m322 cloth and hair index ranges."""
from study import *
import hashlib
sys.path.insert(0,str(C/'claude_shared'))
import region_variants as rv
import tier_textures as tt
tex=P/'textures'
names=['m322_'+g+str(n) for g in 'abc' for n in (1,2,3)]
# Compare proportional change in the same diffuse camera to the measured game deltas.
previous=json.loads((P/'review/s3/brightness.json').read_text())
baseline=np.array([previous[k]['luma'][:2] for k in names]).T
game=np.array([[75.3,45.7,47.,200.9,37.9,33.7,166.4,130.2,76.2],
               [133.4,74.7,112.6,230.9,238.6,198.9,165.7,74.5,225.3]])
goals=game.copy()
goals[0]*=[.92,.92,.92,1.,.90,.90,1.,1.,1.]
goals[1]=[116,57,89,207,229,176,140,57,231]
targets=baseline*goals/game
def native():
    inv=json.loads((C/'mm7_m322_claude/references_native/inventory.json').read_text())
    def file(info,base):
        f=base/info['path']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==info['sha256']
        return f
    pal=np.stack([np.frombuffer(file(inv['palette_sources'][str(j)],R).read_bytes()[:768],np.uint8).reshape(256,3)
                  for j in range(323,332)]).astype(float)
    archive=R/'assets_legacy/sprites_mm7_monsters_20261021'
    ids=np.concatenate([np.asarray(Image.open(file(v,archive))).ravel() for k,v in inv['sources'].items()
                        if k[4] in 'sw'])
    out=[]
    for a,b in [(100,170),(174,235)]:
        src=ids[(ids>=a)&(ids<b)&(np.ptp(pal,axis=0).max(1)[ids]>7)]
        order=src[np.argsort(rv.luminance(pal[0,src]/255))]
        out.append(np.stack([pal[:,i].mean(1) for i in np.array_split(order,16)],1))
    return np.array(out)
def proof():
    from textured import posed
    return posed(0,[0,0,875],.65,600,1200,5200)

boxes=[(346,564,376,674),(282,48,318,65),(313,119,330,132),(288,181,312,198)]
def build():
    from textured import maps,sample_pixels
    data=native()
    art=maps()
    (frame,groups,coords,light)=proof().samples
    y,x=np.nonzero(frame)
    gains=[]
    ramps={name:[] for name in names}
    for i,part in enumerate(('body','head')):
        base,mask=art[i]
        lum=rv.luminance(base[mask[:,:,i]>249]/255.)
        lo,hi=np.percentile(lum,[2,98])
        x0,y0,x1,y1=boxes[i]
        sel=(x>=2*x0)&(x<2*x1)&(y>=2*y0)&(y<2*y1)
        assert np.all(groups[sel]==i)
        src=sample_pixels(base,coords[sel])/255
        weight=sample_pixels(mask,coords[sel])[:,i:i+1]/255
        assert weight.mean()>.98
        gains.append([])
        for j,name in enumerate(names):
            # Smooth palette dithering while retaining native hue at each lightness.
            rgb=data[i,j]
            b=rgb@rv.LUMA
            tone=rgb[7:].mean(0)
            q=np.linspace(-1,1,16)[:,None]
            chroma=rgb/np.maximum(b[:,None],1)
            hue=tone/(tone@rv.LUMA)
            ratio=.9*hue+.1*chromatic(chroma)
            if i==1 and j in [0,2,6]:
                ratio=ratio*[.99,1,.86]
            swatch=ratio*(1+.30*q+.08*(b[:,None]/b.mean()-1))
            def evaluate(gain):
                colors=np.minimum(255,swatch*gain)
                ramp=dict(range=[lo,hi],colors=rv.srgb_to_linear(colors/255).round(7).tolist())
                pix=tt.apply(src,weight,[ramp])
                luma=(pix*light[sel,None]*255)@rv.LUMA
                return ramp,float(luma.mean())
            goal=targets[i,j]
            # Each original sample already includes the highlight allowance.
            low,high=0,375
            for _ in range(16):
                mid=.5*(low+high)
                if evaluate(mid)[1]<goal:low=mid
                else:high=mid
            ramp,actual=evaluate(mid)
            ramps[name].append(ramp)
            gains[-1].append([round(mid,2),round(actual,2)])
    cfg=dict(variants=names,palette_ids=list(range(323,332)),materials=[
        dict(base=part,prefix=prefix,mask=part+'_region_mask.png',regions=['trousers','hair'],ramps=ramps)
        for part,prefix in [('body','Elf'),('head','ElfHead')]])
    (tex/'ramps.json').write_text(json.dumps(cfg,indent=1))
    (P/'review/s4/native_stops.json').write_text(json.dumps(dict(samples=data.tolist(),fit=gains,boxes=boxes)))
    print('fit',gains)
def chromatic(chroma):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(chroma,1.35,axis=0)
if __name__=='__main__': build()
