#!/usr/bin/env bash
# rebuild.sh <name> [fit]: the reduced pirate from the heavy one -> work/reduce/cand/<name>/mm8_m412.glb and mm8_m412_cutlass.glb. Heavy = work/reduce/before/source_*.glb (LOD0/LOD1 as before the reduction) and work/lod/lods.glb.
# LOD0 stays. LOD1 = body 3,200 + head 1,700 collapsed from LOD0. LOD2/LOD3 = plans/i.sh through build_far.py, own bake. No points are moved afterwards (fit.py): tried on every level, the switch LOD2 to LOD3 got worse (15.8 against 14.7). Shadows: outline shapes for LOD0/LOD1, colour shape for LOD2/LOD3, doubles merged.
# Second argument fit: take the far bake that is there. Installs nothing.
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m412_opus; S=$P/scripts/reduce; W=$P/work/reduce; Q=$W/qem; D=$W/cand/$1; L=$C/mm6_lch_opus/scripts/reduce; V=$C/lod_repair_claude/venv/bin/python; O=$W/before/source_mm8_m412.glb; X=$W/before/source_mm8_m412_cutlass.glb; mkdir -p $D $Q $W/tmp $W/weapon; export OPENBLAS_NUM_THREADS=2 TMPDIR=$W/tmp
bash $S/far.sh i ${2:-}
$V -B $S/pweights.py $O lod1 $Q/w_b.npz '{"only":0}' > /dev/null; $V -B $L/qem.py $O Pirate $Q/qb.npz 3200 --weights $Q/w_b.npz 2> /dev/null
$V -B $S/pweights.py $O lod1 $Q/w_h0.npz '{"only":1,"w":{"Scarf":9,"Moustache":7,"Patch":4,"Skin":2.5,"Strap":3,"Earring":3},"lock":["Eye"]}' > /dev/null; $V -B $L/qem.py $O Pirate $Q/h0.npz 1700 --weights $Q/w_h0.npz 2> /dev/null
$V -B $S/pweights.py $O shadow $Q/w_shadow.npz > /dev/null; $V -B $L/qem.py $O Pirate_LOD1 $Q/qs.npz 2800,2400 --weights $Q/w_shadow.npz
python3 -B $S/lod1.py $W/cand/i/mm8_m412.glb $D/plain.glb $Q/qb.npz:3200 $Q/h0.npz:1700 $Q/qs.npz:2800 $Q/qs.npz:2400
python3 -B $C/opus_wave/merge_shadow_doubles.py $D/plain.glb $D/mm8_m412.glb
cat > $W/weapon/plan.json <<'J'
{"1": {"0": 80, "1": 64, "2": 48, "3": 40, "4": 40}, "2": {"0": 40, "1": 28, "2": 20, "3": 20, "4": 16}, "3": {"0": 16, "1": 10, "2": 8, "3": 10, "4": 8}}
J
/snap/bin/blender --background --factory-startup --threads 4 --python $C/mm7_m246_opus/scripts/reduce/weapon.py -- $X $W/weapon/plan.json $W/weapon/a.glb 2>&1 | grep "LEVEL\|Error"
python3 -B $S/sword_normals.py $W/weapon/a.glb $W/weapon/b.glb 65; python3 -B $S/sword_near.py skin $X $W/weapon/skin.glb; $V -B $L/qem.py $W/weapon/skin.glb Sword $W/weapon/near.npz 100 --guard 2,15,2; python3 -B $S/sword_near.py put $W/weapon/b.glb $D/mm8_m412_cutlass.glb 0=$W/weapon/near.npz:100
sha256sum $D/mm8_m412.glb $D/mm8_m412_cutlass.glb
