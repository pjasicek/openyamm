import numpy as np,sys
sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus/scripts')
d=np.load(sys.argv[1]);bn=[str(x) for x in d['bn']]
for b in ('head','neck01','neck02','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','spine01','spine02','spine03','spine04','spine05','upperleg01.L','lowerleg01.L','foot.L','toe2-1.L','breast.L'): i=bn.index(b); print(b,d['head'][i].round(3),d['tail'][i].round(3))
co=d['co'][d['g_body']]
W=d['W'][d['g_body']]
arm=W[:,[i for i,n in enumerate(bn) if any(k in n for k in('upperarm','lowerarm','wrist','finger','metac','shoulder'))]].sum(1)
for z in np.arange(.1,1.7,.05):
    m=(abs(co[:,2]-z)<.012)&(arm<.3); q=co[m]; print(round(z,2),'hw',q[:,0].max().round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3))
