import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus/scripts')
from motion import *
for nm,T in (('t_walk',1.1),('G_walk',1.1),('e_walk',1.1),('t_run',.8),('G_run',.75),('o_run',.667)):
    c=load(nm); n=round(T*30)+1; R,root=sample(c,np.linspace(0,c['t'][-1],n)); p=fk(R,root); print(nm,'dur %.2f'%c['t'][-1],'K',round(c['K'],3),'root travel',(root[-1]-root[0]).round(3))
    for s in 'LR':
        sel=isp('Foot.'+s); v=skin(R,p,sel); lo=v[...,2].min(1); t=p[:,ix[f'B_{s}_Toe0']]-root*[1,1,0]; vy=np.gradient(t[:,1])*30*1000
        print(s,'low mm',(1000*(lo-lo.min())).round().astype(int).tolist()); print('  toe y cm',(100*t[:,1]).round().astype(int).tolist()); print('  x cm',(100*t[:,0]).round().astype(int).tolist())
    print(' pelvis z', (100*root[:,2]).round(1).tolist())
