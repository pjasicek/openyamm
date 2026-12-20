"""Adapt the native colour ratios to the measured linear brightness of Meshy's new AA paint."""
from paint_view import *

def srgb(a):
    return 255*np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)

def stops(native,k,i):
    # Middle grey input and slope from the Standing proofs. Keep light lining folds above the toe.
    lo,hi,mid,slope=[(.006,.156,.057,1.31),(.028,.65,.37,1.08),(.005,.235,.064,1.13),(.006,.74,.042,1.3)][k]
    brightness=[[89,77,102],[199,191,221],[125,214,110,205,132,215],[52,50,53]][k]
    brightness=brightness[i if k==2 else i%3]
    x=np.linspace(lo,hi,16)
    y=brightness+slope*(srgb(x)-srgb(mid))
    if k==3:y+=np.clip((x-.20)*65,0,40)
    paint=srgb(np.array(native['colors']))
    pigment=paint/np.maximum(paint.max(1,keepdims=True),1)
    # Centre the native midtones over the painted midtone. Retain the hue changes up into the lights.
    u=np.interp(x,[lo,mid,hi],[0,9,15])
    pigment=np.stack([np.interp(u,np.arange(16),c) for c in pigment.T],1)
    # Warm the auburn and chestnut midtones and pull the reds away from orange.
    if k==2 and i in (0,2,4):pigment[:,2]*=.84
    if k==0 and i%3==2:pigment[:,1]*=.90
    saturation=[[.60,.57,.71],[.175,.155,.31],[.38,.39,.316,.40,.38,.39],[.57,.54,.66]][k]
    saturation=saturation[i if k==2 else i%3]
    sat=saturation+.28*((1-pigment.min(1))-(1-pigment[4:8].min(1)).mean())
    if k==3:sat*=np.clip((.46-x)/.30,0,1)
    tone=1-(1-pigment)*sat[:,None]/np.maximum(.05,1-pigment.min(1,keepdims=True))
    rgb=tone*np.maximum(y,5)[:,None]/(tone@LUMA)[:,None]
    return dict(range=[lo,hi],colors=srgb_to_linear(np.clip(rgb/255,0,1)).round(7).tolist())

def fit():
    data=json.loads((temp/'native_ramps.json').read_text())
    for mat in data['materials']:
        for i,look in enumerate(data['variants']):
            mat['ramps'][look]=[stops(r,k,i) for k,r in enumerate(mat['ramps'][look])]
    (tex/'m372_ramps.json').write_text(json.dumps(data,indent=2)+'\n')
    return data

def maps(kind):
    return {p:np.asarray(Image.open(tex/f'm372_{p}_{kind}.png')) for p in parts}

def tint(base,weights,ramps):
    rgb=srgb_to_linear(base/255)
    lum=rgb@LUMA
    final=rgb.copy()
    for channel,ramp in enumerate(ramps):
        weight=weights[...,channel]/255.
        m=weight>0
        if not m.any():continue
        axis=np.linspace(*ramp['range'],16)
        mapped=np.stack([np.interp(lum[m],axis,c) for c in np.array(ramp['colors']).T],1)
        final[m]+=(mapped-rgb[m])*weight[m,None]
    return byte(srgb(final))

def areas(v):
    x,y,z=v.xyz.T
    t=v.tag
    return {'gown':(t=='Bodice')&(abs(x)<65)&(z<1310)&(z>1150),
            'skirt':(t=='Skirt')&(abs(x)<85)&(z<1030)&(z>880),
            'veil':(t=='Veil')&(abs(x)<50)&(z<1435)&(z>1365),
            'cheek':(t=='Face')&(x<-16)&(x>-44)&(z>1544)&(z<1568),
            'hair':(t=='Hair')&(abs(x)<35)&(z>1620)&(z<1660)}

def predict(v,img):
    rgb=np.asarray(img)[v.y,v.x]
    result={}
    for k,m in areas(v).items():
        assert m.sum()>100
        average=rgb[m].mean(0)
        result[k]=[round(float(average@LUMA),2),round(float(1-average.min()/average.max()),4)]
    return result

def cloth(view,img):
    from scipy.ndimage import gaussian_filter,binary_erosion
    # Pixel footprint around a 60–70 px head. Omit boundary texels from the weave measurement.
    light=np.asarray(img.resize((280,580),Image.Resampling.LANCZOS))@LUMA
    low=gaussian_filter(np.asarray(img)@LUMA,8)
    result={}
    for k,region in list(areas(view).items())[:2]:
        y,x=view.y[region]//3,view.x[region]//3
        inside=np.zeros(light.shape,bool)
        inside[y,x]=True
        y,x=np.nonzero(binary_erosion(inside))
        near=(light[y+1,x]+light[y-1,x]+light[y,x-1]+light[y,x+1])/4
        grain=np.abs(light[y,x]-near).mean()/light[y,x].mean()
        mask=np.zeros(low.shape,bool)
        mask[view.y,view.x]=view.tag==('Skirt' if k=='skirt' else 'Bodice')
        folds=low[binary_erosion(mask,iterations=14)]
        span=np.percentile(folds,[1,99])/np.median(folds)
        assert .70<=span[0] and span[1]<=1.2,(k,span)
        result[k]=dict(grain_pct=round(float(grain*100),2),folds=span.round(3).tolist())
    return result

def targets(name='before'):
    lines=(out/f'inputs/luma_{name}.txt').read_text().splitlines()[1:]
    result={}
    for line in lines:
        k,*numbers=line.replace('/',' ').split()
        result[k]=np.array(numbers,float).reshape(5,3)
    return result

def check(results):
    ref=targets()
    assert set(results)==set(ref)
    for k,values in results.items():
        for (area,(y,sat)),(old,lower,grain) in zip(values.items(),ref[k]):
            valid=120<=y<=140 if area=='cheek' else (.88*old<=y<=old*1.12)
            if area=='veil':valid&=y>=old
            assert valid and sat>=lower,(k,area,y,sat,old,lower)

if __name__=='__main__':
    data=fit()
    base=maps('base_color')
    mask=maps('region_mask')
    v=full_view()
    measured=targets('candidate')
    results={}
    fabric={}
    for look in data['variants']:
        colors={}
        for mat in data['materials']:
            p=mat['base']
            colors[p]=tint(base[p],mask[p],mat['ramps'][look])
            np.save(temp/f'{look}_{p}.npy',colors[p])
            if look=='m372_aa':Image.fromarray(colors[p]).save(temp/f'{look}_{p}.png')
        image=v.render(colors)
        fabric[look[-2:]]=cloth(v,image)
        values=predict(v,image)
        # This camera gave 138.29 for the first candidate in every look. Anchor its gain to the game.
        cheek=values['cheek']
        cheek[0]=round(measured[look[-2:]][3,0]*cheek[0]/138.29,2)
        results[look[-2:]]=values
        print(look,values,flush=True)
    (plates/'prediction.json').write_text(json.dumps(results,indent=2)+'\n')
    (plates/'cloth.json').write_text(json.dumps(fabric,indent=2)+'\n')
    check(results)
