"""Regression test for hiding tier-specific parts when the viewer bakes colour ramps."""
import io
import tempfile
from pathlib import Path

from PIL import Image

from rob_review_viewer import bake_skin, image, read_glb


def test_opacity_survives_ramp():
    png = io.BytesIO()
    src = Image.new("RGBA", (2, 1), (255, 0, 0, 255))
    src.putpixel((1, 0), (255, 0, 0, 63))
    src.save(png, "PNG")
    doc = {
        "asset": {"version": "2.0"},
        "buffers": [{"byteLength": png.tell()}],
        "bufferViews": [{"buffer": 0, "byteLength": png.tell()}],
        "images": [{"bufferView": 0, "mimeType": "image/png"}],
        "textures": [{"source": 0}],
        "meshes": [{"primitives": [{"material": 0}]}],
        "materials": [{
            "name": "hidden_lace",
            "alphaMode": "BLEND",
            "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "baseColorFactor": [1, 1, 1, 0]},
            "extras": {
                "openyamm_region_mask": {"index": 0},
                "openyamm_region_ramps": [{"range": [0, 1], "colors": [[0, 1, 0], [0, 1, 0]]}],
            },
        }],
    }
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "viewer.glb"
        bake_skin(doc, png.getvalue(), "default", path)
        baked, binary = read_glb(path)
        pbr = baked["materials"][0]["pbrMetallicRoughness"]
        assert pbr["baseColorFactor"] == [1, 1, 1, 0]
        result = image(baked, binary, pbr["baseColorTexture"]["index"])
        assert result.getpixel((0, 0)) == (0, 255, 0, 255)
        assert result.getpixel((1, 0)) == (0, 255, 0, 63)


if __name__ == "__main__":
    test_opacity_survives_ramp()
