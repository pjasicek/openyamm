"""The game mesh for Blender's Python, which has no scipy: work/claude/frozen.npz."""
from shape import *
np.savez(W/'frozen.npz',verts=verts,tri=tri,skin=skin,labels=A(labels).astype('U12'),names=A(names),materials=A(materials),nbody=len(f),nskin=NSKIN); print('frozen',len(tri))
