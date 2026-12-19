"""Show the moving hand at the face in the actual runtime rig."""
from sheets4 import *
items=[]
for j in [60,70,80,93,105,117,129,148]:
    center=(read_clip('Fidget')['p'][j,index('Head')]+[-45,0,9])*scale4
    im=render3(posed('Fidget',j),-37,(349,416),516,center,ss=2)
    items.append((im,f'Fidget    {j/60:.2f} s'))
panel('stroke',items,4)
