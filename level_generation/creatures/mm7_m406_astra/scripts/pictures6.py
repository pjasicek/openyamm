"""Camera-locked shoulder comparisons using skinned normals and Stage 4c texture ramps."""
from shoulder6 import *
from plates5 import setup,texture,titled,sheet
from PIL import Image
world=np.load(D/'palettes.npz')['world']
for k in [24,33,45,51,57,66]:
    sh=world[frames.index(('Attack',k)),model.joints,:3,3]@C.T*1000
    side='L' if k==33 else 'R'
    center=.65*sh[ix(side+' UpperArm')]+.15*sh[ix(side+' Forearm')]+.20*sh[ix('Spine3')]
    rows={'a':[],'b':[]}
    for path in (base,candidate):
        setup(path,True,('Attack',k/60))
        for tier in rows:
            rows[tier].append(texture((-8,600,464,center,625,40),tier))
    for tier,images in rows.items():
        for scale in [1,2]:
            cells=[]
            for im,name in zip(images,['Installed 5b','Stage 6']):
                if scale==2:im=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
                cells.append(titled(im,f'{name}    /    {tier.upper()}    /    Attack {k/60:.2f} s    /    {scale}×'))
            sheet(cells,2).save(out/f'{tier}_{k:02}_{scale}x.png')

# The final Death pose and the entire Dead clip share one surface, including the sword.
from reels import view
from fit import F
def fallen(role):
    return np.concatenate([np.load(D/f'{role}_actual.npy'),np.load(W/f'{role}_prop.npy')],axis=1)
pose=fallen('Death')[-1]
assert np.max(abs(fallen('Dead')-pose))<.01
body=np.vstack([tri,F+len(v)])
for distance in (3,4,5):
    cells=[]
    h=distance*1000
    for yaw in range(0,360,40):
        im=view(pose,body,yaw,380,272,(0,120,170),1850,np.hypot(1330,h),np.degrees(np.arctan2(1330,h)),aa=2)
        cells.append(titled(im,f'Death / Dead    {distance} m    {yaw}°'))
    sheet(cells,3).save(out/f'fallen_{distance}m.png')
