#!/usr/bin/env bash
# Lane P (Kore): a second paint of another prop's locked mesh (props.json `paint_of`), as Hesper's burnt tent: Codex repaints the
# source's five approved views (brief written by this script from the entry's identity), the source's upload and UVs
# are copied, then the 4K paint on them and finish.sh. Usage: scripts/variant.sh <prop>
set -euo pipefail
cd "$(dirname "$0")/.."
here=$(pwd); repo=$(cd ../../.. && pwd)
p=$1
src=$(python3 -c 'import json,sys; print(json.load(open("props.json"))[sys.argv[1]]["paint_of"])' "$p")
out=meshy/$p/references_hd; mkdir -p $out work/$p
if [[ ! -s $out/04_right.png ]]; then
python3 - "$p" "$src" <<'PY'
import json, sys
p, src = sys.argv[1:]
e = json.load(open('props.json'))[p]
out = f'level_generation/props/kr_kit_claude/meshy/{p}/references_hd'
srcdir = f'level_generation/props/kr_kit_claude/meshy/{src}/references_hd'
open(f'meshy/{p}/references_hd/CODEX_BRIEF.md', 'w').write(f"""# Codex brief: second state of the Kore prop "{e['title']}" ({p})

Scope: image generation only. Write ONLY into `{out}/`. Do not edit any other file, do not run builds, do not call
Meshy. Use your built-in image generation tool.

Attached inputs: the five approved model views of the intact prop, in this order: `00_three_quarter.png`,
`01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (from `{srcdir}/`).

## Deliverables (true transparent background, PNG, unresized returns)
For each input view, the SAME object from the SAME camera with the SAME silhouette, framing and scale, in its new
state: save as `00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each made from
its own input view, so the five agree). Also write `generation_runs.json` (one entry per image: prompt, input, output
path, selected flag). At most one corrective regeneration per image.

## What changes (paint only; the shape must not change)
{e['identity']}. Materials: {e['materials']}. {e.get('paint_note', 'Frost and ice are PAINTED on the existing surfaces, no new lumps, icicles or volumes: the outline stays identical.')}

## Prompt content (for every image)
A high-definition model reference of ONE game prop for 3D modelling, matching the input view exactly in shape, camera
and framing. Centred, true transparent background, no floor plane, no cast shadow, no scenery, no smoke, no steam, no
text. Even soft neutral studio light, no dramatic lighting, so the colours are the materials' own.

Checks: identical silhouette and framing to the input view; the new state as described; true transparent background.
""")
PY
images=(); for v in 00_three_quarter 01_front 02_back 03_left 04_right; do images+=(-i "$here/meshy/$src/references_hd/$v.png"); done
echo "Follow the brief in level_generation/props/kr_kit_claude/$out/CODEX_BRIEF.md exactly. The attached images are its inputs, in the order named there. Produce the images with your built-in image generation tool and save them as specified." | \
  "$repo/level_generation/creatures/claude_shared/codex_slot.sh" codex exec -s workspace-write -C "$repo" --skip-git-repo-check "${images[@]}" > $out/codex_run.log 2>&1
fi
[[ -s $out/04_right.png ]] || { echo "VARIANT $p views missing"; exit 1; }
# Wave 2: VARIANT_STOP=views stops here, so the repainted views are checked before the paid paint.
[[ ${VARIANT_STOP:-} == views ]] && { echo "VARIANT $p views ready"; exit 0; }
until [[ -s meshy/$src/upload_v1.glb && -s work/$src/upload_quality.json && -s work/$src/uv.blend ]]; do sleep 20; done
[[ ${ACCEPT_LAYOUT:-} == 1 ]] || python3 scripts/check_layout.py $src || { echo "VARIANT $p: source layout failed its gate"; exit 3; }
[[ -s meshy/$p/upload_v1.glb ]] || cp meshy/$src/upload_v1.glb meshy/$p/upload_v1.glb
for f in uv.blend uv_report.json upload_mat.glb upload_quality.json; do [[ -s work/$p/$f ]] || cp work/$src/$f work/$p/$f; done
python3 scripts/kit.py retex-request $p v1 > /dev/null
scripts/meshy_job.sh ${p}_retex_v1 retexture 10 "${p}: second paint (${src}'s locked mesh) meshy-7 4K PBR" > work/$p/retex.log 2>&1
if python3 -c 'import json,sys; sys.exit(0 if json.load(open("props.json"))[sys.argv[1]].get("chest") else 1)' $p; then
  # Wave 2 (kr_comb_chest): a chest's second paint keeps its source's lid split and AO (the same locked mesh).
  for f in chest.json ao.png; do [[ -s work/$p/$f ]] || cp work/$src/$f work/$p/$f; done
  scripts/finish_bp_chest.sh $p --from maps
else
  scripts/finish.sh $p
fi
echo "VARIANT_DONE $p"
