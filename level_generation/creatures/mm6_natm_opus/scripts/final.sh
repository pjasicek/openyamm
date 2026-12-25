#!/usr/bin/env bash
# final.sh: the three game files in work/final/: work/lod/lods.glb (LODs, cloth of STOP B) + the calm cloth of work/calm/clips.npz + the second clip names Walking and Running; spear and buckler of work/gear/ + their LOD1 to LOD3. Copy them to ready/ and export/ by hand once accepted. A minute, no heavy job.
set -euo pipefail; N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; C=$N/..; V="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; O=$N/work/final; mkdir -p $O $N/work/tmp
$V $N/scripts/swap_clips.py $N/work/calm/clips.npz $N/work/lod/lods.glb $N/work/tmp/final1.glb | cut -c1-80
$V $C/claude_shared/add_clip_alias.py $N/work/tmp/final1.glb $N/work/tmp/final2.glb Walk2 Walking; $V $C/claude_shared/add_clip_alias.py $N/work/tmp/final2.glb $O/mm6_natm.glb Jog Running
for k in spear buckler; do $V $N/scripts/reduce/gear_lods.py $k $N/work/gear/$k.glb $O/mm6_natm_${k}_opus.glb | tail -1; done; sha256sum $O/*.glb
