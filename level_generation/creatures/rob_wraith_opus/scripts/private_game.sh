set -eu
R=/home/pjasicek/github/OpenYAMM
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wraith_opus/work/private_game
if test -f "$G/.complete"; then exit 0; fi
mkdir "$G"
mkdir -p "$G/assets/worlds"
cp -p "$R/build/game/openyamm" "$R/settings.ini" "$R/tools/run_game.py" "$G/"
for part in engine worlds/mm6 worlds/mm7 worlds/mm8
do
    cp -al "$R/assets_dev/$part" "$G/assets/$part"
    find "$R/assets_dev/$part" -type f \( -name '*.yml' -o -name '*.txt' -o -name '*.lua' -o -name 'rob_wraith*' -o -name 'mm7_m430*' \) -printf '%P\0' | rsync -aI --from0 --files-from=- "$R/assets_dev/$part/" "$G/assets/$part/"
done
test "$(stat -c %h "$G/assets/engine/layers/rise_of_baa/actors.yml")" -eq 1
touch "$G/.complete"
