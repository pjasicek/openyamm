#!/usr/bin/env bash
# final.sh <tag>: rebuilds the lighter levels of 2026-12-25 as a candidate -> work/reduce/cand/<tag>/ (body and sword). Run it through opus_wave/heavy3.sh 12.
# The settings are the defaults of lods.py and props_glb.py; the normal build (rebuild.sh, final.sh) gives the same levels into export/.
# FROM = a folder with finished triangle lists (default work/lod); ALL=1 collapses every level anew from LOD0
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; export PROP_SET='{"Sword":"hand"}'
bash $P/scripts/reduce/build.sh $1 ${ALL:+LOD1 LOD2 LOD3 S0 S1 S2 S3}
