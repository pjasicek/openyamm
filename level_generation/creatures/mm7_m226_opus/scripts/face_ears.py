"""The skull without its ears, for the hair: the ears are what sticks out sideways past a smooth head."""
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def skull(body, EZ):
    me = body.data; co = np.array([v.co[:] for v in me.vertices]); gi = [g.index for g in body.vertex_groups if 'ear' in g.name.lower() and 'heart' not in g.name.lower() and 'fore' not in g.name.lower()]; E = np.zeros(len(co))
    for v in me.vertices: E[v.index] = max([g.weight for g in v.groups if g.group in gi] or [0])
    if E.max() == 0:                                       # no ear groups on the rig: by position
        near = (np.abs(co[:, 0]) > .068) & (co[:, 2] > EZ - .06) & (co[:, 2] < EZ + .035) & (co[:, 1] > -.075) & (co[:, 1] < .03); E[near] = 1
    fs = [tuple(p.vertices) for p in me.polygons if max(E[list(p.vertices)]) < .85 and co[list(p.vertices)][:, 2].mean() > EZ - .30 and abs(co[list(p.vertices)][:, 0].mean()) < .30]
    hd = co[(co[:, 2] > EZ + .03) & (E < .1) & (np.abs(co[:, 0]) < .12)]; hv = co[(E < .1) & (co[:, 2] > EZ - .045) & (np.abs(co[:, 0]) < .082)]
    bm = bmesh.new(); [bm.verts.new(x) for x in hv]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[x for x in set(r['geom_interior']) | set(r['geom_unused']) if isinstance(x, bmesh.types.BMVert)], context='VERTS'); bm.normal_update(); HU = BVHTree.FromBMesh(bm); bm.free()
    print('ears: vertices', int((E > .5).sum()), 'groups', len(gi)); return BVHTree.FromPolygons(co.tolist(), fs), HU, (hd[:, 1].min() + hd[:, 1].max()) / 2, hd
