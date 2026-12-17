"""Lane L1, 2026-12-11 (coordinator item 22): L7's Corrupted Elf base-view renderer
(rob_corrupted_elf_claude/scripts/elf_head_render.py) with one more camera, 00_three_quarter, between the front and
his left side (fwd - side, as the body masters' 00: he faces towards IMAGE LEFT). The script is run from its own
source with only the views line changed, so the cut, the dropped parts, the centre, the ortho scale and the light are
L7's exactly.

    blender -b --factory-startup -P l1_elf_head_render_3q.py -- <glb> <out dir> <head|bust|body> [L7's options]
"""
import sys

SRC = ("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/scripts/"
       "elf_head_render.py")
OLD = 'views = {"01_front": fwd, "02_back": -fwd, "03_left": -side, "04_right": side}'
NEW = ('views = {"00_three_quarter": (fwd - side).normalized(), "01_front": fwd, "02_back": -fwd, "03_left": -side, '
       '"04_right": side}')

code = open(SRC).read()
if code.count(OLD) != 1:
    sys.exit("l1_elf_head_render_3q: L7's views line changed; update OLD")
exec(compile(code.replace(OLD, NEW), SRC, "exec"), {"__name__": "__main__"})
