"""Bow (limbs, wheels, claws, spares) against the left leg, mm of the nearest points, frames 1-8 (kneebow.py <clip>); negative = a bow point inside the closed leg part"""
import sys; C_=sys.argv[1]; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('kneebow.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
from scipy.spatial import cKDTree as KD
d=np.load(P/f'work/fin_{C_}.npz'); q=skin(d['R'],d['p'],d['s']); den=lambda v,f: np.concatenate([v[f].reshape(-1,3)]+[(v[f][:,i]*(1-t)+v[f][:,j]*t) for i,j in ((0,1),(1,2),(2,0)) for t in (.2,.4,.6,.8)]+[v[f].mean(1)])
bow=fs('Bow.Limb','Bow.Wheel','Bow.Claw','Bow.Dish','Bow.Shoe','Bow.Axle','Bow.Spare'); leg=fs('Breeches.L','Bone.tibia.L','Bone.fibula.L','Bone.patella.L','Bone.femur.L'); o=[]
for f in range(len(q)):
    c=cross(q[f],bow,leg); o.append(-round(c[0]) if c[0] else round(KD(den(q[f],leg)).query(den(q[f],bow))[0].min()*1000))
print(C_,'bow to left leg mm (minus: cut)',o)
