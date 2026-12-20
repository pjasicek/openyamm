"""Fixed cameras on the two actual exports, under identical offline lighting."""
from sheets4 import Glb,W,Image,final,shot,sheet


versions=[('Stage 5',Glb(W/'original_s5/mm7_m322.glb')),('Stage 6',final)]
ref=Image.open(W/'upper_lip_reference.png')
views=[('User screenshot',ref)]
for label,g in versions:
    views.append((label+'    /    front',shot(0,0,[0,-25,1594],1.81,*ref.size,g=g)))
sheet('s6/comparison',3,views)

views=[]
for angle in (0,-32,32):
    for label,g in versions:
        views.append((f'{label}    /    {angle}°',shot(0,angle,[0,-82,1569],5.7,536,300,g=g)))
sheet('s6/detail',2,views)
