"""Calibrate gentle wool shading to the lit portion of each native palette."""
from colour_gate import *
doc=json.loads((tex/'pmn2_ramps.json').read_text())
dyes=doc['materials'][0]['ramps']
native=source()
d=np.load(scratch/'meter.npz')
lo,hi=.165,.404
grid=np.linspace(lo,hi,16)
L=d['lin']@rv.LUMA
anchors=np.array([np.clip(L[t],lo,hi).mean() for t in d['tests']])
assert anchors[0]>anchors[1]
for i,key in enumerate(dyes):
    if i<3:
        samples=[r[i] for r in native]
        values=[lit_median(c) for c in samples]
        hue=np.array([c.mean(0) for c in samples])
        if i==0:hue[:,2]*=1.09
    else:
        values=[92,82]
        hue=np.array([[107.,73,147]]*2)
    hue/=(hue@rv.LUMA)[:,None]
    t=(grid-anchors[1])/(anchors[0]-anchors[1])
    chroma=mix(hue[1],hue[0],smooth(t))
    lum=values[1]+(values[0]-values[1])*t
    colors=rv.srgb_to_linear(chroma*lum[:,None]/255)/.85
    dyes[key]=[dict(range=[lo,hi],colors=clip(colors*level['tiers'][key],0,1).round(7).tolist())]
(tex/'pmn2_ramps.json').write_text(json.dumps(doc,indent=2)+'\n')
