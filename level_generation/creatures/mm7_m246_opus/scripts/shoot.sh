#!/usr/bin/env bash
# shoot.sh <name> [views]: MODE= bash shoot.sh ...: the installed files; without MODE= the candidate in work/cand. Shots -> review/ingame/<name>_<view>. Views: near grass dark look fight dead lod2 lod3; old* = the model before the install (work/before_install), m406* = the town guard
P=$(realpath "$(dirname "$0")/.."); builtin cd $P; n=$1; shift
for v in ${*:-near grass dark look fight lod2 lod3}; do i="--world mm7 --ids 271,272,273"; c=${MODE---cand}; w=$v; case $v in old*) c=--old; w=${v#old};; m406*) c=; w=${v#m406}; i="--world mm7 --ids 403,404,405";; esac
case $w in near) a=;; grass) a="--spot grass";; dark) a="--spot dark";; look) a=--look;; fight) a=--fight;; dead) a=--dead;; lod*) a="--lod ${w#lod}";; esac
(python3 -B scripts/ingame.py . ${n}_$v $i $c $a 2>&1 | grep -v Traceback | tail -2 | cut -c1-250; grep -h "load failed\|refus" review/ingame/${n}_$v/game.log | head -3) & done; wait
