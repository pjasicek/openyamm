"""Writes a one-box faces file for append_bmodels (smoke test): a 256-unit box at the given point, its south face an
event face.

python3 -I smoke_box.py <x> <y> <z> <texture> <event> <out.txt>
"""
import sys


def main():
    x, y, z = (float(v) for v in sys.argv[1:4])
    texture, event, out = sys.argv[4], int(sys.argv[5]), sys.argv[6]
    s = 128.0
    corners = [(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)]
    lines = ["model smoke_box"]
    for index in range(4):
        (ax, ay), (bx, by) = corners[index], corners[(index + 1) % 4]
        quad = [(ax, ay, z), (bx, by, z), (bx, by, z + 2 * s), (ax, ay, z + 2 * s)]
        texels = [(0, 256), (256, 256), (256, 0), (0, 0)]
        face_event = event if index == 0 else 0
        values = " ".join(f"{p[0]} {p[1]} {p[2]} {t[0]} {t[1]}" for p, t in zip(quad, texels))
        lines.append(f"face {texture} {face_event} 0 4 {values}")
    roof = [(cx, cy, z + 2 * s) for cx, cy in corners]
    values = " ".join(f"{p[0]} {p[1]} {p[2]} {t[0]} {t[1]}" for p, t in zip(roof, [(0, 0), (256, 0), (256, 256), (0, 256)]))
    lines.append(f"face {texture} 0 0 4 {values}")
    with open(out, "w") as handle:
        handle.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
