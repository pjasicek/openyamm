"""Darken the guard's mail (region 3 of the tier ramps) in a GLB: near-black gaps, glints kept, the native hue.
    darken_mail.py <in.glb> <source.glb with textures> <out.glb>
Only the ramp numbers in the GLB's JSON change. LOD2/LOD3 hold averaged paint, so their ramps are scaled to the
mean the new LOD0 ramp gives on the full paint."""
import io, json, struct, sys
import numpy as np
from PIL import Image

LUMA = np.array([.2126, .7152, .0722])
# floor: factor at ramp position 0; full: position from which the old brightness returns; tint: linear RGB factor
TIERS = {'A': dict(floor=.38, full=.90, tint=(1.0, .80, .92)),
         'B': dict(floor=.55, full=.90, tint=(1.0, 1.10, 1.10)),
         'C': dict(floor=.48, full=.90, tint=(1.0, 1.0, 1.10))}
# LOD2/LOD3 only: measured in the game, brings their mean to LOD0's (their averaged paint has no dark gaps)
FAR = {'A': .66, 'B': .77, 'C': .86}


def read(path):
    data = open(path, 'rb').read()
    size = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + size]), data[20 + size:]


def write(path, doc, rest):
    text = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
    text += b' ' * (-len(text) % 4)
    total = 20 + len(text) + len(rest)
    open(path, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, total, len(text), 0x4E4F534A) + text + rest)


def linear(v):
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def positions(doc, rest, material, limits):
    def image(texture):
        view = doc['bufferViews'][doc['images'][doc['textures'][texture]['source']]['bufferView']]
        start = 8 + view.get('byteOffset', 0)
        return Image.open(io.BytesIO(rest[start:start + view['byteLength']])).convert('RGB')
    paint = image(material['pbrMetallicRoughness']['baseColorTexture']['index'])
    mask = image(material['extras']['openyamm_region_mask']['index']).resize(paint.size, 0)
    y = linear(np.asarray(paint)[::2, ::2] / 255.) @ LUMA
    inside = np.asarray(mask)[::2, ::2, 2] > 250
    return np.clip((y[inside] - limits[0]) / (limits[1] - limits[0]), 0, 1)


def mean(p, colors):
    return np.array([np.interp(p * 15, np.arange(16), c).mean() for c in np.asarray(colors).T])


doc, rest = read(sys.argv[1])
source, source_rest = read(sys.argv[2])
by_name = {m['name']: m for m in source['materials']}
ratio = {}
for material in doc['materials']:
    name = material['name']
    kind, tier = name.split('_')[:2]
    ramp = material['extras']['openyamm_region_ramps'][2]
    old = np.array(ramp['colors'])
    if not name.endswith(('LOD2', 'LOD3')):
        t = TIERS[tier]
        x = np.clip(np.arange(16) / 15 / t['full'], 0, 1)
        factor = t['floor'] + (1 - t['floor']) * x ** 1.3
        new = old * factor[:, None] * np.array(t['tint'])
        p = positions(source, source_rest, by_name[name], ramp['range'])
        ratio[kind, tier] = mean(p, new) / mean(p, old)
        print(name, 'mean linear ratio', ratio[kind, tier].round(3))
    else:
        new = old * ratio[kind, tier] * FAR[tier]
    ramp['colors'] = np.clip(new, 0, 1).round(7).tolist()
write(sys.argv[3], doc, rest)
