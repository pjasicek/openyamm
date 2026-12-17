#!/bin/bash
# Reviewer 2: run r2_analyse.py for the five R sets (outputs in each project's reviews/work_r2/).
set -e
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
T=$C/rob_corrupted_elf_claude/references_hd/reviews/work_r2/r2_analyse.py
python3 $T $C/rob_corrupted_elf_claude/references_hd $C/mm7_m154_claude/references_hd A:.:xm1049 B:tier_b:xm1050 C:tier_c:xm1051
python3 $T $C/rob_druid_claude/references_hd $C/mm7_m218_claude/references_hd A:.:xm1052 B:tier_b:xm1053 C:tier_c:xm1054
python3 $T $C/rob_dwarf_claude/references_hd $C/mm7_m190_claude/references_hd A:.:xm1031 B:tier_b:xm1032 C:tier_c:xm1033
python3 $T $C/rob_outlaw_claude/references_hd $C/mm6_thf_rebuild_claude/references_hd A:.:xm1208 B:tier_b:xm1209 C:tier_c:xm1210
python3 $T $C/rob_troll_claude/references_hd $C/mm8_m480_claude/references_hd A:.:xm1250 B:tier_b:xm1251 C:tier_c:xm1252
