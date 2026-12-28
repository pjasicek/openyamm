"""work/skin.npz without MakeHuman's own teeth and tongue -> work/skinn.npz (for pictures beside parts.npz)"""
from geo import *
m = Mesh.load(P / 'work/skin.npz'); m.p = {k: q for k, q in m.p.items() if not k.startswith(('Teeth', 'Tongue'))}; m.save(P / 'work/skinn.npz')
