"""Markdown table of l1_face_landmarks.py results before and after a fix (two CSVs), with notes per landmark.

    l1_landmark_table.py before.csv after.csv out.md
"""
import csv
import sys

NOTES = {
    ("01_front", "ear img-left"): "base hair hides its ear tip in 01/02 (its first skin row is lower); compare "
                                  "with the side views' tip, base 378-387",
    ("01_front", "ear img-right"): "tip under the braid end; side views' base tip 378-387",
    ("02_back", "ear img-left"): "base tip hidden by its hair; side views' base tip 378-387",
    ("02_back", "ear img-right"): "base tip hidden by its hair; side views' base tip 378-387",
    ("01_front", "chin"): "the base's chin shadow is soft; the coordinator's figure is ~905",
    ("00_three_quarter", "eye near"): "00 not warped (Smart Topology source; reviewers: within ~12 px)",
}


def read(p):
    with open(p) as f:
        return {(r["view"], r["landmark"]): r for r in csv.DictReader(f)}


def pos(r, side):
    x, y = r[f"{side}_x"], r[f"{side}_y"]
    return f"({x or '-'}, {y or '-'})"


def d(r):
    return f"({r['dx'] or '-'}, {r['dy'] or '-'})"


before, after = read(sys.argv[1]), read(sys.argv[2])
lines = ["| view | landmark | base | before | d before | after | d after | note |",
         "|---|---|---|---|---|---|---|---|"]
for k, a in after.items():
    b = before.get(k)
    lines.append(f"| {k[0]} | {k[1]} | {pos(a, 'base')} | {pos(b, 'master') if b else '-'} | "
                 f"{d(b) if b else '-'} | {pos(a, 'master')} | {d(a)} | {NOTES.get(k, '')} |")
with open(sys.argv[3], "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
