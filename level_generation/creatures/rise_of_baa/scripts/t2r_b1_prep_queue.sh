#!/usr/bin/env bash
# T -> R phase, lane B1: the masters-free prep of each family, one heavy job at a time: body layout + gate
# (t2r_b1_uv.sh), body AO at 2048 (l6_ao.sh -> textures/tp_ao_2k.png), and where texpass_head.json exists the 1K head
# layout + head AO (l6_head_layout.sh) with its texture_quality gate. Every step skips what exists (layouts are locked).
# Usage: t2r_b1_prep_queue.sh <family> [...]
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
for f in "$@"; do
  P=$C/rob_${f}_claude
  tok=$(awk '{print $5}' "$P/work/before_t2r/lease_t2r.txt")
  echo "######## $f $(date +%H:%M:%S)"
  bash "$S/t2r_b1_uv.sh" "$f"
  [[ -f "$P/work/uv_rob1.npz" ]] || { echo "$f: no body layout, stop"; continue; }
  bash "$S/l6_ao.sh" "$f:$tok"
  if [[ -f "$P/texpass_head.json" ]]; then
    echo "== $f: head layout $(date +%H:%M:%S)"
    bash "$S/l6_head_layout.sh" "$f" "$tok"
    if [[ -f "$P/texturing/uv_head1_body_upload.glb" ]]; then
      python3 "$C/uv_research_20261111/scripts/layout/glb_add_material.py" "$P/texturing/uv_head1_body_upload.glb" \
          "$P/review/uv_t2r/uv_head1_upload_mat.glb" --size 1024 > /dev/null
      python3 "$C/claude_shared/texture_quality.py" "$P/review/uv_t2r/uv_head1_upload_mat.glb" \
          --json "$P/review/uv_t2r/texq_uv_head1.json" --heatmap "$P/review/uv_t2r/uv_head1" \
          | tee "$P/review/uv_t2r/texq_uv_head1.txt"
    fi
  fi
  echo "######## $f done $(date +%H:%M:%S)"
done
