#!/bin/bash
# Lane L1, 2026-12-11: the coordinator's second fix queue (items 7 and 9-13), Codex part: region repaints of areas
# marked magenta (raw/conform_gaps_<view>, by conform_to_base.py or l1_mark_region.py) and free edits
# (l1_fix_edit.sh), one job per folder and kind, in parallel through the shared Codex slots.
set -u
C=level_generation/creatures
S=/home/pjasicek/github/OpenYAMM/$C/rise_of_baa/scripts
RE=$S/l1_region_edit.sh
FE=$S/l1_fix_edit.sh
EL=$C/rob_corrupted_elf_claude/references_hd
DR=$C/rob_druid_claude/references_hd
OL=$C/rob_outlaw_claude/references_hd
RC=$C/rob_recruit_claude/references_hd
DW=$C/rob_dwarf_claude/references_hd/tier_c
GO=$C/rob_gorgon_claude/references_hd/tier_c
q() { "$@" > /dev/null 2>&1 & }

# 9. corrupted elf
q bash $RE rob_corrupted_elf_claude . fix2 $EL/03_left.png \
  "01_front.png|two curved horn shapes and a tall centre spike on top of his head: paint them as his BLOND HAIR, styled up into stiff swept tufts that fill each shape exactly (as his hair does in the reference side view), not helmet, not horn material." \
  "02_back.png|two curved horn shapes and a tall centre spike on top of his head, seen from behind: paint them as his BLOND HAIR, styled up into stiff swept tufts that fill each shape exactly (as in the reference side view)."
q bash $FE rob_corrupted_elf_claude tier_b fix2 "$EL/tier_b/01_front.png;$EL/tier_b/04_right.png" \
  "00_three_quarter.png|The crimson hood's printed pattern must be the ROUND GOLD MEDALLIONS of references 01_front and 04_right (same size and spacing), not the paisley teardrops painted here. Same crimson cloth, folds, horns and outline; nothing else changes." \
  "02_back.png|The crimson hood's printed pattern must be the ROUND GOLD MEDALLIONS of references 01_front and 04_right (same size and spacing), not the paisley teardrops painted here. Same crimson cloth, folds, horns and outline; nothing else changes."
q bash $RE rob_corrupted_elf_claude tier_b fix2 $EL/tier_b/00_three_quarter.png \
  "03_left.png|the tip of the hood's tall centre spike: crimson hood cloth with the gold medallion print, continuing the spike below it to a point."
q bash $RE rob_corrupted_elf_claude tier_c fix2 $EL/tier_c/04_right.png \
  "01_front.png|the hood's tall centre spike: a pointed spike of the same dark green felt hood cloth rising between the two horns, as on the hood in the reference." \
  "02_back.png|the hood's tall centre spike seen from behind: a pointed spike of the same dark green felt hood cloth rising between the two horns." \
  "03_left.png|the hood's tall centre spike seen from the side: a pointed spike of the same dark green felt hood cloth, as in the reference (the other side view)."
q bash $FE rob_corrupted_elf_claude tier_c fix2 "$EL/tier_c/02_back.png;$EL/tier_c/03_left.png" \
  "00_three_quarter.png|The quiver on his back must be the soft brushed BROWN SUEDE of references 02_back and 03_left (same material all over), not smooth leather. Same shape and arrows; nothing else changes." \
  "01_front.png|The quiver top behind his shoulder must be the soft brushed BROWN SUEDE of references 02_back and 03_left, not smooth leather. Same shape and arrows; nothing else changes."

# 10. druid: the hip pouch, and tier C's shorts and sprigs
for t in . tier_b; do
  q bash $RE rob_druid_claude $t fix2 $DR/$t/00_three_quarter.png \
    "01_front.png|a small BROWN LEATHER BELT POUCH hanging from the belt on his right hip (stitched flap with a brass stud), filling the magenta shape exactly, as the pouch in the reference." \
    "02_back.png|a small BROWN LEATHER BELT POUCH hanging from the belt on his right hip, seen from behind, filling the magenta shape exactly, as the pouch in the reference." \
    "04_right.png|a small BROWN LEATHER BELT POUCH hanging from the belt on his right hip, seen from the side (stitched flap with a brass stud), filling the magenta shape exactly, as in the reference."
done
q bash $FE rob_druid_claude tier_c fix2 "$C/mm7_m218_claude/references_hd/01_front.png;$DR/tier_c/00_three_quarter.png" \
  "00_three_quarter.png|(1) Below the belt he wears close-fitting BROWN LEATHER SHORTS (mid-thigh length, same tooled brown leather as his vest) with the ragged leather flaps hanging over them; NO bare upper thighs under a skirt. (2) The sprigs on his head: all leaves the same dark bronze-brown. Nothing else changes; same outline." \
  "01_front.png|(1) Below the belt: close-fitting BROWN LEATHER SHORTS to mid-thigh, same leather as the vest, the ragged flaps over them; no bare upper thighs. (2) Sprig leaves on the head all dark bronze-brown as in 00. Nothing else changes." \
  "02_back.png|(1) Below the belt: close-fitting BROWN LEATHER SHORTS to mid-thigh seen from behind, the ragged flaps over them; no bare upper thighs or buttocks. (2) Sprig leaves all dark bronze-brown as in 00. Nothing else changes." \
  "03_left.png|(1) Below the belt: close-fitting BROWN LEATHER SHORTS to mid-thigh seen from the side, the ragged flaps over them; no bare upper thigh. (2) Sprig leaves all dark bronze-brown as in 00. Nothing else changes." \
  "04_right.png|(1) Below the belt: close-fitting BROWN LEATHER SHORTS to mid-thigh seen from the side, the ragged flaps over them; no bare upper thigh. (2) Sprig leaves all dark bronze-brown as in 00. Nothing else changes."

# 11. outlaw: the cloak closed down the right side in 04; tier C's gloves in 02
OB=$C/mm6_thf_rebuild_claude/references_hd/04_right.png
q bash $FE rob_outlaw_claude . fix2 "$OB" \
  "04_right.png|The long cloak is CLOSED down this side (as on the reference, the base model): paint the cloak's outer cloth, same green wool with its dark patches, over the gap where his grey arm and torso show, from the shoulder down to the hem; only his hand shows at the cloak's front edge. Same outline; nothing else changes."
q bash $FE rob_outlaw_claude tier_b fix2 "$OB" \
  "04_right.png|The long cloak is CLOSED down this side (as on the reference, the base model): paint the cloak's outer cloth, same brown wool, over the gap where his tunic, arm and bracer show, from the shoulder down to the hem; only his hand shows at the cloak's front edge. Same outline; nothing else changes."
q bash $FE rob_outlaw_claude tier_c fix2 "$OB;$OL/tier_c/01_front.png" \
  "04_right.png|The long black cloak is CLOSED down this side (as on the first reference, the base model): paint the cloak's outer cloth, same black wool, over the gap where his black leather arm and torso show, from the shoulder down to the hem; only his gloved hand shows at the cloak's front edge. Same outline; nothing else changes." \
  "02_back.png|His two hands must wear the BLACK LEATHER GLOVES of reference 01_front (no bare skin on the hands). Nothing else changes."

# 12. gorgon C: the tail's back
q bash $FE rob_gorgon_claude tier_c fix2 "$GO/03_left.png;$GO/04_right.png" \
  "02_back.png|This view is from BEHIND: the tail's back must be the GREY-GREEN BACK SCALES of 03_left and 04_right all the way from the bead belt down to the gold rings; the tan belly plates painted down the middle belong to the belly side and are not visible from behind. Same outline, rings and everything above the belt unchanged."

# 13. dwarf C: the fit-line seam
q bash $RE rob_dwarf_claude tier_c fix2 $DW/00_three_quarter.png \
  "01_front.png|thin bands across his long white hair beside the face: continue the hair strands and braids straight through from above to below, with no step." \
  "02_back.png|a thin band across the back of his head: continue the white hair strands and the two ears through from above to below, with no step or cut." \
  "03_left.png|a thin band across the back of his white hair: continue the strands through, no step." \
  "04_right.png|a thin band across the back of his white hair: continue the strands through, no step."

# 7. recruit B/C: the neck band as tier A's leather neck wrap
q bash $RE rob_recruit_claude tier_b fix2 $RC/01_front.png \
  "00_three_quarter.png|a high band around his neck: the BROWN LEATHER NECK WRAP of the reference (soft brown leather wound round the neck, like a high collar)." \
  "01_front.png|a high band around his neck: the BROWN LEATHER NECK WRAP of the reference." \
  "02_back.png|a high band around his neck seen from behind, under the ponytail: the BROWN LEATHER NECK WRAP of the reference." \
  "03_left.png|a high band around his neck seen from the side: the BROWN LEATHER NECK WRAP of the reference." \
  "04_right.png|a high band around his neck seen from the side: the BROWN LEATHER NECK WRAP of the reference."
q bash $RE rob_recruit_claude tier_c fix2 $RC/01_front.png \
  "00_three_quarter.png|a high band around his neck: the BROWN LEATHER NECK WRAP of the reference (soft brown leather wound round the neck, like a high collar)." \
  "01_front.png|a high band around his neck: the BROWN LEATHER NECK WRAP of the reference." \
  "03_left.png|a high band around his neck seen from the side: the BROWN LEATHER NECK WRAP of the reference." \
  "04_right.png|a high band around his neck seen from the side: the BROWN LEATHER NECK WRAP of the reference."
wait
echo "fix round 2 codex done"
