#!/bin/bash
# Lane L1, batch 1: release the five project leases once their masters are reported.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
release() {
    python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py release --project "$C/$1" --token "$2"
    echo "release $1: exit $?"
}
release rob_devil_claude f1016558794348039f8983b6d758b134
release rob_horned_demon_claude e03c2ccd809244e38ea1fb0a421945d1
release rob_archpriest_claude 2745e3ae16a3492085449e6dc4376a12
release rob_soldier_claude d8637e410212427e831f336568bd466a
release rob_winged_priest_claude b8593fe8ca334175ab8507f272344234
