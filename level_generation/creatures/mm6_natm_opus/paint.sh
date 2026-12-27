#!/usr/bin/env bash
# paint.sh [set ...]: painted views -> maps -> LOD0 with tiers (work/lod0.glb, work/lod_src.glb, spear and buckler in work/gear/, still without lighter levels: final.sh adds them). Given sets are projected again first.
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; C=$N/..; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"
[[ $# == 0 ]] || $N/py project.py "$@"
[[ -n ${KEEPMERGE:-} ]] || for w in Body Head Gear; do $N/py merge.py $w > $N/work/logs/merge_$w.out || exit 1; done
CAP=9 $N/py compose.py > $N/work/logs/compose.out || { tail -3 $N/work/logs/compose.out; exit 1; }
$N/py export.py | tail -3; NOCOVER=1 $PY $N/scripts/export.py $N/work/lod_src.glb | tail -1
V="$PY $C/claude_shared/region_variants.py"; mkdir -p $N/work/gear
$V $N/work/lod0_base.glb $N/work/lod0.glb $N/work/maps/ramps.json | tail -2
$V $N/work/spear_base.glb $N/work/gear/spear.glb $N/work/maps/ramps_gear.json | tail -1; $V $N/work/buckler_base.glb $N/work/gear/buckler.glb $N/work/maps/ramps_gear.json | tail -1
T="python3 -B $C/claude_shared/tier_textures.py"; M=$N/work/maps; $T $M/natm_basecolor.png $M/natm_region_mask.png $M/ramps.json $M/tier_natm > /dev/null; $T $M/natm_gear_basecolor.png $M/natm_gear_region_mask.png $M/ramps_gear.json $M/tier_natm_gear > /dev/null; for t in a b c; do for s in natm natm_gear; do mv -f $M/tier_${s}_natm_$t.png $M/tier_${s}_$t.png; done; done; ls $M | wc -l
