from geo import *
m=Mesh.load(P/'work/low.npz')
for n in ('Tail.R','Tail.L','ScarfTail.L','Hair','Sash','Belt','Buckle','Knot'):
    v=m.p[n][0]; print(n,v.min(0).round(3),v.max(0).round(3))
    if 'Tail' in n:
        for z in np.linspace(v[:,2].max(),v[:,2].min(),6): q=v[np.abs(v[:,2]-z)<.03]; print('  ',round(z,3),q.mean(0).round(3))
import skel; J,JT=skel.body(); print([x[0] for x in JT],len(JT))
