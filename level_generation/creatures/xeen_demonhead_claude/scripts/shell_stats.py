"""Boundary loops of the face shell (parts 0, 10) in work/<blend>: count, edge count and centre per loop."""
import bpy, os, sys, bmesh
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', a[0]))
me = bpy.data.objects['Head'].data
bm = bmesh.new(); bm.from_mesh(me); pl = bm.faces.layers.int.get('part')
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[pl] not in (0, 10)], context='FACES')
bnd = [e for e in bm.edges if e.is_boundary]
nonman = [e for e in bm.edges if len(e.link_faces) > 2]
seen = set(); loops = []
for e in bnd:
    if e.index in seen: continue
    stack = [e]; seen.add(e.index); L = []
    while stack:
        x = stack.pop(); L.append(x)
        for v in x.verts:
            for y in v.link_edges:
                if y.is_boundary and y.index not in seen:
                    seen.add(y.index); stack.append(y)
    c = sum((v.co for x in L for v in x.verts), __import__('mathutils').Vector()) / (2 * len(L))
    loops.append((len(L), tuple(round(t, 3) for t in c)))
fins = sum(1 for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= 2)
print('SHELL boundary edges', len(bnd), 'nonmanifold', len(nonman), 'fins', fins)
for L in sorted(loops, reverse=True)[:30]:
    print('LOOP', L)
