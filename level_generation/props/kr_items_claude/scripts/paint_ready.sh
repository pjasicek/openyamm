#!/usr/bin/env bash
# Codex paint for every prepared design (guides exist) without a painting, procedural designs only unless named:
#   scripts/paint_ready.sh [design ...]      (a Meshy design is painted only when named, after its guides are checked)
cd "$(dirname "$0")/.."
briefs=()
if [[ $# -gt 0 ]]; then names=("$@"); else
  names=(); for g in codex_tex/*/guide_top.png; do d=$(basename "$(dirname "$g")")
    python3 -c "import json,sys; sys.exit(0 if json.load(open('designs.json'))['$d'].get('geometry') == 'procedural' else 1)" && names+=("$d"); done
fi
for d in "${names[@]}"; do
  [[ -f codex_tex/$d/guide_top.png ]] || continue
  [[ -f codex_tex/$d/CODEX_BRIEF_paint.md ]] || python3 -I scripts/hhitem.py paint-brief "$d" > /dev/null
  compgen -G "codex_tex/$d/paint*_raw_v*.png" > /dev/null || briefs+=("codex_tex/$d/CODEX_BRIEF_paint.md")
done
[[ ${#briefs[@]} -gt 0 ]] && python3 -I scripts/hhitem.py codex "${briefs[@]}"
echo "PAINT_READY ${#briefs[@]}"
