#!/usr/bin/env bash
# A1's regression set at a Xeen merge point (devdocs/xeen/lanes/A1.md): the unit and runtime tests, MM6-MM9 start,
# map change, save, load and Town Portal, and the release scenarios, on the Xeen build tree. Two scenarios at a time.
#   tools/xeen/regressions.sh [game binary] [unit test binary]
# Prints one line per check and the failed ones' logs; exits non-zero when any fails. Logs stay in the folder printed
# at the end (a fresh temporary one).
set -uo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
game="${1:-$root/build-xeen/game/openyamm}"
tests="${2:-$root/build-xeen/tests/openyamm_unit_tests}"
runtime_tests="$(dirname "$tests")/openyamm_runtime_tests"
logs="$(mktemp -d "${TMPDIR:-/tmp}/xeen_regressions.XXXXXX")"
failed=0

scenarios=(
    tests/scenarios/worlds/mm7_roundtrip.yml
    tests/scenarios/worlds/mm8_roundtrip.yml
    tests/scenarios/worlds/mm9_roundtrip.yml
    tests/scenarios/mm9/mm9_no_teleport_maps.yml
    tests/scenarios/npcs/placed_npc_actor_outdoors.yml
    tests/scenarios/mm6/same_map_boat_closes_dialog.yml
    tests/scenarios/xeen/d4_same_map_ferry.yml
    tests/scenarios/xeen/d6_ambrose_flight.yml
    tests/scenarios/xeen/dd12_plate_after_load.yml
    devdocs/xeen/briefs/x2/L4/playtest_lake_dragons_leash.yml
    tests/scenarios/xeen/x2_fall_damage.yml
    tests/scenarios/xeen/dd17_belt_forward_held.yml
    tests/scenarios/equip_carried_item.yml
    tests/scenarios/mm7/hidden_monsters_not_killed.yml
    tests/scenarios/mm7/wine_cellar_vampire_leave.yml
    tests/scenarios/mm6/given_item_full_packs.yml
    tests/scenarios/xeen/given_item_held_kept.yml
    tests/scenarios/xeen/given_item_waiting_saved.yml
    tests/scenarios/mm7/magical_age_survives_rest.yml
    tests/scenarios/mm8/garrote_gorge_dragons_quest.yml
    tests/scenarios/xeen/loot_chest_closes.yml
    tests/scenarios/xeen/house_proprietor_once.yml
    tests/scenarios/xeen/shop_stock.yml
    tests/scenarios/xeen/key_npcs_unkillable.yml
    tests/scenarios/mm6/air_elemental_launch_height.yml
    tests/scenarios/xeen/x6_warzone_entrance.yml
    tests/scenarios/xeen/x6_cove_worms_pursue.yml
    tests/scenarios/xeen/d4_octopods_shore.yml
    tests/scenarios/xeen/p4_octopods_walks.yml
    tests/scenarios/xeen/dd15_lift_reload.yml
    tests/scenarios/xeen/fd04_rotating_door_reload.yml
    tests/scenarios/xeen/mirror_states.yml
    tests/scenarios/xeen/dd25_save_free_in_town.yml
    tests/scenarios/xeen/dd06_spirit_lash_reach.yml
    tests/scenarios/xeen/outdoor_hidden_face_not_used.yml
    tests/scenarios/xeen/d2_great_tree_roots_walk.yml
    tests/scenarios/xeen/d3_stalls_sell_their_names.yml
    tests/scenarios/rulesets/maw_save_food_refund.yml
    tests/scenarios/xeen/fixture_corner_dd12_sconce.yml
    tests/scenarios/xeen/fixture_corner_xd12_torch.yml
    tests/scenarios/mm6/fixture_corner_6d06_torch.yml
    tests/scenarios/mm6/outdoor_actor_tree_oute3.yml
    tests/scenarios/xeen/outdoor_actor_d2_mushrooms.yml
)
while read -r line; do
    [ -n "$line" ] && scenarios+=("tests/scenarios/$line")
done < "$root/tests/scenarios/release/scenarios.txt"

if "$tests" > "$logs/unit_tests.log" 2>&1; then
    echo "PASS unit tests"
else
    echo "FAIL unit tests ($(grep -c 'TEST CASE:' "$logs/unit_tests.log") cases): $logs/unit_tests.log"
    grep -A3 'TEST CASE:' "$logs/unit_tests.log" | head -20
    failed=1
fi

# The world-facing runtime tests (the whole runtime suite crashes in "quick cast attacks instead ..." in build/ too).
if "$runtime_tests" --test-case='dimensional travel*,town portal*' > "$logs/runtime_tests.log" 2>&1; then
    echo "PASS runtime tests"
else
    echo "FAIL runtime tests: $logs/runtime_tests.log"
    grep -A3 'TEST CASE:' "$logs/runtime_tests.log" | head -20
    failed=1
fi

run_scenario()
{
    local scenario="$1"
    local name
    name="$(basename "$scenario" .yml)"
    mkdir -p "$logs/$name"
    if timeout 900 "$game" --user-data "$logs/$name" --headless-run-scenario "$root/$scenario" \
        --scenario-quiet --scenario-no-color > "$logs/$name.log" 2>&1; then
        echo "PASS $scenario"
    else
        echo "FAIL $scenario: $logs/$name.log"
        return 1
    fi
}

pids=()
for scenario in "${scenarios[@]}"; do
    run_scenario "$scenario" &
    pids+=($!)
    if [ "${#pids[@]}" -ge 2 ]; then
        wait "${pids[0]}" || failed=1
        pids=("${pids[@]:1}")
    fi
done
for pid in "${pids[@]}"; do
    wait "$pid" || failed=1
done

# Decision D-44: every world's model paths lie in engine/, the world or a declared dependency.
if python3 "$root/tools/xeen/model_dependencies.py" > "$logs/model_dependencies.log" 2>&1; then
    echo "PASS model dependencies"
else
    echo "FAIL model dependencies: $logs/model_dependencies.log"
    failed=1
fi

# The Xeen data gates (merge point 41): the quest audit, the key figures (unkillable, named, bodies) and every ranged
# model row's launch height against its drawn body.
# The fourth pin round's map gates (2026-11-26): rail ends held by something, no sky behind cut-out bars, basin-less
# fountains only in water, decorations not through walls, no monster penned behind openings its body cannot pass (D-185),
# the wild-land and rim rules of the outdoor maps (check_wild.py: rim.fin, kerbless hull tops under the land, D-192).
for gate in quests.py key_npcs.py check_actor_heights.py check_beam_ends.py "check_cutout_backing.py --all" \
    check_fountains.py "check_clipping.py --all" check_monster_fit.py "check_wild.py --check"; do
    script="${gate%% *}"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/${script%.py}.log" 2>&1; then
        echo "PASS $gate"
    else
        echo "FAIL $gate: $logs/${script%.py}.log"
        failed=1
    fi
done

# Dungeon campfires (D-104, D-195): every open fire listed in common/campfires.py has its event in the L4 and in the
# installed map Lua, and no fire decoration is left unlisted.
if python3 "$root/level_generation/projects/xeen/common/campfires.py" --check > "$logs/campfires.log" 2>&1; then
    echo "PASS campfires.py --check"
else
    echo "FAIL campfires.py --check: $logs/campfires.log"
    failed=1
fi

# Searchable junk heaps (D-206): every titled or clicked junk heap gives a find (common/heaps.py HEAPS), with its event
# in the L4 and in the installed map Lua.
if python3 "$root/level_generation/projects/xeen/common/heaps.py" --check > "$logs/heaps.log" 2>&1; then
    echo "PASS heaps.py --check"
else
    echo "FAIL heaps.py --check: $logs/heaps.log"
    failed=1
fi

# Empty prompts (F82, DD-05 p3): no clicked event calls a spent once hook whose empty line opens a window; and door or
# mover panels stand in an opening or between posts (F81, DD-01 p3: leaf.free), with check_door_leaves' other rules.
for check in check_empty_prompts check_door_leaves; do
    if python3 "$root/tools/xeen/$check.py" > "$logs/$check.log" 2>&1; then
        echo "PASS $check.py"
    else
        echo "FAIL $check.py: $logs/$check.log"
        failed=1
    fi
done

# The fifth pin round's dungeon gates (2026-11-27): faces that flicker indoors may not grow on any map (F83, D-171:
# a ceiling per map in check_faces_indoor.yml, lowered as maps are rebuilt), statues do not face a wall (F83, DD-12 p3),
# no glowing floor unless kept with a reason (D-204), no stair squeezed against a wall, walled-off lane beside a stair or
# closed tunnel under one (F83, DD-21 p1, DD-15 p1: check_stairs.py, a ceiling per map in check_stairs_counts.yml);
# a figure decoration's text names a figure its model shows (D-201, deco_figures.py); every exit wired and drawn as one
# opening (check_exits.py, exits.split from the follow-up round: FD-02's split black leaves); check_faces' own rules
# (test_check_faces.py: a solid whose covered faces the studio leaves out (D-213) is closed, a doubled sheet is found).
for gate in "check_faces.py --indoor --quiet --counts $root/tools/xeen/check_faces_indoor.yml --check" \
    check_deco_facing.py check_pale_floors.py check_stairs.py deco_figures.py check_exits.py test_check_faces.py; do
    script="${gate%% *}"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/${script%.py}.log" 2>&1; then
        echo "PASS $script"
    else
        echo "FAIL $script: $logs/${script%.py}.log"
        failed=1
    fi
done

# The fifth pin round's outdoor gates (2026-11-27, xeen-fb6-outdoor2), on every outdoor map (D1-D6, X1-X7): the door
# rules (D-180, D-189, D-203: one town door, wings the right way, every door picture classed; D-205: no gap beside a
# doorway; findings kept with a reason in door_check.py DOOR_KEPT), the town fit rules (roots walkable, walls to the
# land, no ramp or trench at a wall's foot, no tree in a building or leafy tree on snow, ...), no flickering or open
# shell face (check_faces.py, shell.rim_gap included; kept lines in check_faces.yml), no wall slot (wall_check.py), no
# cliff foot dug into a trench (F79), no clicked decoration crowded by another (F82), no typed Yes/No for a free
# choice (check_wiring_rules.py, every project). The follow-up round (2026-11-27): every spawn reachable within the
# map's bounds (check_reach.py), no wall foot standing over the land (wall_check.py --foot-gap, xeen-fb7-studio).
outdoor="xeen_d1 xeen_d2 xeen_d3 xeen_d4 xeen_d5 xeen_d6 xeen_x1 xeen_x2 xeen_x3 xeen_x4 xeen_x5 xeen_x6 xeen_x7"
for gate in "door_check.py $outdoor" "town_fit_check.py $outdoor" "check_faces.py --maps ${outdoor// /,} --check --quiet" \
    "wall_check.py $outdoor" check_cliff_feet.py check_click_clear.py check_wiring_rules.py "check_reach.py $outdoor" \
    "wall_check.py --foot-gap $outdoor" "empty_zones.py --check"; do
    script="${gate%% *}"
    flag="${gate#"$script" }"
    flag="${flag%% *}"
    name="${script%.py}"
    [[ "$flag" == --* ]] && name="${name}_${flag#--}"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/outdoor_$name.log" 2>&1; then
        echo "PASS outdoor $name"
    else
        echo "FAIL outdoor $name: $logs/outdoor_$name.log"
        failed=1
    fi
done

# D-211: no texture fit error on any outdoor map (oymap audit exits 1 on any error, so its `error textures.` lines are
# read; an exit above 1 is a crash).
audit_failed=""
for stem in $outdoor; do
    rc=0
    "$root/openyamm-studio/build-xeen/oymap" audit "$root/assets_dev/worlds/xeen/maps/$stem.odm" --world xeen \
        --assets "$root/assets_dev" > "$logs/outdoor_audit_$stem.log" 2>&1 || rc=$?
    if [ "$rc" -gt 1 ] || grep -q '^error textures\.' "$logs/outdoor_audit_$stem.log"; then
        audit_failed="$audit_failed $stem"
    fi
done
if [ -z "$audit_failed" ]; then
    echo "PASS outdoor oymap_audit_textures"
else
    echo "FAIL outdoor oymap_audit_textures:$audit_failed ($logs/outdoor_audit_<map>.log)"
    failed=1
fi

echo "logs: $logs"
exit "$failed"
