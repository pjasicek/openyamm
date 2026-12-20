from reels import *
old=np.load(W/'s2/surface.npz')
v=actual('Attack')
before=np.concatenate([np.load(W/f's2/Attack_{part}.npy') for part in ('actual','prop')],axis=1)
assert np.array_equal(old['tri'][old['tri'].min(1)>2300],T[T.min(1)>2300])
stills()
strip('Attack',Model(Glb(W/'before_install/mm7_m406.glb')))
frames=[]
for angle in (0,90):
    for seq,label0 in [(before,'Before'),(v,'After')]:
        for i in [24,36,42,45,49]:
            faces=np.vstack((old['tri'],F+len(V))) if seq is before else tri
            img=view(seq[i],faces,angle,332,340,(0,-390,1230),2920,tint=True,aa=2)
            frames.append(caption(img,f'{label0}    {i/60:.3f} s'))
sheet(frames,5).save(out/'cut.png')
count=video('Attack')
(film/'counts.txt').write_text(f'Attack {count}\n')
