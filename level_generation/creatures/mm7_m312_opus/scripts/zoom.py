import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/scripts')
from mot import *
from rast import gview, sheet
import math
d=np.load(P/'work/clips.npz'); o=[]
for a in sys.argv[2:]:
    c,fr,az,el,cx,cz,S_=a.split('/'); x=skin(d[c+'|R'][[int(fr)]],d[c+'|p'][[int(fr)]])[0]; az,el=float(az),float(el)
    a_,e_=map(math.radians,(az,el)); D_=np.array([math.sin(a_)*math.cos(e_),math.cos(a_)*math.cos(e_),-math.sin(e_)]) 
    D_=np.array([-math.sin(a_)*math.cos(e_),math.cos(a_)*math.cos(e_),-math.sin(e_)])
    o.append(gview(x,F_,g['col'],az,el,(float(cx),0,float(cz)),float(S_),600))
sheet(o,4,sys.argv[1])
