#!/usr/bin/env python3
"""Write the Archdevil's block into rise_of_baa/bindings_draft.yml (after the Magog King's block, or in place of an
earlier Archdevil block). Written atomically (temp file, rename)."""
import os
from pathlib import Path

F = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/bindings_draft.yml')
BLOCK = """# >>> L2 archdevil
# --- Archdevil (672, boss), V of rob_devil (lane L2; project level_generation/creatures/rob_archdevil_claude/).
#     Installed 2026-12-11 (coordinator: a2c read right against xm1430): assets_source/engine/models/rob_archdevil.glb
#     (cooked into assets_dev). The devil's MM9 STAGE1DEMON rig, five-finger hands and clips without the whip, on a new
#     armoured body (pauldrons, belt, tassets, greaves, a gold-trimmed tabard on four cloth bones Tabard_F1-F2 and
#     Tabard_B1-B2) and a 1K head set from L1's head turnaround.
# MonList (Rise of Baa 2.0, row 671 "Arch A"): height 136, radius 50, velocity 1, sounds 1780 attack, 1781 die,
#   1782 get-hit, 1783 fidget (the new set rob_archdevil_* 48020-48023 is in audio/sound_bindings.yml).
# NOTE for the layer work (H3) to settle: MonList says height 136; the binding uses 234, the size the sprite is drawn
#   at (the Magog King's rule, coordinator 2026-12-11). Radius stays MonList's 50.
# Scale: Maestro's stand frame is 307 px at SFT scale 50000/65536 = 234 units over the 1.955 m Standing pose (horn
#   tips) = 119.8.
# Clips are MM9 STAGE1DEMON's with the devil's upright posture layer: AttackMelee = Hattack1 (MM9's impact 0.341),
#   AttackRanged = MM9's spit (rattack1, release at the mouth, Xtong, 0.488 s as MM9).
# Tier: ad_a (Maestro red skin, black and gold armour, red tabard with the gold sigil, burning eyes and brows).
- descriptor: Archdevil
  monster_ids: [672]
  model: engine/models/rob_archdevil.glb
  scale: 119.8
  yaw_offset: -1.570796327
  height: 234
  radius: 50
  skin: ad_a
  animation:
    run: Running
    stride_length: 1.73
    run_stride_length: 1.91
    upper_body_root: Bip01 Spine1
    sockets:
      mouth: Xtong
    look:
      nodes: [Bip01 Neck, Xhead]
      max_yaw_degrees: 40
      max_pitch_degrees: 20
    events:
      attack_melee: {impact: 0.341}
      attack_ranged: {impact: 0.488, release: mouth}
  clips:
    standing: Standing
    walking: Walking
    attack_melee: AttackMelee
    attack_ranged: AttackRanged
    hit: Hit
    dying: Death
    dead: Dead
    fidget: Fidget
  script_clips:
    fidget2: Fidget2
    taunt: Taunt
    block: Block
    attack_melee2: AttackMelee2
    dodge_left: DodgeLeft
    dodge_right: DodgeRight
    hit2: Hit2
    backpedal: Backpedal
    backpedal_run: BackpedalRun
# <<< L2 archdevil
"""
s = F.read_text()
if '# >>> L2 archdevil' in s:
    a = s.index('# >>> L2 archdevil'); b = s.index('# <<< L2 archdevil\n') + len('# <<< L2 archdevil\n')
    s = s[:a] + BLOCK + s[b:]
else:
    end = '# <<< L2 magog\n'
    i = s.index(end) + len(end)
    s = s[:i] + '\n' + BLOCK + s[i:]
tmp = F.with_suffix('.yml.tmp_l2')
tmp.write_text(s)
os.replace(tmp, F)
print('BINDING archdevil written')
