"""Eye core brightness at matching game cameras, from the centre ghoul."""
from common import *
from PIL import Image

with (OUT/'eyes.tsv').open('w') as stream:
    print('light round max_y mean_top_12_y orange_pixels',file=stream)
    for lighting in ['day','dungeon']:
        for folder in ['stopB','stopB2']:
            src=OUT.parent/folder/'game'/lighting/'01-close.png'
            row=420 if lighting=='day' else 375
            im=np.asarray(Image.open(src).convert('RGB'),dtype=float)[row-10:row+10,768:832]
            luma=(im@[.299,.587,.114]).ravel()
            hot=(im[:,:,0]>150)&(im[:,:,1]>75)&(im[:,:,1]>1.45*im[:,:,2])
            assert hot.sum()>10
            y=np.sort(luma[hot.ravel()])
            print(lighting,folder,round(y[-1],2),round(y[-12:].mean(),2),hot.sum(),file=stream)
