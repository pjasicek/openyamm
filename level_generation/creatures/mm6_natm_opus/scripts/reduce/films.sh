#!/usr/bin/env bash
# films.sh <tag> [film.py options]: all views of work/reduce/<tag>.glb (old = work/before_reduce) with the matching spear and buckler
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; t=$1; shift; G=$P/work/reduce/$t.glb; S=$P/work/reduce/mm6_natm_spear_opus.glb; [[ $t == old ]] && { G=$P/work/before_reduce/mm6_natm.glb; S=$P/work/before_reduce/mm6_natm_spear_opus.glb; }
exec "$P/../claude_shared/gltf_venv/bin/python" -W ignore -B "$P/scripts/reduce/film.py" mm6_natm "$t" "$G" weapon="$S" weapon="${S/spear/buckler}" "$@"
