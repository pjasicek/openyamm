import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra/scripts')
from play import *
for r in ('Standing','Fidget','Attack','Hit','Walk2','Jog','Death','Dead'):
    M=matrices(r); z=np.array([[scene(m)[:len(v)][lab==b+'_Boot'][:,2].min() for b in 'RL'] for m in M]); print(r,'lowest R/L',z.min(0).round(1),'frames',z.argmin(0),'both off the floor by', z.min(1).max().round(1))
