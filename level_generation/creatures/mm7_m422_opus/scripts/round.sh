#!/usr/bin/env bash
# round.sh <name> [build step ...]: build, cook, shoot
S=$(dirname "$(realpath "$0")"); n=$1; shift; "$S/../../opus_wave/heavy3.sh" 10 bash $S/build.sh "$@" && bash $S/candidate.sh | grep -v oytex && bash $S/shoot.sh $n
