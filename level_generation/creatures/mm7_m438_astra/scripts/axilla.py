"""Inspect the skin on the raised arm at the lead's camera angle using the actual GLB."""
from view import *
import view

def shoulder(i,size):
    center=point('Attack','B_L_UpperArm',i)+[0,0,-.045]
    return render(pose('Attack',i),45,0,center,.36,size,aa=2)
def sequence():
    im=Image.new('RGB',(1260,1350),bg)
    for k,i in enumerate(range(8,17)):
        x=k%3*420;y=k//3*450
        im.paste(shoulder(i,420),(x,y+30))
        draw(im,x+8,y+5,f'Attack   {i:02}     +45°',16,gold)
    im.save(D/'armpit.jpg',quality=96,subsampling=0)
def pair():
    im=Image.new('RGB',(1200,636),bg)
    im.paste(shoulder(12,600),(600,36))
    view.g=G('',W/'s4/before/mm7_m438.glb')
    for old,new in zip(view.g.j['meshes'][0]['primitives'],g.j['meshes'][0]['primitives']):
        assert np.array_equal(view.g.acc(old['attributes']['TEXCOORD_0']),g.acc(new['attributes']['TEXCOORD_0']))
    im.paste(shoulder(12,600),(0,36))
    for j,key in enumerate(['B','B2']):
        draw(im,j*600+8,7,'STOP '+key+'     /     Attack 12     /     +45°',17,gold)
    im.save(D/'armpit_pair.jpg',quality=96,subsampling=0)

if __name__=='__main__':
    assert textured and level==0
    pair() if '--compare' in sys.argv else sequence()
