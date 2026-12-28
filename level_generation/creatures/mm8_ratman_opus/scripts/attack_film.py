"""attack_film.py: the Attack of the installed (old), the former and the new ratman side by side at true speed (review/attack/attack_old_former_new.mp4) and sheets (moments; from the victim's eyes). Step 1 python3: vertices of every frame -> work/tmp/side/*.npz; step 2 blender -b -P attack_film.py: renders; step 3 python3 attack_film.py join. Reads the installed files only."""
import sys; from pathlib import Path; import numpy as np
P = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus'); T = P / 'work/tmp/side'; A = P.parents[2] / 'assets_source/worlds/mm8/models'
V = dict(old=(A / 'mm8_ratman.glb', A / 'mm8_ratman_sword.glb', None), former=(P / 'work/bak_ready2/mm8_ratman.glb', P / 'work/bak_ready2/mm8_ratman_sword_opus.glb', .80), new=(P / 'ready/mm8_ratman.glb', P / 'ready/mm8_ratman_sword_opus.glb', .567))
CAM = dict(q=((-2.9, -4.6, 1.5), (0, -.25, .86), 30), s=((-5.6, -.35, 1.15), (0, -.35, .86), 30), v=((0.05, -1.75, 1.45), (-.02, 0, 1.12), 78)); S = 460
try: import bpy
except ImportError: bpy = None
if bpy:
    from mathutils import Vector
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_cavity = True; sh.show_shadows = True; sh.show_backface_culling = False
    sc.display.shading.background_type = 'WORLD'; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.color = (.30, .32, .35); sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = S; sc.render.image_settings.file_format = 'PNG'
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
    bpy.ops.mesh.primitive_plane_add(size=8); gr = bpy.context.object; gm = bpy.data.materials.new('g'); gm.use_nodes = True; im = bpy.data.images.new('g', 256, 256); y, x = np.mgrid[:256, :256]; c = np.where(((x // 16) + (y // 16)) % 2, .36, .31); im.pixels = np.stack([c, c, c, np.ones_like(c)], -1).ravel().tolist(); t = gm.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; gm.node_tree.nodes.active = t; gr.data.materials.append(gm)
    for n in V:
        d = np.load(T / f'{n}.npz'); obs = []
        for i in range(int(d['parts'])):
            X, F, U = d[f'x{i}'], d[f'f{i}'], d[f'u{i}']; me = bpy.data.meshes.new('m'); me.from_pydata(X[0].tolist(), [], F.tolist()); l = me.uv_layers.new(); l.data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(T / f'{n}_{i}.img')); m.node_tree.nodes.active = t; me.materials.append(m); o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); obs.append((o, X))
        for v, (p, at, fov) in CAM.items():
            cam.location = p; cam.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = np.radians(fov)
            for k in range(len(obs[0][1])):
                for o, X in obs: o.data.vertices.foreach_set('co', X[k].astype('f4').ravel()); o.data.update()
                sc.render.filepath = str(T / f'{n}_{v}_{k:02d}.png'); bpy.ops.render.render(write_still=True)
        for o, _ in obs: bpy.data.objects.remove(o)
    print('RENDERED')
elif sys.argv[1:] == ['join']:
    import subprocess; from PIL import Image, ImageDraw, ImageFont
    ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20); N = {n: int(np.load(T / f'{n}.npz')['n']) for n in V}; hit = {n: V[n][2] or float(np.load(T / f'{n}.npz')['hit']) for n in V}; O = P / 'review/attack'; cyc = max(N.values()) + 8; g = lambda n, v, k: Image.open(T / f'{n}_{v}_{k:02d}.png').convert('RGB').point([min(255, round(255 * (i / 255) ** .62)) for i in range(256)] * 3)
    def tag(im, s, c=(255, 255, 255)): ImageDraw.Draw(im).text((8, 6), s, fill=c, font=ft, stroke_width=2, stroke_fill=(0, 0, 0)); return im
    for name, rate in (('attack_old_former_new', 1), ('attack_old_former_new_slow', 4)):
        pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{3 * S}x{2 * S}', '-r', str(30 / rate), '-i', '-', '-r', '30', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', str(O / f'{name}.mp4')], stdin=subprocess.PIPE)
        for r in range(4 if rate == 1 else 1):
            for f in range(cyc):
                s = Image.new('RGB', (3 * S, 2 * S))
                for c, n in enumerate(V):
                    for y, v in enumerate('qs'): k = f if f < N[n] else 0; im = g(n, v, k); h = abs(k - round(hit[n] * 30)) < 2; s.paste(tag(im, f'{n}  {k / 30:.2f} s' + ('  HIT' if h else ''), (255, 210, 60) if h else (255, 255, 255)), (c * S, y * S))
                pr.stdin.write(s.tobytes())
        pr.stdin.close(); assert pr.wait() == 0
    for v, out in (('v', 'victim_eyes.jpg'), ('s', 'moments_side.jpg')):
        s = Image.new('RGB', (9 * S * 3 // 4, len(V) * S * 3 // 4))
        for y, n in enumerate(V):
            h = round(hit[n] * 30); w = round(h * .62)
            for x, k in enumerate((0, round(h * .33), w, h - 3, h - 2, h - 1, h, h + 2, min(h + 6, N[n] - 1))): s.paste(tag(g(n, v, k), f'{n} {k / 30:.2f} s' + (' HIT' if k == h else ''), (255, 210, 60) if k == h else (255, 255, 255)).resize((S * 3 // 4,) * 2, 1), (x * S * 3 // 4, y * S * 3 // 4))
        s.save(O / out, quality=90)
    print({n: (N[n], round(hit[n], 2)) for n in V})
else:
    sys.path.insert(0, str(P / 'scripts/reduce')); from glblib import Glb; hs = {}
    for n, (b, w, h) in V.items():
        g, q = Glb(b), Glb(w); N = int(round(g.end('Attack') * 30)) + 1; node = next(i for i, x in enumerate(g.d['nodes']) if x.get('name') == 'Sword'); hand = next(i for i, x in enumerate(g.d['nodes']) if x.get('name') == 'B_R_Hand' or x.get('name', '').endswith('R_Hand')); po = [g.pose(g.frame('Attack', k / 30)) for k in range(N)]; out = {}; i = 0; ax = lambda x: np.stack([x[:, 0], -x[:, 2], x[:, 1]], 1).astype('f4')
        def save(gl, p, fr):
            global i
            m = gl.d['materials'][p['material']]; im = gl.d['images'][gl.d['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; bv = gl.d['bufferViews'][im['bufferView']]; o = bv.get('byteOffset', 0); (T / f'{n}_{i}.img').write_bytes(bytes(gl.B[o:o + bv['byteLength']])); u = gl.acc(p['attributes']['TEXCOORD_0']).astype(float); u[:, 1] = 1 - u[:, 1]; out[f'x{i}'] = np.array(fr); out[f'f{i}'] = gl.acc(p['indices']).reshape(-1, 3).astype(int); out[f'u{i}'] = u; i += 1
        for p in g.d['meshes'][g.skinned_mesh()]['primitives']:
            a = p['attributes']; X = np.c_[g.acc(a['POSITION']).astype(float), np.ones(g.d['accessors'][a['POSITION']]['count'])]; J = g.acc(a['JOINTS_0']).astype(int); W = g.acc(a['WEIGHTS_0']).astype(float); W /= W.sum(1, keepdims=True); save(g, p, [ax(np.einsum('vk,vkab,vb->va', W, s_[J][:, :, :3], X)) for s_, _ in po])
        for p in q.d['meshes'][0]['primitives']: X = np.c_[q.acc(p['attributes']['POSITION']).astype(float), np.ones(q.d['accessors'][p['attributes']['POSITION']]['count'])]; save(q, p, [ax((X @ M[node].T)[:, :3]) for _, M in po])
        H = np.array([M[hand][:3, 3] for _, M in po]); v = np.linalg.norm(np.diff(H, axis=0), axis=1); np.savez(T / f'{n}.npz', parts=i, n=N, hit=1.231 if n == 'old' else h, **out); print(n, N, 'hand fastest', (v.argmax() + 1) / 30, 'top', out['x0'][0][:, 2].max())
