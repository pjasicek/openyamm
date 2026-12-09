#!/bin/bash
# One Codex image run per interior (arc6int, arc7int, arc8int), in parallel. A run whose raw/<name>.png exists is
# skipped, so a rerun resumes. Pass names to run only those.
R=/home/pjasicek/github/OpenYAMM
D=level_generation/projects/arcane_guilds/interiors
declare -A REFS=(
    [arc6int]="refs/mm6_elemall_0.5.png refs/mm6_elemfire_0.5.png"
    [arc7int]="refs/mm7_light_guild_0.5.png refs/mm7_water_guild_0.5.png refs/mm7_fire_guild_0.5.png"
    [arc8int]="refs/mm8_rsplshp_0.5.png refs/mm8_rsplshp_3.png"
)
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    names=(arc6int arc7int arc8int)
fi
mkdir -p "$R/$D/raw"
for name in "${names[@]}"; do
    if [ -f "$R/$D/raw/$name.png" ]; then
        echo "skip $name"
        continue
    fi
    images=()
    for ref in ${REFS[$name]}; do
        images+=(-i "$R/$D/$ref")
    done
    codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. Do only the row named '$name'. The attached images are its references. Save the result as $D/raw/$name.png." \
        -C "$R" -s workspace-write --add-dir ~/.codex/generated_images -o "$R/$D/raw/${name}_last_message.md" \
        "${images[@]}" < /dev/null > "$R/$D/raw/${name}_run.log" 2>&1 &
done
wait
ls "$R/$D/raw"/*.png
