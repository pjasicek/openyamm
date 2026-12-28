from check import *
from texture import render,file
t,p=g.world('Standing')
x=skin(p,0)
board('portrait',[(render(x,a,3,[0,1.56,.036],.426,462,1.,2,0,0),str(a)) for a in (0,-44,-90)],3)
board('trial',[(render(file.verts(l,file.pose(file.frame('Standing',0))[0]),0,0,[0,.86,0],1.90,600,ss=2,level=l).crop((137,0,463,600)),str(l)) for l in range(4)],4)
