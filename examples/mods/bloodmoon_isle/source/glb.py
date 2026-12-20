"""Small helpers shared by the example's art scripts: read and write a binary glTF (GLB), swap its embedded images,
and find the OpenYAMM checkout (the "core") whose shipped art the scripts start from.

The core is $OPENYAMM when set; otherwise the checkout this example lives in (examples/mods/bloodmoon_isle/ inside
the core), or ../openyamm beside a mod repository laid out as devdocs/modding/README.md describes.
"""
import io
import json
import os
import struct
from pathlib import Path

import numpy as np
from PIL import Image

SOURCE = Path(__file__).resolve().parent
EXAMPLE = SOURCE.parent
MOD = EXAMPLE / 'mods' / 'bloodmoon_isle'


def core_root():
    candidates = []
    if os.environ.get('OPENYAMM'):
        candidates.append(Path(os.environ['OPENYAMM']))
    candidates += [EXAMPLE.parents[2], EXAMPLE.parent / 'openyamm']
    for candidate in candidates:
        if (candidate / 'tools' / 'install_model.py').is_file():
            return candidate.resolve()
    raise SystemExit('cannot find the OpenYAMM checkout: set OPENYAMM=<core>')


class Glb:
    """A GLB as its JSON and one list of buffer-view payloads; save() lays the binary chunk out again."""

    def __init__(self, path):
        data = Path(path).read_bytes()
        magic, _version, _length = struct.unpack_from('<III', data, 0)
        if magic != 0x46546C67:
            raise SystemExit(f'{path}: not a GLB')
        offset = 12
        self.json = None
        binary = b''
        while offset < len(data):
            chunkLength, chunkType = struct.unpack_from('<II', data, offset)
            chunk = data[offset + 8: offset + 8 + chunkLength]
            if chunkType == 0x4E4F534A:
                self.json = json.loads(chunk)
            elif chunkType == 0x004E4942:
                binary = chunk
            offset += 8 + chunkLength
        self.views = []
        for view in self.json.get('bufferViews', []):
            start = view.get('byteOffset', 0)
            self.views.append(bytes(binary[start: start + view['byteLength']]))

    def image_index(self, name):
        for index, image in enumerate(self.json.get('images', [])):
            if image.get('name') == name:
                return index
        raise SystemExit(f'no image named {name}')

    def read_image(self, index, mode='RGB'):
        """The image as float64 0..1 in the given PIL mode."""
        image = self.json['images'][index]
        return np.asarray(Image.open(io.BytesIO(self.views[image['bufferView']])).convert(mode), np.float64) / 255

    def write_image(self, index, pixels):
        """Replace an embedded image with float 0..1 pixels (H x W x 3 or 4), stored as PNG."""
        array = (np.clip(pixels, 0, 1) * 255 + 0.5).astype(np.uint8)
        buffer = io.BytesIO()
        Image.fromarray(array).save(buffer, format='PNG', optimize=True)
        image = self.json['images'][index]
        image['mimeType'] = 'image/png'
        self.views[image['bufferView']] = buffer.getvalue()

    def save(self, path):
        binary = bytearray()
        for view, payload in zip(self.json['bufferViews'], self.views):
            while len(binary) % 4:
                binary.append(0)
            view['byteOffset'] = len(binary)
            view['byteLength'] = len(payload)
            view['buffer'] = 0
            binary += payload
        while len(binary) % 4:
            binary.append(0)
        self.json['buffers'] = [{'byteLength': len(binary)}]
        text = json.dumps(self.json, separators=(',', ':')).encode()
        text += b' ' * (-len(text) % 4)
        total = 12 + 8 + len(text) + 8 + len(binary)
        out = struct.pack('<III', 0x46546C67, 2, total)
        out += struct.pack('<II', len(text), 0x4E4F534A) + text
        out += struct.pack('<II', len(binary), 0x004E4942) + bytes(binary)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(out)


LUMA = np.array([0.2126, 0.7152, 0.0722])


def srgb_to_linear(value):
    value = np.asarray(value, np.float64)
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(value):
    value = np.clip(np.asarray(value, np.float64), 0, 1)
    return np.where(value <= 0.0031308, value * 12.92, 1.055 * value ** (1 / 2.4) - 0.055)


def hsv(rgb):
    """Hue in degrees, saturation and value of sRGB pixels."""
    high = rgb.max(-1)
    low = rgb.min(-1)
    saturation = np.where(high > 0, (high - low) / np.maximum(high, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    return hue, saturation, high


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0, 1)
    return t * t * (3 - 2 * t)


def tone_colors(dark, light, luminances, gain=1.0):
    """Colours that keep the given linear luminances (times gain) with a hue running from `dark` to `light` (sRGB
    0-255 triples): the hue of each stop comes from the two colours, its brightness from the luminance, so a recolour
    keeps every shading detail of the texture it replaces."""
    dark = srgb_to_linear(np.array(dark) / 255)
    light = srgb_to_linear(np.array(light) / 255)
    t = np.linspace(0, 1, len(luminances))[:, None]
    hue = dark * (1 - t) + light * t
    scale = (np.asarray(luminances) * gain / np.maximum(hue @ LUMA, 1e-6))[:, None]
    return np.clip(hue * scale, 0, 1)
