#!/bin/bash
# One Codex image run per art.json entry, all in parallel (13 runs, under the 16-session limit). A run whose
# raw/<name>.png exists is skipped, so a rerun resumes. Pass names to run only those.
cd "$(dirname "$0")/../../../.." || exit 1
D=level_generation/projects/arcane_guilds/textures
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    mapfile -t names < <(python3 -I -c "import json; [print(i['name']) for i in json.load(open('$D/art.json'))]")
fi
for name in "${names[@]}"; do
    if [ -f "$D/raw/$name.png" ]; then
        echo "skip $name"
        continue
    fi
    codex exec "Follow the brief in $D/CODEX_BRIEF.md exactly. Do only the art.json entry named '$name'. The attached image is its source texture. Save the result as $D/raw/$name.png." \
        -C "$PWD" -s workspace-write --add-dir ~/.codex/generated_images -o "$D/raw/${name}_last_message.md" \
        -i "$D/refs/${name}_src.png" < /dev/null > "$D/raw/${name}_run.log" 2>&1 &
done
wait
ls "$D/raw"/*.png
