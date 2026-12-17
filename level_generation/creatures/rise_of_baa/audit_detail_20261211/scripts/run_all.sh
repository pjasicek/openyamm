#!/usr/bin/env bash
# Run the detail audit for every set (read-only on the projects). Optional window overrides: WIN_<set>=fx,fy
set -u
A=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/audit_detail_20261211
PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
# window search restricted to the region the question is about (feathers, skin); others: whole islands
: "${REG_archpriest:=feathers}" "${REG_devil:=skin}" "${REG_magog:=skin}" "${REG_horned_demon:=skin}"
for s in ${SETS:-archpriest devil devil_head horned_demon horned_demon_head magog spider}; do
  var="WIN_$s"; reg="REG_$s"
  if [[ -n "${!var:-}" ]]; then
    "$PY" -I "$A/scripts/detail_audit.py" "$s" --window "${!var}"
  elif [[ -n "${!reg:-}" ]]; then
    "$PY" -I "$A/scripts/detail_audit.py" "$s" --region "${!reg}"
  else
    "$PY" -I "$A/scripts/detail_audit.py" "$s"
  fi
done
