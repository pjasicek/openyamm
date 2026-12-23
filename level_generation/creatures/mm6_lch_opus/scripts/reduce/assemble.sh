#!/usr/bin/env bash
# assemble.sh <far candidate> <name> : the accepted LOD0 (doubles merged), LOD1 and shadow meshes with the far levels of <far candidate> -> cand/<name>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; C=$P/work/reduce/cand; Q=$P/work/reduce/qem
python3 -B $P/scripts/reduce/write_lod.py $C/$1/mm6_lch.glb $C/$2/mm6_lch.glb Lich --own1 --weld 25 --set 1=$Q/qof.npz:6300 --shadow 0=$Q/qs.npz:4800 1=$Q/qs.npz:3400 --merge-shadows
