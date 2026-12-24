#!/usr/bin/env bash
# final.sh [tag]: builds the reduced body of 2026-12-24 in one go -> work/reduce/cand/<tag>/mm7_m218.glb. Needs work/lod (the heavier levels of the first install: LOD1 takes its head from there); LOD2 runs to the 2,030 faces of the first install, then head and hands are locked
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus
LODNAMES="LOD1 LOD2 LOD3 S0 S2 S3" LODVINES=3 LODSTAY=1 LODHEAD=work/lod exec bash "$P/scripts/reduce/build.sh" "${1:-final}" '{"LOD1":[4400,440,1.24],"LOD2":[1640,232,1.70],"LOD3":[880,108,2.34],"S0":[1040,100,2.4],"S2":[620,64,2.8],"S3":[370,44,3.2]}'
