"""Textured (workbench, studio light) views of a GLB: -- <glb relative to the project> <prefix>.
Writes review/<prefix>_{front,quarter,side,back,gun,leg,face}.png. The glb is in rest pose (glTF +Y up)."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, a[0]))
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    o.name = C.MESH if o is meshes[0] else o.name
sc = bpy.context.scene
V = {'front': ((0, -5, 0.75), (0, 0, 0.75), 2.0), 'quarter': ((-3.0, -3.6, 2.0), (0, 0, 0.6), 2.2),
     'side': ((-5, 0, 0.7), (0, 0, 0.7), 2.0), 'back': ((0, 5, 0.75), (0, 0, 0.75), 2.0),
     'gun': ((-2.2, -2.8, 1.3), (-0.52, -0.55, 0.79), 0.75), 'leg': ((-1.6, -3.2, 0.8), (-0.5, -0.3, 0.35), 1.0),
     'face': ((-0.6, -3.0, 1.2), (0, -0.1, 1.0), 0.75)}
for name, (loc, tgt, s) in V.items():
    C.render(loc, tgt, s, os.path.join(HERE, 'review', f'{a[1]}_{name}.png'), res=(700, 700), floor=False,
             textured=True, extra=[o.name for o in meshes])
    if name == 'front':
        pass
print('PAINT_VIEWS', a[1])
