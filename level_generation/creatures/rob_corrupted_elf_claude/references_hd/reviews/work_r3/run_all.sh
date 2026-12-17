#!/bin/bash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
run() {
    python3 "$C/$1/references_hd/reviews/work_r3/r3_tool.py" "$C/$1" "$C/$2/references_hd" "$3" "$4" "$5" \
        > "$C/$1/references_hd/reviews/work_r3/metrics.txt" 2>&1
    echo "== $1"
    grep -v '^    ' "$C/$1/references_hd/reviews/work_r3/metrics.txt"
}
run rob_corrupted_elf_claude mm7_m154_claude xm1049 xm1050 xm1051
run rob_druid_claude mm7_m218_claude xm1052 xm1053 xm1054
run rob_dwarf_claude mm7_m190_claude xm1031 xm1032 xm1033
run rob_outlaw_claude mm6_thf_rebuild_claude xm1208 xm1209 xm1210
run rob_troll_claude mm8_m480_claude xm1250 xm1251 xm1252
