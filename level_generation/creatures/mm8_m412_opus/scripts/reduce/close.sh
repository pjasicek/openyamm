#!/usr/bin/env bash
# close.sh <glb> <tag> <cutlass.glb> [levels of shadow shots] : shadows at model_shadow_quality 3 with the pirate close to the camera
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; S=$P/../mm6_lch_opus/scripts/reduce
python3 -B $S/bench.py $P $1 $2-sh --msq 3 --weapon mm8_m412_cutlass.glb=$3 --close "sword:attack:front:113:90;swordside:run:side:113:190;swordstand:stand-A:side:90:100;near:stand-A:front:130:60;nearside:stand-A:side:130:60;nearback:stand-A:back:130:110;mid:stand-A:front:260:50;midside:stand-A:side:260:50;walk:walk:front:260:50;attack:attack:front:260:60;run:run:side:260:50;dead:dead:side:200:10;far:stand-A:front:520:60;farattack:attack:side:520:60;look:look:front:260:60"
