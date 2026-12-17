#!/bin/bash
# Lane M1 (2026-12-12): print the 8-char sha256 prefixes of every M1 master set (body tiers and head sets) for the
# release-stop handoff.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for fam in corrupted_angel titan monk ghoul harpy djinn storm_elemental skeleton zombie; do
    R=$C/rob_${fam}_claude/references_hd
    [ -d "$R" ] || { echo "$fam: no references_hd"; continue; }
    for sub in . tier_a tier_b tier_c head head/tier_a head/tier_b head/tier_c; do
        ls "$R/$sub"/0[0-4]_*.png > /dev/null 2>&1 || continue
        echo "$fam $sub: $(sha256sum "$R/$sub"/0[0-4]_*.png | cut -c1-8 | paste -sd' ')"
    done
done
