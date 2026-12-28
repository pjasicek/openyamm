"""Render the embedded candidate with the same lens and lighting used for STOP B2."""
import pose
from boards import P, motion, verts, tile, cap, pic
assert pose.final
pose.B=P/'review/stopB3'
x=motion('Standing')[1](0)
head=x[verts=='Skull'].mean(0)
angles=(0,-45,45,-90,90,180)
tile([[cap(pic(x,a,0,head,.43,474,persp=1,tier=k),f'{111+k}    1 m    {a}°') for a in angles]
      for k in range(3)],'head_1m')
