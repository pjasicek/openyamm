"""Reproduce the sprite chroma over continuous ramps, preserving the wool detail."""
from palette import *
from regions import sample,channels
from scipy import ndimage as nd
out=P/'textures'
def build():
    face,xyz,inside=sample('body',2048)
    zones=channels('body',face,xyz)
    tags=np.load(W/'body_uv.npz')['tags']
    base=np.array(Image.open(out/'body_basecolor.png'))
    # Exposed mantle and tunic, slung belt, jewel cabochons.
    means=[[91,81,48],[70,85,43],[66,67,61],[67,65,57]]
    ramps=[[] for _ in range(3)]
    report=[]
    for j,(name,palette) in enumerate(zip(['Mantle','Tunic','Sash','Gem'],swatches())):
        pixels=base[(tags==name)[face]&inside&(zones==j+1)]
        lum=linear(pixels)@Y
        low,high=np.quantile(lum,[0,1])
        low*=.73
        high*=1.17
        if j==2:low=0.
        ref=palette.mean(0)
        for k,rgb in enumerate(ref):
            # Maintain the hue variation across the native shade ladder. Fit mean luma separately.
            v=palette[:,k]
            table=v[np.argsort(v@Y)]
            p=np.linspace(0,1,16)
            raw=table[(p*(len(table)-1)).astype(int)]
            tint=rgb/(rgb@Y)
            scale=srgb(low+p*(high-low))
            relative=scale/(pixels@Y).mean()
            colour=tint*.78+.22*raw/np.maximum((raw@Y)[:,None],2)
            if j==2 and k==0:colour=np.array([.964,.994,1.128])
            target=means[j][k]
            for _ in range(3):
                stops=(colour*(target*relative)[:,None]).clip(0,255)
                r=dict(range=[float(low),float(high)],colors=linear(stops).round(7).tolist())
                res=apply_ramp(pixels,r).mean(0)
                target*=means[j][k]/(res@Y)
            ramps[k].append(r)
            report.append(dict(region=name,tier='ABC'[k],native=hsv(rgb).round(1).tolist(),
                rendered=hsv(res).round(1).tolist(),Y=round(float(res@Y),1)))
    (out/'ramps.json').write_text(json.dumps(ramps,indent=2))
    stats={}
    for name in ['Sleeve','Trousers','Hand','Cuff','Steel','Cape','Mantle','Tunic','Panel','Cord']:
        m=(tags==name)[face]&inside
        v=base[m]@Y
        stats[name]=dict(Y=round(float(v.mean()),2),spread=np.percentile(v,[5,50,95]).round(1).tolist())
    for name in ['Face','Hair','Moustache']:
        f,_,valid=sample('head',1024)
        m=(np.load(W/'head_uv.npz')['tags']==name)[f]&valid
        stats[name]=dict(Y=round(float((np.array(Image.open(out/'head_basecolor.png'))[m]@Y).mean()),2))
    print(stats)
    old=json.loads((R/'s3/installed.json').read_text())
    for name,src in [('Hand','glove'),('Cuff','glove'),('Sleeve','sleeve'),('Trousers','trousers')]:
        stats[name]['lift']=round(float(stats[name]['Y']/(old[src][0]@Y)-1)*100,1)
    (R/'s3/values.json').write_text(json.dumps(dict(samples=report,maps=stats),indent=2))
    print([stats[k]['lift'] for k in ['Hand','Cuff','Sleeve','Trousers']])
    for i,r in enumerate(ramps):
        assert len(r)==4 and all(len(v['colors'])==16 for v in r)
        for row in report[i::3]:print(row['tier'],row['region'],row['rendered'])
if __name__=='__main__':build()
