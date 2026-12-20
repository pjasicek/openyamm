"""Keep the native palette hue for each fabric. Use the lead's patch luma and saturation."""
import json,sys
import numpy as np
from texels import P
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import srgb_to_linear,linear_to_srgb,LUMA
out=P/'textures'
variants=['mep_a','mep_b','mep_c']
ids=dict(zip(variants,[804,805,806]))
# Palette indices grouped by garment in mepsta0. The final triples are A, B and C patch targets.
families={
 'sash':([1,3,5,7,153,154,158],[103,103,103],[83,101,96],[.73,.54,.02]),
 'coat':([99,101,103,104,110,115,120],[202,198,188],[198,184,194],[.06,.07,.14]),
 'trousers':([47,48,53,56,58,74,76],[66,69,79],[59,88,64],[.15,.03,.33]),
 'turban':([24,35,41],[190,192,226],[193,172,121],[.16,.03,.33]),
 'beard':([26,99,103,104,115],[220,218,210],[220,213,146],[.06,.06,.14]),
 'skin':([167,177,180,181,182,185,206],[151,97,62],[109,109,108],[.50,.36,.33])}
def stops(palette,region,index):
    subset,base,y,sat=families[region]
    dye=palette[subset].mean(0)
    hue=(dye-dye.min())/max(np.ptp(dye),.01)
    colour=1-sat[index]*(1-hue)
    colour*=y[index]/(colour@LUMA)
    if region=='beard':colour*=.961
    mid=linear_to_srgb(srgb_to_linear(np.array(base)/255.)@LUMA)*255
    radius={'skin':72,'sash':40,'trousers':44}.get(region,66)
    lo,hi=srgb_to_linear(np.array([mid-radius,min(mid+radius,255)])/255.)
    scale=linear_to_srgb(np.linspace(lo,hi,16))*255/mid
    values=srgb_to_linear(np.minimum(scale[:,None]*colour/255.,1))
    assert np.all(np.diff(values@LUMA)>0)
    return dict(range=[lo,hi],colors=values.round(7).tolist())

if __name__=='__main__':
    data=[]
    for stem,names in [('mep',['sash','coat','trousers','skin']),('mep_head',['turban','beard','skin'])]:
        ramps={}
        for i,v in enumerate(variants):
            path=P.parents[2]/f'assets_dev/worlds/mm6/textures/pal{ids[v]}.act'
            palette=np.fromfile(path,'u1')[:768].reshape(256,3)
            ramps[v]=[stops(palette,name,i) for name in names]
        data.append(dict(base=stem+'_a',prefix=stem,mask=stem+'_region_mask.png',regions=names,palettes=ids,ramps=ramps))
    (out/'mep_ramps.json').write_text(json.dumps(dict(variants=variants,materials=data),indent=2))
