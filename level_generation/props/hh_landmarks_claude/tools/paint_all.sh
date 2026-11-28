#!/bin/bash
# Codex paint-overs of a capture round, all in parallel (codex_slot.sh caps the sessions):
#   tools/paint_all.sh <round> [name ...]
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO=/home/pjasicek/github/OpenYAMM
SHOTS=$REPO/output/hesper_hive/K8/kshots/$1; shift
ART=$REPO/level_generation/projects/hesper_hive/concept/kreegfall_art
declare -A TARGET NOTES
TARGET[l07_hall_of_sins]=$ART/landmarks_b/l07_hall_of_sins.png
NOTES[l07_hall_of_sins]="The Hall of Sins, a cathedral-sized Kreegan temple: keep the steep chitin gable with the toothed pointed-arch jaw door at the top of the stair, the two great tusks arching over the gable, the horned spire behind it with the thin red beam rising from its tip, the long flesh-walled wings under chitin roofs with rib tusks rising over them, the horned corner spires and the causeway with tusk rails."
TARGET[l03_ashgate_square]=$ART/landmarks_a/l03_ashgate_square.png
NOTES[l03_ashgate_square]="Ashgate, the Kreegan war camp seen from its square: keep the low chitin palisade with tall horns leaning out round the camp, the kennel hive (a long ribbed flesh hall), the crucible chimney, the brood tents and the ichor well where they are."
TARGET[ashgate_gate]=$REPO/level_generation/projects/hesper_hive/concept/two_maps/art/war_camp.png
NOTES[ashgate_gate]="Ashgate's west gatehouse: keep the two tapering flesh towers banded with chitin and crowned with horns, the toothed bone jaw arch over the open passage, the two great tusks arching over it and the palisade running off either side."
TARGET[kennel_hive]=$ART/landmarks_a/l03_ashgate_square.png
NOTES[kennel_hive]="The kennel hive: keep the long half-round hall of red flesh under bone hoops, the chitin plates on its ridge, its rounded back and the pointed jaw portal with teeth round the jaw door at its front."
TARGET[crucible_mouth]=$ART/landmarks_a/l03_ashgate_square.png
NOTES[crucible_mouth]="The furnace mouth at the foot of the crucible chimney: keep the iron and chitin pointed portal with its glowing grate door, the chitin hood over it and the two horns curling up from its shoulders, the chimney behind it."
TARGET[derelict_close]=$ART/landmarks_b/l06_derelict.png
NOTES[derelict_close]="The Derelict: a broken pale Ancient starship hull lying on the plain and running out over the chasm's lip, its near end torn open into an octagonal corridor with a steel pressure hatch at its back, red flesh masses and vein cords grown over the near end, broken fin plates standing on its back. Keep the hull's length, taper and overhang."
TARGET[l10_gap_fort]=$ART/landmarks_c/l10_gap_fort.png
NOTES[l10_gap_fort]="The Brimstone Gap fort across the canyon: keep the curtain wall of triangular chitin plates, the two stacked faceted towers with horned crowns and glowing slits, the closed jaw gate between two great tusks, the buttress tusks along the wall and the horn fire bowls on the parapet."
TARGET[gate_mesa_ring]=$ART/landmarks_a/l01_gate_mesa.png
NOTES[gate_mesa_ring]="Gate Mesa: the pale Ancient gate ring standing on a stepped twelve-sided platform of basalt and triangular chitin plates, horn posts round its rim and chitin teeth round its lowest step. Keep the ring and the platform's tiers."
TARGET[ossuary_skull]=$ART/landmarks_b/l08_ichor_mere.png
NOTES[ossuary_skull]="The Leviathan's skull lying on the ridge, the entrance to the Ossuary: keep the long bone cranium and snout, the open mouth with its rows of teeth and the jaw door deep inside it, the dark eye socket, the chitin crest along the top and the two great horns swept back."
TARGET[gullet_throat]=$ART/d06/d06_a_throat.png
NOTES[gullet_throat]="The Gullet: a breathing throat in a mound of living flesh: keep the round lip of calm flesh with teeth round it, the bone hoops arching over the throat, the iris door at its back and the ribs rising out of the mound behind. Its inside should read as wet flesh lit from within."
TARGET[l09_clutch_fields]=$ART/landmarks_c/l09_clutch_fields.png
NOTES[l09_clutch_fields]="The Spawning Pits' mound in the Clutch Fields: keep the mound of large triangular chitin plates with its crest, the horns rising from its flanks and the bone arch round the round iris door; the egg pods and fields round it stay as they are."
TARGET[spawning_mound]=$ART/landmarks_c/l09_clutch_fields.png
NOTES[spawning_mound]="${NOTES[l09_clutch_fields]}"
NAMES=("$@")
[ ${#NAMES[@]} -eq 0 ] && NAMES=("${!TARGET[@]}")
for n in "${NAMES[@]}"; do
  cap=$(ls "$SHOTS"/*-"$n".png | head -1)
  python3 "$HERE/tools/paintover.py" "$n" "$cap" "${TARGET[$n]}" "${NOTES[$n]}" &
done
wait
