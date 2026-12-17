#!/usr/bin/env bash
# Lane B2 (T->R): the serpentfly's candidate from four paints: body a and c (Dfly prim 0, texpass.json, layout
# uv_rob3) and wings wa and wc (Dfly prim 1, its own image, TEXPASS=texpass_wing.json, layout uv_wing1).
#   regions and ramps: b2_ramps.sh for the body (B on A's ramps), b2_regions.py per wing paint with the wing config
#   and b2_tier_ramps.py for the wing grade notes (scripts/tier_wa.json, tier_wc.json on their own paints) and the
#   colour-only wing skin b (scripts/tier_wb.json on wa) -> finals (gutter fill last) for both sets -> body apply.py ->
#   wing apply.py (TEXPASS=texpass_wing.json) -> l6_add_tiers.py with heads=a:wa,b:wa,c:wc (the second primitive's
#   per-skin maps) -> b2_wing_ramps.py (the wings' own ramps) -> export/rob_serpentfly.glb.
# Far LODs afterwards: l6_lod.sh serpentfly (through heavyslot).
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/rise_of_baa/lanes/b2
f=serpentfly
P=$C/rob_${f}_claude
OUT=$P/export/rob_$f.glb
mkdir -p "$P/export" "$P/work/before"
bash "$B/b2_ramps.sh" "$f" "a c" a a c | grep -v region_mask | cut -c1-160
for p in wa wc; do TEXPASS=texpass_wing.json python3 "$B/b2_regions.py" "$f" "$p" | tail -n 1; done
for p in wa wc; do
  if [[ -f $P/scripts/tier_$p.json ]]; then python3 "$B/b2_tier_ramps.py" "$f" "$p" "$p" | cut -c1-160; fi
done
if [[ -f $P/scripts/tier_wb.json ]]; then python3 "$B/b2_tier_ramps.py" "$f" wb wa | cut -c1-160; fi
python3 "$B/b2_finalize.py" "$f" a c | tail -n 1
TEXPASS=texpass_wing.json python3 "$B/b2_finalize.py" "$f" wa wc | tail -n 1
python3 "$P/scripts/apply.py" "$P/work/before_texpass/mm9_dfly.glb" "$P/textures/rob_a_final" \
    "$P/work/applied_body.glb" | tail -n 3
TEXPASS=texpass_wing.json python3 "$P/scripts/apply.py" "$P/work/applied_body.glb" "$P/textures/rob_wa_final" \
    "$P/work/applied.glb" | tail -n 3
python3 "$S/l6_add_tiers.py" "$f" "$P/work/applied.glb" "$P/work/tiers0.glb" a=a b=a c=c heads=a:wa,b:wa,c:wc \
    headprefix=rob
python3 "$B/b2_wing_ramps.py" "$f" "$P/work/tiers0.glb" "$P/work/tiers.glb" a=wa b=wa c=wc
cp "$P/work/tiers.glb" "$OUT.tmp"
mv "$OUT.tmp" "$OUT"
sha256sum "$OUT"
