#!/usr/bin/env bash
# Grip fixes: handle radius profiles of the props to re-grip (prop_profile.py, 1 cm slabs near the socket origin).
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
for p in worlds/mm7/models/mm7_m430_dagger.glb worlds/mm7/models/mm7_m461_club.glb worlds/mm7/models/mm7_m150_sword.glb \
         worlds/mm6/models/mm6_kni_sword.glb worlds/mm7/models/mm7_m438_forearm.glb; do
    echo "== $p"
    "$G" "$S/prop_profile.py" "$repo/assets_source/$p" 0.12 | head -40
done
