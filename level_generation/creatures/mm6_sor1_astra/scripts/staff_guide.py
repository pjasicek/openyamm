"""Audit the local staff layout through the same static GLB path as the body."""
import paint_inputs as painter
from inputs import *
a=np.load(work/'staff_uv.npz')
painter.V=a['positions'].reshape(-1,3)
painter.T=np.arange(len(painter.V)).reshape(-1,3)
painter.tag=a['tags']
painter.N=a['normals']
painter.colors.update(Staff='9e5e2a',Cap='174597',Claw='be8c32',Wrap='82441d')
uv=a['uv']*[1,-1]+[0,1]
painter.glb('staff',np.arange(len(uv)),uv,painter.guide('staff',uv,a['tags'],512))
