"""Local pigment on the separate attachment. Grain follows the shaft in its own coordinates."""
from texels import P,sample
from portrait import grit
from tailoring import gold
from PIL import Image
import numpy as np,sys
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill
w=P/'work'
uv=gutter_fill.uv_triangles(w/'staff.glb')
a=np.load(w/'staff_uv.npz')
assert np.max(abs(a['uv']-np.abs(uv-[0,1])))<1e-6
face,xyz,inside=sample('staff',1024)
wood=(a['tags']=='Wood')[face]
x,y,z=xyz.reshape(-1,3).T
d=np.abs(z[:,None]-np.array([-1051,-315,-302,294,337,351,374,388,406,419],dtype='f')).min(1)
color,height=gold(x,y,z,np.exp(-(d/2.1)**2),np.exp(-((d-4)/2.3)**2))
color=color.reshape(1024,1024,3)
x,y,z=xyz[wood].T
line=grit(x,y,z*.043,.76)+.63*grit(x,y,z*.035,1.52)
age=grit(x,y,z*.14,.25)
tone=1+.135*line+.09*age+.04*np.sin(x*2.7+.018*z+age)
color[wood]=tone[:,None]*[120,71,39]
height=height.reshape(1024,1024)
height[wood]=.086*(tone-1)
dy,dx=np.gradient(height)
n=np.stack([-dx,dy,np.ones_like(dy)],axis=2)
n=127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True)
orm=np.where(wood[...,None],[77,179,0],[255,101,219])
covered=gutter_fill.coverage(uv,1024,1024)
tex=P/'textures'
Image.fromarray(np.uint8(np.where(wood,10,9)*covered)).save(tex/'cle_staff_material_classes.png')
for key,data in [('basecolor',color),('normal',n),('orm',orm)]:
    filled=gutter_fill.pad(np.uint8(np.clip(data+.5,0,255)),covered)
    assert np.array_equal(filled,gutter_fill.pad(filled,covered))
    Image.fromarray(filled).save(tex/f'cle_staff_{key}.png')
print('Wood and gold',color[wood&inside].mean(0),color[~wood&inside].mean(0))
