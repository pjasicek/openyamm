"""Paired native colour levels close to the inward boundaries, with the original background."""
from boards import *
heights=[432,228,124]
widths=[998,514,256]
im=board(2010,sum(2*h+36 for h in heights),'440    /    Incoming levels in Ravenshore',
    'Installed first, Astra second    ·    forced neighbours    ·    1600 × 900 capture, 1:1 crops    ·    all three tiers')
y=72
for i,(px,w,h) in enumerate(zip([550,220,88],widths,heights)):
    text(im,9,y+6,f'LOD{i} and LOD{i+1}     ·     target {px} px     ·     approx. {2.3702*(450*np.sqrt(3)/px+.5):.2f} m',18,sand)
    if i:text(im,1090,y+6,'Detail    /    '+('1.5×' if i==1 else '2×'),18,sand)
    y+=36
    for j,prefix in enumerate(['old_','']):
        for k in (0,1):
            folder=OUT/'game'/f'{prefix}level{i+k}'
            pic,=folder.glob(f'*-bound_{px}.png')
            frame=Image.open(pic).convert('RGB')
            assert frame.size==(1600,900)
            crop=frame.crop((800-w//2,450-h//2,800+w//2,450+h//2))
            tile(im,crop,6+k*(w+4),y+j*h)
            if i==1:
                tile(im,crop.crop((112,39,402,189)).resize((435,225),Image.Resampling.NEAREST),1090+k*447,y+j*h)
            if i==2:
                tile(im,crop.crop((33,31,223,93)).resize((380,124),Image.Resampling.NEAREST),1090+k*447,y+j*h)
    y+=h*2
save(im,'game_switches')
