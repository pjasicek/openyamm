# preview textures of LOD2-3 for view.py, all tiers
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus
for l in 2 3; do python3 -B $P/../claude_shared/tier_textures.py $P/work/lod/far/lod${l}_p0_basecolor.png $P/work/lod/far/lod${l}_p0_mask.png $P/work/maps/ramps.json $P/work/lod/far/tier$l 0 > /dev/null
for t in a b c; do cp $P/work/lod/far/lod${l}_p1_basecolor.png $P/work/lod/far/tier${l}_head_m294_$t.png; done; done
