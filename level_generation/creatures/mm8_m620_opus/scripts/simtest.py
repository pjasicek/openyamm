"""Isolation test of the cloth settings: a hanging tube, variants of growth, collision, stiffness."""
OPEN = 'suit.blend'; exec(open(__file__.replace('simtest.py', 'helpers.py')).read()); print('gravity', sc.gravity[:], sc.use_gravity, 'body scale', body.scale[:], 'suit', bpy.data.objects['Suit'].scale[:])
def run(tag, grow=0., selfc=False, bend=.9, damp=12, sew=False, stiff=24, mass=.3, q=6, res=1):
    S = 60 * res; rows = np.array([[[.17 * math.sin(t), -.17 * math.cos(t), 1 - i * .01 / res] for t in np.linspace(0, 2 * math.pi, S, endpoint=False)] for i in range(50 * res)]); v, f = grid(rows); o = obj('t', v, f, 'vest'); o.location = (5, 0, 0); bpy.context.view_layer.update(); z = v[:, 2]
    g = o.vertex_groups.new(name='pin'); [g.add([int(i)], 1., 'REPLACE') for i in np.nonzero(z > .97)[0]]; h = o.vertex_groups.new(name='grow'); [h.add([int(i)], 1., 'REPLACE') for i in range(len(v))]
    c = o.modifiers.new('c', 'CLOTH'); st = c.settings; st.quality = q; st.mass = mass; st.tension_stiffness = st.compression_stiffness = stiff; st.shear_stiffness = 14; st.bending_stiffness = bend; st.tension_damping = st.compression_damping = damp; st.shear_damping = min(damp, 9); st.bending_damping = 1; st.air_damping = 2; st.vertex_group_mass = 'pin'; st.shrink_min = 0; st.shrink_max = grow; st.vertex_group_shrink = 'grow'; c.collision_settings.use_collision = False; c.collision_settings.use_self_collision = selfc; c.collision_settings.self_distance_min = .004
    c.point_cache.frame_start = 1; c.point_cache.frame_end = 40; ln = []
    for fr in range(1, 41): sc.frame_set(fr); ln.append(round(min(v.co.z for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices), 3)) if fr % 8 == 0 else None
    print('TEST', tag, 'bottom from', round(z.min(), 3), '->', ln); bpy.data.objects.remove(o)
run('plain'); run('grow -.07', grow=-.07); run('self', selfc=True); run('nobend', bend=.01); run('low damping', damp=2); run('fine', res=2); run('fine self', res=2, selfc=True)
