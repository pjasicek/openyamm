import sys; sys.argv=['x']; exec(open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/scripts/bands.py').read().split("m = Fin(A_")[0].replace("Path(__file__)","Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/scripts/bands.py')"))
for a in ('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/work/tmp/before_panel2',None):
    m=Fin(a); r=m.rest; L=m.fs('Lining.breeches'); C=m.fs('Lining.coat'); new=C[-21:] if a is None else C[:0]; C=C[:-21] if a is None else C; C=C[r[C].mean(1)[:,2]<1.32]; coat=m.fs('Coat'); out=coat[((np.cross(r[coat[:,1]]-r[coat[:,0]],r[coat[:,2]]-r[coat[:,0]])*(r[coat].mean(1)-[0,.03,0])*[1,1,0]).sum(1))>0]
    for c in ('Run','Attack','Death','Standing'):
        g=range(0,m.length(c)+1,2); w=lambda x,y:max((round(float(cross(m.pose(c,f)[0],x,y)[0]),1),f) for f in g) if len(x) else None
        print('before' if a else 'now',c,'hem lining/cloth',w(L,m.fs('Breeches.L')),'coat lining/coat',w(C,coat),'floor/outer coat',w(new,out),'floor/belt',w(new,m.fs('Belt.band')))
