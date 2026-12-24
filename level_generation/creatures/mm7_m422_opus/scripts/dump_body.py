"""The body with its MakeHuman weights as arrays: work/body.npz (v, f, group names, dense weights)."""
exec(open(__file__.replace('dump_body.py', 'helpers.py')).read())
me = body.data; me.calc_loop_triangles(); W = np.zeros((len(me.vertices), len(body.vertex_groups)), 'f4')
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
np.savez_compressed(P / 'work/body.npz', v=coords(body), f=np.array([t.vertices[:] for t in me.loop_triangles]), names=np.array([g.name for g in body.vertex_groups]), w=W); print('BODY', W.shape)
