#!/bin/bash
# Reviewer 1: run the prep for the five R sets.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rob_corrupted_elf_claude/references_hd/reviews/work_r1/r1_review_prep.py
run() {
    echo "===== $1"
    python3 "$S" "$C/$1" "$C/$2/references_hd" "$3" "$4" "$5"
    cp "$S" "$C/$1/references_hd/reviews/work_r1/" 2>/dev/null || true
}
run rob_corrupted_elf_claude mm7_m154_claude xm1049 xm1050 xm1051
run rob_druid_claude mm7_m218_claude xm1052 xm1053 xm1054
run rob_dwarf_claude mm7_m190_claude xm1031 xm1032 xm1033
run rob_outlaw_claude mm6_thf_rebuild_claude xm1208 xm1209 xm1210
run rob_troll_claude mm8_m480_claude xm1250 xm1251 xm1252
