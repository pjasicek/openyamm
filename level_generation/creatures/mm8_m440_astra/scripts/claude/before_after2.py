"""Pictures of the second round (F20 on): before = the model of STOP A (work/d/before/stopA.glb), after = export/c, same camera and frame, flat colour per material -> review/claude/fixes/F<n>_{before,after}.jpg"""
from pathlib import Path
src = Path(__file__).with_name('before_after.py').read_text().split("G = {'before'")[0]; exec(src)
G = {'before': Glb(P / 'work/d/before/stopA.glb'), 'after': Glb(P / 'export/c/mm8_m440.glb')}; O = P / 'review/claude/fixes'
def colours(g):
    N = g.N; mi = [q['mesh'] for q in N if 'mesh' in q and 'skin' in q][0]; out = []
    for p in g.j['meshes'][mi]['primitives']: n = g.j['accessors'][p['indices']]['count'] // 3; c = g.j['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]; out.append(np.tile(np.array(c) ** (1 / 2.2), (n, 1)))
    return np.vstack(out)
RGB = {k: colours(g) for k, g in G.items()}
JOB = {20: ('Walking', .5, 20, 'B_Pelvis', (0, -60, 0), 700), 21: ('Running', .2, 40, 'B_Pelvis', (0, -110, 0), 700), 22: ('Standing', 0, 0, 'B_Spine2', (0, -40, 0), 760), 23: ('Standing', 0, -50, 'B_L_UpperArm', (0, 40, 0), 520), 24: ('Standing', 0, 75, 'B_Head', (0, 10, 0), 460), 25: ('Standing', 0, -40, 'B_L_Hand', (0, -60, 20), 330), 26: ('Attack', 1.03, 90, 'B_Spine', (0, 0, 60), 800), 27: ('Standing', 0, 30, 'B_R_Forearm', (0, 60, 0), 620), 28: ('Attack', .95, 120, 'B_Head', (0, 0, -80), 620), 29: ('Attack', .6, 20, 'B_Pelvis', (0, -60, 0), 900), 30: ('Attack', 1.03, 90, 'B_Spine2', (0, -200, 200), 1900)}
import sys as _s
for n, (c, t, az, b, off, w) in JOB.items():
    for k, g in G.items(): v, f, nr, bone = g.pose(c, t); draw(v, f, az, bone(b) + np.array(off, float), w, (640, 600), nrm=nr, frgb=RGB[k]).save(O / f'F{n}_{k}.jpg', quality=82)
ims = [Image.open(O / f'F{n}_{k}.jpg').resize((400, 375)) for n in JOB for k in G]; s = Image.new('RGB', (400 * 6, 375 * 4))
for i, im in enumerate(ims): ImageDraw.Draw(im).text((6, 6), f'F{list(JOB)[i // 2]} {list(G)[i % 2]}', fill=(120, 0, 0), font_size=22); s.paste(im, (400 * (i % 6), 375 * (i // 6)))
s.save(P / 'review/claude/before_after_2.png')
