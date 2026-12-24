from geo import *
import sys
from anim import *
d=np.load(P/f'work/{sys.argv[1]}.npz'); c=sys.argv[2]; X=r.skin(d[c+'|R'],d[c+'|p'])
for n in dict.fromkeys(PT):
    z=X[:,PT==n,2]; 
    if z.min()<-.001: print(n,'lowest mm per 4th frame',(1000*z.min(1))[::4].round().astype(int).tolist(),'end',round(1000*z[-1].min()))
