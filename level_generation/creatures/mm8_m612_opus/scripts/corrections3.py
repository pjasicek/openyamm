"""corrections3.py: the ten points of the review of STOP A, three pictures each: native sprite | STOP A (work/stopA_keep) | now -> review/stopB/0_corrections_a.png (shape), _b.png (clips)"""
from kit import *
from strip import *
K = 'work/stopA_keep/'; NEW = r; OLD = Rig(K + 'rig.npz'); oN, oO = np.load(P / 'work/clips.npz'), np.load(P / (K + 'clips.npz')); res = 560; PX = .007746
def lab(a, s): im = Image.fromarray((np.clip(a[:, :, :3], 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 7 * len(s), 16), fill=(20, 20, 20)); d.text((4, 3), s, fill=(255, 255, 0)); return np.asarray(im) / 255.
AZ = {0: 0, -45: 1, -90: 2, -135: 3, 180: 4}
def native(at, size, az):
    v = AZ[az]; im = Image.open(P / f'review/lead_native/raw/m612sa{v}_a.png').convert('RGBA'); b = Image.new('RGBA', (768, 768), (45, 48, 54, 255)); b.alpha_composite(im, (256, 256)); a = math.radians(az); x = at[0] * math.cos(a) + at[1] * math.sin(a); cx, cy, h = 256 + 128 + x / PX, 512 - at[2] / PX, size / PX / 2; return np.asarray(b.convert('RGB').resize((res, res), 0, (cx - h, cy - h, cx + h, cy + h))) / 255.
def board(name, box): im = Image.open(P / f'review/lead_native/{name}.png').convert('RGB').crop(box); s = res / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), 0); b = Image.new('RGB', (res, res), (45, 48, 54)); b.paste(im, ((res - im.width) // 2, (res - im.height) // 2)); return np.asarray(b) / 255.
def shot(rg, o, c, f, j, off, size, az, el): p = o[c + '|p']; at = p[f, rg.ix[j]] + off; return cells(rg, o[c + '|R'], p[:, 0], [f], az, el, at=tuple(at), size=size, res=res, wh=1., floor=False)[0], at
def make(rows, out, cols):
    C = []
    for n, c, f, j, off, size, az, el, nat in rows:
        a, _ = shot(OLD, oO, c, f, j, np.array(off), size, az, el); b, at = shot(NEW, oN, c, f, j, np.array(off), size, az, el); C += [lab(native(at, size, az) if nat is None else board(*nat), n + ' SPRITE'), lab(a, 'STOP A'), lab(b, 'NOW')]
    rast.sheet(C, cols * 3, out)
S = 'Standing'; H = 'B_Head'; F = 'B_R_Foot'; T = 'B_Spine2'
make([('1, 2 chest, shoulders', S, 0, T, (0, 0, -.02), .95, 0, 0, None), ('1, 2 back', S, 0, T, (0, 0, -.02), .95, 180, 0, None), ('1 legs', S, 0, 'B_Pelvis', (0, 0, -.40), .95, -45, 0, None), ('1 side', S, 0, T, (0, 0, -.05), .95, -90, 0, None), ('3 rear foot', S, 0, F, (0, -.05, .03), .5, -90, 0, None), ('3 rear foot', S, 0, F, (0, -.03, .03), .5, -135, 0, None), ('4, 5 face', S, 0, H, (0, -.04, .02), .40, 0, 0, None), ('4, 5 face', S, 0, H, (0, -.04, .02), .40, -45, 0, None), ('6 tail', S, 0, 'B_Pelvis', (0, .15, -.45), .95, -135, 0, None), ('6 tail', S, 0, 'B_Pelvis', (0, .10, -.45), .95, 180, 0, None)], P / 'review/stopB/0_corrections_a.png', 2)
def half(w): return P / f'review/stopB/0_corrections_{w}.png'
AF, AS = 'attack', 'attack_side'
make([('7 beard, the fall', 'Death', 14, H, (0, 0, -.05), .60, -90, 0, ('death_side', (0, 0, 480, 480))), ('7 beard, blow', 'Attack', 24, H, (0, 0, -.10), .60, -45, 0, (AS, (1110, 670, 1560, 1120))),
      ('8 wind-up', 'Attack', 14, 'B_Spine1', (0, 0, -.10), 2.0, 0, 0, (AF, (0, 670, 370, 1328))), ('8 blow', 'Attack', 22, 'B_Spine1', (0, 0, -.10), 2.0, 0, 0, (AF, (990, 670, 1376, 1328))), ('8 blow, his right', 'Attack', 22, 'B_Spine1', (0, 0, -.10), 2.1, -90, 0, (AS, (1108, 670, 1762, 1328))), ('8 run-on, his right', 'Attack', 25, 'B_Spine1', (0, 0, -.10), 2.1, -90, 0, (AS, (1768, 670, 2344, 1328))),
      ('9 cast, release', 'Cast', 24, T, (0, 0, .1), 1.3, 0, 0, (AF, (372, 670, 984, 1100))), ('9 cast, his right', 'Cast', 24, T, (0, -.2, .0), 1.6, -90, 0, (AS, (1108, 670, 1762, 1328))), ('10 arms up, back', 'Cast', 24, T, (0, 0, .05), .85, 180, 5, (AF, (372, 670, 984, 1100))), ('10 arms out, front', 'Attack', 14, T, (0, 0, .0), .95, 0, 0, (AF, (0, 670, 370, 1040)))], half('b'), 2)
