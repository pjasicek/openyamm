"""Texture files a cooked runtime GLB references (paths relative to the cooked root), or the stale ones of a replaced
model: those its old copy referenced that neither its new copy nor any other cooked model references.
Usage: python3 cooked_uris.py list <cooked glb> > old.txt
       python3 cooked_uris.py stale <old.txt> <cooked glb> <cooked root>   (prints the stale relative paths)"""
import json
import struct
import sys
from pathlib import Path


def uris(path, root):
    with open(path, "rb") as fh:
        head = fh.read(20)
        size = struct.unpack_from("<I", head, 12)[0]
        body = fh.read(size)

    doc = json.loads(body)
    out = set()
    for image in doc.get('images', []):
        uri = image.get('uri')
        if uri and not uri.startswith('data:'):
            out.add((Path(path).parent / uri).resolve().relative_to(Path(root).resolve()).as_posix())
    return out


if sys.argv[1] == 'list':
    glb = Path(sys.argv[2])
    root = glb.parents[2]          # <root>/engine/models/<name>.glb
    for u in sorted(uris(glb, root)):
        print(u)
else:
    old = set(Path(sys.argv[2]).read_text().split())
    glb, root = Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve()
    keep = uris(glb, root)
    for other in root.rglob('*.glb'):
        if other.resolve() != glb:
            try:
                keep |= uris(other, root)
            except (ValueError, json.JSONDecodeError, struct.error):
                pass
    for u in sorted(old - keep):
        print(u)
