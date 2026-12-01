#!/usr/bin/env python3
"""Binds Xeen Spirit D (Ghost Rider, row 11263) to the see-through knight `xeen_kni_ghost` and sets the tier's
`fly: N` (Xeen's own monster data: the Ghost Rider does not fly; a walking knight does not float). Run inside the
bindings lock:

    flock output/xeen_locks/bindings.lock python3 level_generation/creatures/xeen_rider_claude/bind_ghost_rider.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ACTORS = ROOT / "assets_dev/worlds/xeen/models/actors.yml"
MONSTERS = ROOT / "assets_dev/worlds/xeen/source/monsters.yml"
# 180 / 1.9: the knight's plume top (1.9 model units) at the row's height of 180.
SCALE = 94.736842

BINDING = f"""\
# Ghost Rider (D-243 fallback, xn-rider 2026-12-01; level_generation/creatures/xeen_rider_claude): the Burlock knight
# on foot as a see-through ghost (xeen_kni_ghost: blended pale blue-white, limbs as separate primitives, no shadow).
# A mounted knight (X29) failed the DD-03 corridor gate at radius 57. Scale 180 / 1.9 = the row's height.
- descriptor: Xeen Spirit D
  model: worlds/xeen/models/xeen_kni_ghost.glb
  scale: {SCALE}
  yaw_offset: -1.570796327
  skin: xkni_ghost
  animation:
    sockets:
      sword_tip: SwordTip
    cast: Attack
    run: Jog
    stride_length: 1.767
    run_stride_length: 3.3738
    sprint: Sprint
    sprint_stride_length: 4.1581
    upper_body_root: B_Spine
    look:
      nodes:
      - B_Neck
      - B_Head
      max_yaw_degrees: 35
      max_pitch_degrees: 20
    events:
      attack_melee:
        impact: 0.854
      attack_ranged:
        impact: 0.854
        glow:
        - sword_tip
        glow_scale: 0.8
  clips:
    standing: Standing
    walking: Walking
    attack_melee: Attack
    attack_ranged: Attack
    hit: Hit
    dying: Death
    dead: Dead
    fidget: Fidget
  attachments:
  - model: worlds/xeen/models/xeen_kni_ghost_sword.glb
    node: Sword
"""


def main() -> None:
    text = ACTORS.read_text()
    match = re.search(r"(?ms)^(?:#[^\n]*\n)*- descriptor: Xeen Spirit D\n.*?(?=^(?:#[^\n]*\n)*- descriptor: |\Z)", text)
    if not match:
        sys.exit("Xeen Spirit D binding not found")
    block = match.group(0)
    # keep any comment lines above the block that are not ours
    ACTORS.write_text(text[:match.start()] + BINDING + text[match.end():])
    print("actors.yml: replaced", len(block.splitlines()), "lines")

    monsters = MONSTERS.read_text()
    old = "D: {id: 11263, name: Ghost Rider, level: 27, look: B, skin: gst_b, bonus: Age,"
    new = ("D: {id: 11263, name: Ghost Rider, level: 27, look: B, model: worlds/xeen/models/xeen_kni_ghost.glb,\n"
           "          skin: xkni_ghost, fly: N, bonus: Age,")
    if old not in monsters:
        sys.exit("Ghost Rider tier line not found in monsters.yml")
    monsters = monsters.replace(old, new, 1)
    monsters = monsters.replace("model: worlds/mm6/models/mm6_gst.glb  # A and D; B/C on xeen_m242",
                                "model: worlds/mm6/models/mm6_gst.glb  # A; B/C on xeen_m242, D on xeen_kni_ghost", 1)
    MONSTERS.write_text(monsters)
    print("monsters.yml: Ghost Rider tier updated")
    subprocess.run([sys.executable, "tools/xeen/build_world.py"], cwd=ROOT, check=True)
    result = subprocess.run(["build-xeen/game/openyamm", "--world", "xeen", "--headless-validate-actor-models"],
                            cwd=ROOT, capture_output=True, text=True)
    tail = (result.stdout + result.stderr).strip().splitlines()[-15:]
    print("\n".join(tail))


if __name__ == "__main__":
    main()
