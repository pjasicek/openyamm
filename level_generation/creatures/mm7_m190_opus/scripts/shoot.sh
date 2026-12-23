#!/usr/bin/env bash
# shoot.sh <name> [views]: the candidate in work/cand (MODE= for the installed files). Shots -> review/ingame/<name>_<view>. Views: near grass dark look fight dead lod2 lod3; old* = the installed model, m406* = the town guard
P=$(realpath "$(dirname "$0")/.."); builtin cd $P; n=$1; shift
for v in ${*:-near grass dark look fight lod2 lod3}; do i="--world mm7 --ids 229,230,231"; c=${MODE---cand}; w=$v; case $v in old*) c=; w=${v#old};; m406*) c=; w=${v#m406}; i="--world mm7 --ids 403,404,405";; esac
case $w in near) a=;; grass) a="--spot grass";; dark) a="--spot dark";; look) a=--look;; face) a="--spot grass --face";; back) a="--spot grass --turn 180,120,-120";; bface) a="--spot grass --face --turn 180,90,-90";; fight) a=--fight;; walk) a="--fight --damage 45 --far 1300";; lod?) a="--lod ${w#lod}";; flod?) a="--spot grass --face --lod ${w#flod}";; blod?) a="--spot grass --face --turn 180,120,-120 --lod ${w#blod}";; esac
(python3 -B scripts/ingame.py . ${n}_$v $i $c $a 2>&1 | grep -v Traceback | tail -2 | cut -c1-250; grep -h "load failed\|refus" review/ingame/${n}_$v/game.log | head -3) & done; wait
