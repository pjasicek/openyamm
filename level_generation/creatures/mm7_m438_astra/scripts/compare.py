"""Paired crops using the same camera for the exported S1 and S2 poses."""
from view import *
im=Image.new('RGB',(3*548,2*560),bg)
path=W/'s1crop.png'
mesh=pose('Standing',0)
for i,(az,center,span) in enumerate([(0,(0,-.04,1.614),.315),(0,(0,0,1.255),.61),(-56,(-.11,0,1.201),.44)]):
    if i==0:center=point('Standing','B_Head',0)+[0,-.038,.064]
    img=render(mesh,az,0,center,span,534,548,aa=2,mask=None if i<2 else np.isin(parts,['Torso','Ribs','Lesions','Rope','Seat']))
    im.paste(img,(548*i,26))
if 'before' in sys.argv:
    assert not path.exists()
    im.crop((0,0,im.width,560)).save(path)
else:
    im.paste(im.crop((0,0,im.width,560)),(0,560))
    im.paste(Image.open(path),(0,0))
    for j in range(2):
        for i,k in enumerate(['Head','Trunk','Flank  /  stump hidden']):
            draw(im,548*i+10,j*560+5,f'S{j+1}     {k}',16,gold)
    im.save(D/'before_after.png')
