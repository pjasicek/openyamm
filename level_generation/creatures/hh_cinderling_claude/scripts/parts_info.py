import bpy, sys, os, numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--') + 1]))
b = bpy.data.objects['Body']; me = b.data
co = np.array([v.co[:] for v in me.vertices]); lab = np.zeros(len(co), int); me.attributes['part'].data.foreach_get('value', lab)
for r in range(lab.max() + 1):
    c = co[lab == r]; m = c.mean(0); U, S, Vt = np.linalg.svd(c - m, full_matrices=False)
    ext = (c - m) @ Vt[0]
    p0, p1 = m + Vt[0] * ext.min(), m + Vt[0] * ext.max()
    print('PART %2d n=%4d c=%s sv=%s ends %s %s' % (r, len(c), m.round(3), (S / np.sqrt(len(c))).round(3), p0.round(2), p1.round(2)))
