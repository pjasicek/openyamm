#!/usr/bin/env bash
# Lane CV: the checks after the builds that carry CV's engine change (lane LW builds build-hesper and build/;
# lanes/CV.md), then CV's own install, the final captures, the release scenarios, the Hesper suite and the review page.
# Stops at the first failure up to the install; the release scenarios and the suite only report.
#   lanes/CV/finish.sh [game binary]   (default output/hesper_hive/LW/openyamm.new, the LW build's game binary)
# It first waits until that binary, build-hesper's unit tests and build/game/openyamm all know the SparesParty flag
# (an older binary cannot load CV's object table). Every run writes a fresh folder output/hesper_hive/CV/checks/<stamp>/.
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
cd "$REPO"
PROJECT=level_generation/projects/hesper_hive
OUT=output/hesper_hive/CV
GAME_ARG="${1:-output/hesper_hive/LW/openyamm.new}"
for binary in "$GAME_ARG" build-hesper/tests/openyamm_unit_tests build/game/openyamm; do
  until [ -f "$binary" ] && grep -q SparesParty "$binary"; do sleep 60; done
done
GAME=$(realpath "$GAME_ARG")
CHECKS="$OUT/checks/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$CHECKS"
SUMMARY="$CHECKS/summary.txt"
echo "game: $GAME ($(stat -c %y "$GAME")); build/: $(stat -c %y build/game/openyamm)" | tee "$SUMMARY"

# 1. Unit tests: the SparesParty test, the area-impact and BlastBlaster tests.
build-hesper/tests/openyamm_unit_tests --test-case='*SparesParty*,*projectile area impact*,*BlastBlaster*' \
  > "$CHECKS/unit.log" 2>&1
tail -3 "$CHECKS/unit.log" | tee -a "$SUMMARY"

# 2. The party-safe and the cannon scenarios on the private root (assets_dev + CV's world files).
for scenario in cv_cannon_spares_party kl_blaster_cannon; do
  run="$CHECKS/$scenario"; mkdir -p "$run/user"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/$PROJECT/tools/slot.sh" 6 timeout 1800 "$GAME" \
      --asset-root "$REPO/$OUT/proot" --user-data "$run/user" \
      --headless-run-scenario "$REPO/$PROJECT/tests/$scenario.yml" ) > "$run.log" 2>&1
  echo "$scenario exit 0" | tee -a "$SUMMARY"
done

# 3. Install CV's own files only (copy and rename; never a full build.py sync, which would push other lanes' pending
#    files); install.py then checks that build.py --check lists no CV file.
flock output/hesper_hive/world_install.lock python3 "$PROJECT/lanes/CV/install.py" | tee "$CHECKS/install.txt"

# 4. Final captures with the same binary on the shared root, into a fresh folder, then the review page.
AFTER="$OUT/captures/after_$(date +%H%M%S)"
CV_GAME="$GAME" "$PROJECT/lanes/CV/run.sh" "$AFTER" outdoor indoor
echo "after captures: $AFTER" | tee -a "$SUMMARY"
python3 "$PROJECT/lanes/CV/make_review.py" --after "$AFTER" --result "$SUMMARY"

# 5. Release scenarios on plain assets_dev, then the Hesper suite on the shared root (reported, not fatal).
while read -r scenario; do
  case "$scenario" in ''|'#'*) continue ;; esac
  name=$(echo "$scenario" | tr '/' '_' | sed 's/\.yml$//'); run="$CHECKS/release_$name"; mkdir -p "$run/user"
  if ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/$PROJECT/tools/slot.sh" 6 timeout 1800 "$GAME" \
      --asset-root "$REPO/assets_dev" --user-data "$run/user" \
      --headless-run-scenario "$REPO/tests/scenarios/$scenario" ) > "$run.log" 2>&1; then
    echo "release $scenario exit 0" | tee -a "$SUMMARY"
  else
    echo "release $scenario FAILED" | tee -a "$SUMMARY"
  fi
done < tests/scenarios/release/scenarios.txt
ES_SUITE="CV_suite_$(date +%H%M%S)" "$PROJECT/lanes/ES/hesper_suite.sh" "$GAME" > "$CHECKS/suite.txt" 2>&1 || true
tail -1 "$CHECKS/suite.txt" | tee -a "$SUMMARY"
python3 "$PROJECT/lanes/CV/make_review.py" --after "$AFTER" --result "$SUMMARY"
