#!/usr/bin/env python3
"""Move the brood tents' collision models behind every other building model of a built hh_kreegfall.odm (OY-864).

Map Studio raises a structure decoration's collision before the scatter's, so the four tents, which got theirs after
the map was released, would shift the number of every scattered rock's model. A saved map state is kept when a map only
gained models at its end, and reset otherwise: run this on every build of hh_kreegfall.odm before it is installed.
Nothing else in the map names a collision model by number.

  python3 level_generation/projects/hesper_hive/maps/kreegfall/tents_last.py <built hh_kreegfall.odm> <out.odm>
"""
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'tools/mm_export'))
import map_export as mm  # noqa: E402


def split(path):
    """The bytes before the models, the models as (name, header, data), the bytes after them."""
    data = path.read_bytes()
    reader = mm.ByteReader(data)
    version = mm.detect_outdoor_odm_version(reader)
    side = mm.detect_outdoor_terrain_side(reader)
    cells = side * side
    at = (mm.TERRAIN_SECTION_OFFSET_V8 if version == 8 else mm.TERRAIN_SECTION_OFFSET) + 3 * cells
    if version > 6:
        at += 4 + 12 * cells + 12 * reader.i32(at)
    count = reader.i32(at)
    head, at = data[:at], at + 4
    headers = [data[at + i * mm.BMODEL_HEADER_SIZE:at + (i + 1) * mm.BMODEL_HEADER_SIZE] for i in range(count)]
    at += count * mm.BMODEL_HEADER_SIZE
    models = []
    for header in headers:
        vertices, faces, nodes = (struct.unpack_from('<i', header, o)[0] for o in (0x44, 0x4C, 0x5C))
        size = vertices * mm.BMODEL_VERTEX_SIZE + nodes * mm.BMODEL_BSP_NODE_SIZE \
            + faces * (mm.BMODEL_FACE_SIZE + mm.BMODEL_FACE_FLAGS_SIZE + mm.BMODEL_TEXTURE_NAME_SIZE)
        models.append((header[:0x20].split(b'\0')[0].decode(), header, data[at:at + size]))
        at += size
    return head, models, data[at:]


def main():
    head, models, tail = split(Path(sys.argv[1]))
    tents = [m for m in models if m[0].startswith('collision:') and 'tent' in m[0]]
    models = [m for m in models if m not in tents] + tents
    Path(sys.argv[2]).write_bytes(head + struct.pack('<i', len(models)) + b''.join(m[1] for m in models)
                                  + b''.join(m[2] for m in models) + tail)
    print(f'{len(models)} models, last: {", ".join(m[0] for m in tents)}')


if __name__ == '__main__':
    main()
