#!/usr/bin/env python3
"""One-off: drop the unused automatic serp_a eye job from m2_fix1_grade.py (the eyes are done by
m2_fix1_serp_eyes.py with hand-read circles)."""
from pathlib import Path

p = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts/m2_fix1_grade.py")
s = p.read_text()
s = s.replace("    m2_fix1_grade.py bat_a | bat_c | serp_a [--masks]", "    m2_fix1_grade.py bat_a | bat_c [--masks]")
s = s.replace("serp_a  the eyes (black spheres in the base master) repainted bright emerald green with a dark pupil, "
              "highlight kept.\n", "(serpentfly A's eyes: m2_fix1_serp_eyes.py.)\n")
s = s.replace('    "serp_a": (C / "rob_serpentfly_claude/references_hd", C / "mm9_dfly_claude/references_hd"),\n', "")
a = s.index("def grade_serp_a(")
b = s.index("front_fur = None")
s = s[:a] + s[b:]
s = s.replace("    elif job == \"bat_c\":\n        out, masks = grade_bat_c(v, a, base, al, front_fur)\n    else:\n"
              "        out, masks = grade_serp_a(v, a, base, al)\n",
              "    else:\n        out, masks = grade_bat_c(v, a, base, al, front_fur)\n")
p.write_text(s)
print("ok", "grade_serp_a" in s)
