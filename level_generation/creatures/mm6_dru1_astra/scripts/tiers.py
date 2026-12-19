"""Sample corresponding pixels in 5 native standing views. Use one ramp for the entire wool assembly."""
from studio import *
native=P.parent/'mm6_dru1/native_variants'
names=['dru1_a','dru1_b','dru1_c']
ids=[722,723,194]
before=json.loads((folder/'installed.json').read_text())
data=[(entry['Y'],entry['measured']) for name,entry in before.items() if name.startswith(('hood','cloak')) and entry['measured']]
a,b=np.array(data).T
# Fit a single exposure to the five prior measurements of this material.
factor=float(a@b/(a@a))
if __name__=='__main__':
    samples=[]
    for j in range(5):
        rgb=np.stack([np.asarray(Image.open(native/f'dru1sta{j}_{i}.png').convert('RGBA')) for i in ids],2)
        pick=(rgb[:,:,0,3]>127)&(rgb[:,:,0,1]>rgb[:,:,0,0])&(rgb[:,:,1,0]>rgb[:,:,1,1])&(rgb[:,:,2,2]>rgb[:,:,2,0])
        samples.append(rgb[pick,:,:3])
    palettes=np.concatenate(samples)
    print('matched',len(palettes),'wool factor',factor)
    assert len(palettes)>10000
    np.save(w/'palette_samples.npy',palettes)
    ramps={}
    # Input luma is linear. Output pin colours come directly from paired sprite RGBs.
    domain=np.linspace(.019,.171,16)
    mid=linear(np.array([20,110,64])/255)@rv.LUMA
    for name,palette,anchor in zip(names,palettes.transpose(1,0,2),[75,61,48]):
        c,n=np.unique(palette,axis=0,return_counts=True)
        light=c@rv.LUMA
        target=anchor/factor*(domain/mid)**.47
        weight=np.exp(-.5*((target[:,None]-light)/16)**2)*n
        stops=weight@c/weight.sum(1,keepdims=True)
        stops*=target[:,None]/(stops@rv.LUMA)[:,None]
        # Match the saturation of the in-game cloth and retain hue from the native palette.
        stops=stops*.82+target[:,None]*.18
        colors=linear(stops/255)
        assert np.all(np.diff(colors@rv.LUMA)>0)
        ramps[name]=[dict(range=domain[[0,-1]].tolist(),colors=colors.round(7).tolist())]
    config=dict(variants=names,materials=[dict(base=names[0],prefix='dru1',mask='dru1_region_mask.png',ramps=ramps)],
                palette_ids=ids,channels=['hood, cloak, rim and lining'],source_frames=5)
    (tex/'dru1_ramps.json').write_text(json.dumps(config,indent=2))
    print('rgb',np.round([srgb(np.array(ramps[n][0]['colors'][7]))*255 for n in names],1))
