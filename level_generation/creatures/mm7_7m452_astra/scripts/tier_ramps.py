"""Sample the three changing ramps on the indexed native frames."""
from rows import *
T=P/'textures'
def linear(v):return np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92)
def srgb(v):return np.where(v>.0031308,1.055*np.maximum(v,0)**(1/2.4)-.055,12.92*v)
if __name__=='__main__':
    rows=json.loads((O/'rows.json').read_text())[:9]
    lum=np.array([.2126,.7152,.0722])
    views=[bitmap(i) for i in range(5)]
    bits=np.concatenate([v.ravel() for v in views])
    # Isolate the tuft above the skull. The tunic and the hair occupy adjacent ramps.
    lock=np.concatenate([v[np.flatnonzero(v.any(1))[0]:][:7].ravel() for v in views])
    assert np.count_nonzero(lock>=182)>.8*np.count_nonzero(lock)
    stats=[]
    for row in rows:
        look=[]
        for n,(a,b,part) in enumerate([(201,255,'body'),(151,181,'body'),(182,200,'head')]):
            # Only pixels of this part take the dye. Keep the two end stops
            # useful on both black wool and ivory.
            source=lock if n==2 else bits
            idx=source[(source>=a)&(source<=b)]
            cols=palette(row['palette'])[idx].astype(float)
            cols=cols[np.argsort(cols@lum)]
            pixels=np.asarray(Image.open(T/f'{part}_basecolor.png'))/255.
            mask=np.asarray(Image.open(T/f'{part}_region_mask.png'))[:,:,n]
            valid=np.load(P/f'work/{part}_bake.npz')['valid']
            levels=linear(pixels[(mask>240)&valid])@lum
            lo,hi=np.percentile(levels,[.25,99.9])
            stops=np.linspace(lo,hi,16)
            m=np.median(levels)
            # Map around the native middle light, without clipping either end.
            quant=np.interp(stops,[lo,m,hi],[.07,.62,.988])
            s=[]
            for h,q in zip(stops,quant):
                d=np.arange(len(cols))/len(cols)-q
                rgb=np.average(cols,axis=0,weights=np.exp(-(d/.034)**2))
                rgb=np.maximum(rgb*1.22,18)+8
                rgb=np.clip(rgb*(.82+.18*np.sqrt(h/m)),0,251)
                s.append(linear(rgb/255.).round(6).tolist())
            look.append(dict(range=[float(lo),float(hi)],colors=s))
            stats.append([row['row'],row['skin'],row['palette'],n,len(levels),np.median(cols,0).round(),(srgb(np.array(s)[[0,7,15]])*255).round().astype(int).tolist()])
        row['ramps']=look
    (T/'7m452_ramps.json').write_text(json.dumps(rows,indent=2))
    (O/'ramps.txt').write_text('\n'.join(' '.join(map(str,x)) for x in stats)+'\n')
    print(*(s[:6] for s in stats),sep='\n')
