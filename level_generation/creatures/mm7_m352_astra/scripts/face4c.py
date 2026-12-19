"""Compare the two 1K head sets in bind coordinates and exercise the runtime dye blend."""
from plates import *
from texels import sample
from tier_textures import srgb_to_linear

f,pos,valid=sample('head',1024)
kind=tags[np.load(work/'head_uv.npz')['which'][f]]
x,y,z=pos.transpose(2,0,1)
u=abs(x)
rgb,m,ramps=layers(maps)[1]
old,prior,_=layers(work/'s4c/graded')[1]
result={}
k=valid&(u>=12)&(u<49)&(z>1544)&(z<1559)&(y<-55)
def height(mask):
    # Average alpha in matching 1 mm columns over the same 15 mm strip.
    col=u[k].astype(int)-12
    return float((np.bincount(col,weights=mask[k,2]/255)*15/np.bincount(col)).mean())
heights=[height(mask) for mask in (prior,m)]
trim=100*(1-heights[1]/heights[0])
result.update(brow_mm=heights,trim_percent=trim)
def arch(a,b):
    band=k&(u>=a)&(u<b)
    return float(np.average(z[band],weights=m[band,2]))
result['inner_middle_mm']=[arch(15,21),arch(25,31)]
print(result,flush=True)
assert 30<=trim<=35 and arch(15,21)>=arch(25,31)
v1,v2=old@LUMA,rgb@LUMA
face=valid&np.isin(kind,['Brow','Face'])&(y<-70)
for name,area in [('socket',(u>16)&(u<40)&(z>1543)&(z<1549)&(v1<125)),
                  ('root',(u>10)&(u<17)&(z>1535)&(z<1545))]:
    # Compare bare socket shadows, excluding candidate 2's brow pigment.
    a=face&area&(prior.max(2)==0)
    before,after=[float(np.median(v[a])) for v in (v1,v2)]
    result[name]=[before,after,100*(after/before-1)]
    print(name,result[name],flush=True)
    assert a.sum()>500 and 35<=result[name][2]<=45
cheek=valid&(u>21)&(u<45)&(z>1505)&(z<1524)&(y<-54)&(prior.max(2)==0)&(m.max(2)==0)
result['cheek_rgb']=[np.median(v[cheek],axis=0).tolist() for v in (old,rgb)]
assert result['cheek_rgb'][0]==result['cheek_rgb'][1]
raw_y=np.asarray(Image.fromarray(raw('head','base_color')).resize((1024,)*2))@LUMA
for name,area in [('tuft',(u<10)&(z>1458)&(z<1468)),
                  ('moustache',(u<28)&(z>1479)&(z<1484)),
                  ('under_nose',(u<16)&(z>=1484)&(z<1496))]:
    a=area&valid&(y<-85)&(raw_y<62)
    covered=m[a,2]
    result[name]=dict(texels=len(covered),median=float(np.median(covered)),opaque_fraction=float((covered>=245).mean()))
    assert np.median(covered)==255 and (covered>=245).mean()>.98
core=k&(m[:,:,2]>245)
hair=valid&(kind=='Hair')&(u<47)&(y<-25)&(z>1606)&(z<1645)
def colour(area,look):
    return np.median(255*apply(rgb[area]/255,m[area]/255,ramps['m352_'+look]),axis=0)
result['aa_ratio']=float((colour(core,'aa')@LUMA)/(colour(hair,'aa')@LUMA))
assert 1.42<result['aa_ratio']<1.58
for name,area,look in [('bb_brow',core,'bb'),('cc_brow',core,'cc'),
                       ('bb_beard',valid&(kind=='Beard')&(m[:,:,2]>235),'bb')]:
    c=colour(area,look)
    h,s,_=colorsys.rgb_to_hsv(*c)
    result[name]=dict(rgb=c.round(2).tolist(),hue=h*360,saturation=s)
    if look=='cc':assert c[0]>=c[1]>=c[2] and s<.075
    elif name=='bb_brow':assert 32<=h*360<=40
    else:assert 38<=h*360<=44 and s<.40

# At the sideburn the beard alpha is applied last. Normalise both dye weights
# to one to get the dyed endpoint irrespective of their relative contribution.
def check_edges(rgb,m,coverage):
    edges=coverage&(m.max(2)>0)&(m.max(2)<255)
    a=m[edges]/255
    full=a.copy()
    full[:,1]=1
    full[:,2]/=a[:,1]*(1-a[:,2])+a[:,2]
    base=rgb[edges]/255
    def saturation(c):return 1-c.min(1)/c.max(1)
    def lum(c):return srgb_to_linear(c)@LUMA
    assert (base[:,0]>=base[:,1]).all() and (base[:,1]>=base[:,2]).all()
    for look in looks:
        mixed=apply(base,a,ramps[look])
        endpoint=apply(base,full,ramps[look])
        assert np.all(lum(mixed)<=np.maximum(lum(base),lum(endpoint))+1e-8)
        assert np.all(saturation(mixed)>=np.minimum(saturation(base),saturation(endpoint))-1e-8)
    return len(a)
result['edge_texels_per_look']=[check_edges(rgb,m,valid)]
for level in [1,2,3]:
    def read(name):
        return np.array(Image.open(work/f's4/balanced/lod{level}_p1_{name}.png'))
    result['edge_texels_per_look'].append(check_edges(read('basecolor'),read('mask'),True))
result['looks']=len(looks)
print(result)
(folder/'s4/face.json').write_text(json.dumps(result,indent=2))
