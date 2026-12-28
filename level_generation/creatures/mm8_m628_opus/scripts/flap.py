"""Death: angle of each front strip of the coat (belt to hem) against the thigh of its side (0 = lies along it towards the knee) and its height angle in the world, by frame; cloth in the breeches (cut edges)"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('flap.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
d=np.load(P/'work/fin_Death.npz'); R,p=d['R'],d['p']; q=skin(R,p,d['s'])
for n,s in (('SkirtFL','L'),('SkirtFR','R')):
    i=np.nonzero(W[:,IX[n]]>.5)[0]; i=i[V[i,2]<.95]; h=q[:,i].mean(1)-p[:,IX[n]]; h/=np.linalg.norm(h,axis=1,keepdims=True); t=p[:,IX[f'B_{s}_Calf']]-p[:,IX[f'B_{s}_Thigh']]; t/=np.linalg.norm(t,axis=1,keepdims=True); print(n,'to thigh',np.degrees(np.arccos((h*t).sum(1))).round().astype(int).tolist()[:26],'\n        up',np.degrees(np.arcsin(h[:,2])).round().astype(int).tolist()[:26])
print('cuts coat/breeches edge mm',[round(cross(q[f],fs('Breeches'),fs('Coat.skirt'))[0]) for f in range(0,43,2)])
