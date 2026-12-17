"""Software render of a GLB with the indoor view's depth buffer (perspective near 1, far 50000, 24-bit depth, LESS),
textured, flat lambert. Shows z-fighting the way the engine's depth precision produces it.
usage: d24render.py out.png units_per_metre distance label=glb...   (one panel per glb, side by side)"""
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools/mm9_import_discovery'))
import glb_overlay_zfight as zf  # noqa: E402

W = H = 420
NEAR, FAR = 1.0, 50000.0


def texture(document, binary, material):
    try:
        index = material['pbrMetallicRoughness']['baseColorTexture']['index']
        image = document['images'][document['textures'][index]['source']]
        view = document['bufferViews'][image['bufferView']]
        data = binary[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']]
        return np.asarray(Image.open(io.BytesIO(bytes(data))).convert('RGB'), np.float32) / 255
    except (KeyError, IndexError):
        factor = material.get('pbrMetallicRoughness', {}).get('baseColorFactor', [0.7, 0.7, 0.7, 1])
        return np.array(factor[:3], np.float32).reshape(1, 1, 3)


def render(path, units_per_metre, distance):
    document, binary = zf.read_glb(path)
    base = next(n for n in document['nodes'] if 'mesh' in n)
    prims = []
    for primitive in document['meshes'][base['mesh']]['primitives']:
        P = zf.read_accessor(document, binary, primitive['attributes']['POSITION']).astype(np.float64)
        I = zf.read_accessor(document, binary, primitive['indices']).astype(np.int64).reshape(-1, 3)
        UV = zf.read_accessor(document, binary, primitive['attributes']['TEXCOORD_0']).astype(np.float64) \
            if 'TEXCOORD_0' in primitive['attributes'] else np.zeros((len(P), 2))
        material = document['materials'][primitive['material']]
        prims.append((P * units_per_metre, I, UV, texture(document, binary, material),
                      material.get('doubleSided', False), material.get('alphaMode', 'OPAQUE')))
    allp = np.concatenate([p[0] for p in prims])
    centre = (allp.max(0) + allp.min(0)) / 2
    radius = np.linalg.norm(allp - centre, axis=1).max()
    # glTF y up; camera three-quarter from front-right, 25 degrees above
    yaw, pitch = math.radians(35), math.radians(25)
    eye = centre + distance * np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch),
                                        math.cos(yaw) * math.cos(pitch)])
    forward = (centre - eye) / np.linalg.norm(centre - eye)
    right = np.cross(forward, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    fov = 2 * math.atan(radius * 1.1 / distance)
    f = 1 / math.tan(fov / 2)
    light = -forward * 0.4 + np.array([0.3, 0.8, 0.2]); light /= np.linalg.norm(light)
    colour = np.full((H, W, 3), 0.12, np.float32)
    depth = np.full((H, W), 2 ** 24, np.int64)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    for P, I, UV, tex, double, alpha in prims:
        rel = P - eye
        cx, cy, cz = rel @ right, rel @ up, rel @ forward  # cz: view depth (positive)
        sx = (cx * f / cz * 0.5 + 0.5) * W
        sy = (0.5 - cy * f / cz * 0.5) * H
        # window depth in [0,1] (D3D-style), from the view depth
        wz = (FAR / (FAR - NEAR)) * (1 - NEAR / cz)
        for tri in I:
            x = sx[tri].astype(np.float32); y = sy[tri].astype(np.float32); z = wz[tri].astype(np.float32)
            area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if area == 0:
                continue
            front = area < 0  # counter-clockwise in a y-down image
            if not front and not double:
                continue
            x0, x1 = int(max(0, math.floor(x.min()))), int(min(W, math.ceil(x.max()) + 1))
            y0, y1 = int(max(0, math.floor(y.min()))), int(min(H, math.ceil(y.max()) + 1))
            if x0 >= x1 or y0 >= y1:
                continue
            px, py = xs[y0:y1, x0:x1], ys[y0:y1, x0:x1]
            w0 = ((x[1] - px) * (y[2] - py) - (x[2] - px) * (y[1] - py)) / area
            w1 = ((x[2] - px) * (y[0] - py) - (x[0] - px) * (y[2] - py)) / area
            w2 = np.float32(1) - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not inside.any():
                continue
            pz = (w0 * z[0] + w1 * z[1] + w2 * z[2]).astype(np.float32)
            d = np.floor(pz.astype(np.float64) * (2 ** 24 - 1)).astype(np.int64)
            region = depth[y0:y1, x0:x1]
            # perspective-correct UV
            iz = np.array([1 / cz[k] for k in tri])
            q = w0 * iz[0] + w1 * iz[1] + w2 * iz[2]
            u = (w0 * UV[tri[0], 0] * iz[0] + w1 * UV[tri[1], 0] * iz[1] + w2 * UV[tri[2], 0] * iz[2]) / q
            v = (w0 * UV[tri[0], 1] * iz[0] + w1 * UV[tri[1], 1] * iz[1] + w2 * UV[tri[2], 1] * iz[2]) / q
            th, tw = tex.shape[:2]
            row = (np.mod(v, 1) * th).astype(int).clip(0, th - 1)
            texel = tex[row, (np.mod(u, 1) * tw).astype(int).clip(0, tw - 1)]
            n = np.cross(P[tri[1]] - P[tri[0]], P[tri[2]] - P[tri[0]]); n /= max(np.linalg.norm(n), 1e-12)
            if not front:
                n = -n
            shade = 0.35 + 0.65 * max(0.0, float(n @ light))
            write = inside & (d < region)
            region[write] = d[write]
            colour[y0:y1, x0:x1][write] = texel[write] * shade
    return Image.fromarray((colour.clip(0, 1) * 255).astype(np.uint8))


def main():
    out, units, distance = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    panels = []
    for spec in sys.argv[4:]:
        label, path = spec.split('=', 1)
        image = render(path, units, distance).resize((W * 2, H * 2), Image.NEAREST)
        ImageDraw.Draw(image).text((8, 8), label, fill=(255, 255, 0))
        panels.append(image)
    sheet = Image.new('RGB', (sum(p.width for p in panels), panels[0].height))
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0)); x += p.width
    sheet.save(out)


if __name__ == '__main__':
    main()
