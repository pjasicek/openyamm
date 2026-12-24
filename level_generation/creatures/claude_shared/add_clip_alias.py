#!/usr/bin/env python3
"""Give a clip of a GLB a second name, without copying its keys.

    add_clip_alias.py <in.glb> <out.glb> <clip> <second name>

For a rebuilt creature whose clips were renamed while a published content mod still binds the old name: the game refuses
an actor binding that names a missing clip, so the mod's maps would no longer load. The alias is one more animation over
the same accessors; meshes, textures and the other clips stay byte for byte. Install the result with
tools/install_model.py.
"""
import copy
import json
import struct
import sys


def main():
    source, target, clip, alias = sys.argv[1:]
    data = open(source, "rb").read()
    magic, version, _ = struct.unpack("<4sII", data[:12])
    length, kind = struct.unpack("<I4s", data[12:20])
    if magic != b"glTF" or version != 2 or kind != b"JSON":
        raise SystemExit(f"{source}: not a binary glTF 2 file")
    document = json.loads(data[20:20 + length])
    animations = {animation.get("name"): animation for animation in document.get("animations", [])}
    if clip not in animations:
        raise SystemExit(f"{source}: no clip {clip} (has {sorted(animations)})")
    if alias in animations:
        raise SystemExit(f"{source}: already has a clip {alias}")
    document["animations"].append(dict(copy.deepcopy(animations[clip]), name=alias))
    text = json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    rest = data[20 + length:]
    with open(target, "wb") as output:
        output.write(struct.pack("<4sII", magic, version, 20 + len(text) + len(rest)))
        output.write(struct.pack("<I4s", len(text), b"JSON") + text + rest)
    print(f"{target}: {alias} plays {clip}")


if __name__ == "__main__":
    main()
