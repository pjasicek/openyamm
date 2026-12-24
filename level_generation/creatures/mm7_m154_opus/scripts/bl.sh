#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m154_opus/work/tmp
# (HERE=1: on this PC at once) bl.sh "<step>" ...: chain.sh on the second machine; here through heavy3.sh when that is full. Separate independent chains with "--": they run side by side.
D=$(dirname "$(realpath "$0")"); W=$D/../../opus_wave; cd "$D/.." || exit 1
one() { [[ -n ${HERE:-} ]] && { "$W/heavy3.sh" 6 env TAIL="${TAIL:-12}" bash "$D/chain.sh" "$@"; return $?; }; for ((n = 0; n < 300; n++)); do CAP=${CAP:-4} "$W/on_server.sh" env TAIL="${TAIL:-12}" bash "$D/chain.sh" "$@" 2> >(grep -v "server busy" >&2); c=$?; [[ $c != 75 ]] && return $c; sleep 5; done; echo "(server full, here)"; "$W/heavy3.sh" "${CAP:-6}" bash "$D/chain.sh" "$@"; }
sleep 4      # the second machine sees an edited file a few seconds late
r=0; p=(); a=(); for x in "$@" --; do if [[ $x == -- ]]; then [[ ${#a[@]} -gt 0 ]] && { one "${a[@]}" & p+=($!); a=(); }; else a+=("$x"); fi; done
for x in "${p[@]}"; do wait "$x" || r=1; done; exit $r
