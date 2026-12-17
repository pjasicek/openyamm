"""Refine the three ramp masks against Venom's paint before final gutter filling."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


project = Path(__file__).resolve().parents[1]
work = project / 'work'


def refine(kind, src, dst):
    channels = np.array(Image.open(src).convert('RGBA'))
    rgb = Image.open(project / f'textures/rob_{kind}_a_raw_graded.png').convert('RGB')
    hsv = np.asarray(rgb.resize((1024, 1024), Image.Resampling.BOX).convert('HSV'))
    raster = np.load(work / f'raster_{kind}1024.npz')
    tri = raster['tri_id']
    inside = tri >= 0
    _, nearest = ndimage.distance_transform_edt(~inside, return_indices=True)
    hue, sat, value = np.moveaxis(hsv.astype(np.float32) / 255, -1, 0)
    if kind == 'body':
        # The old belly mask had an unpainted stripe through each scale. Follow the
        # green plate paint across these gaps, leaving the spines and claws alone.
        scales = np.load(work / 'pieces_body.npz')['piece'][tri] == 0
        green = (hue > 0.225) & (hue < 0.43) & (sat > 0.35)
        plates = channels[..., 1] > 127
        belly = ndimage.binary_closing(plates | (green & ndimage.binary_dilation(plates, iterations=10)), iterations=4)
        channels[..., 1] = (belly & scales) * 255
        channels[..., 2] = (~belly & scales) * 255
    elif kind == 'wings':
        # The carried bone mask contained circles on the sail. The scales of the
        # leading edge and the painted fingers are considerably darker than the web.
        bones = ((sat > 0.53) & (value < 0.55)) | (value < 0.32)
        bones = ndimage.gaussian_filter(bones.astype(float), 1.25) > 0.42
        bones = ndimage.binary_closing(bones, iterations=4)
        # The two faces of the folded root cross each other in Standing. Carry the
        # light underside around the fold and taper it back to the dark upper sail.
        xyz = np.load(work / 'uv_wings1.npz')['xyz']
        pos = (xyz[tri] * raster['bary'][..., None]).sum(axis=2)
        fold = np.clip(np.minimum(0.55 - abs(pos[..., 0]), 1.02 - pos[..., 1]) / 0.085, 0, 1)
        upper = np.maximum(np.load(work / 'wings_layer.npz')['upper'][tri], fold)
        channels[..., 1] = (~bones * upper * 255).round()
        channels[..., 2] = (~bones * (1 - upper) * 255).round()
    else:
        # The lateral cheek fins join the main head mesh. Treat their green and
        # white patches as crest even on faces angled down towards the throat.
        xyz = np.load(work / 'uv_head2.npz')['xyz'].mean(axis=1)
        fins = (abs(xyz[:, 0]) > 0.084) & (xyz[:, 2] < 1.42) & (xyz[:, 1] > 0.955)
        channels[fins[tri], :3] = [255, 0, 0]
    # Each channel mixes over the previous one. Cover their common edges with
    # the first ramp so interpolated masks cannot leak Venom's green into other skins.
    channels[..., 0] = 255 if kind != 'head' else channels.max(axis=2)
    Image.fromarray(channels[tuple(nearest)]).save(dst)
