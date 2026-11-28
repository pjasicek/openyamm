"""Clay renders of a GLB (all meshes): render_glb.py <glb> <out prefix> [w h] [views comma]"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import args, out, reset, import_glb, mesh_objects, clay_render
a = args()
reset()
import_glb(a[0])
res = (int(a[2]), int(a[3])) if len(a) > 3 else (1000, 1500)
views = a[4].split(',') if len(a) > 4 else ('front', 'side', 'tq', 'back')
clay_render(a[1], mesh_objects(), views=views, res=res)
out('rendered', a[1])
