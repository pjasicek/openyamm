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
    tests/scenarios/xeen/d2_land_shade_states.yml
    tests/scenarios/xeen/d2_great_tree_roots_walk.yml
    tests/scenarios/xeen/d3_stalls_sell_their_names.yml
    tests/scenarios/rulesets/maw_save_food_refund.yml
    tests/scenarios/xeen/fixture_corner_dd12_sconce.yml
    tests/scenarios/xeen/fixture_corner_xd12_torch.yml
    tests/scenarios/mm6/fixture_corner_6d06_torch.yml
    tests/scenarios/mm6/outdoor_actor_tree_oute3.yml
    tests/scenarios/xeen/outdoor_actor_d2_mushrooms.yml
    tests/scenarios/xeen/xd23_no_reset_when_burnt.yml
    tests/scenarios/xeen/fd01_lift_turn_based.yml
    tests/scenarios/mm6/tsantsa_pit_floor_turn_based.yml
    tests/scenarios/xeen/q-d7_gem_gear_identified.yml
    tests/scenarios/xeen/weather_no_rain_volcano.yml
    tests/scenarios/xeen/own_blast_every_map_maw.yml
    tests/scenarios/rulesets/own_blast_standard.yml
    tests/scenarios/xeen/p1_skirt_walk.yml
    tests/scenarios/xeen/p3_talus_walk.yml
    tests/scenarios/xeen/xd03_spider_geode_slot.yml
    tests/scenarios/xeen/xd03_p094_dwarves_flambeau.yml
    tests/scenarios/xeen/d1_yog_death_warbound.yml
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

# The world's generated tables are what their sources give (build_world.py's own rules too: D-220's rain stated on
# every map under the sky), and MAW's Xeen numbers agree with the maps (xeen_balance.py: pack reserves made for the
# installed scenes, `story_empty` naming exactly the dungeons whose load events hide every monster: XD-23 p2), and the
# armour ladder's icons and doll offsets are what its originals give (armour_art.py, U-20).
for gate in "xeen/build_world.py --check" "maw/xeen_balance.py --check" "xeen/armour_art.py --check"; do
    script="${gate%% *}"
    name="$(basename "$script" .py)"
    # shellcheck disable=SC2086
    if python3 "$root/tools/$script" ${gate#"$script"} > "$logs/$name.log" 2>&1; then
        echo "PASS $gate"
    else
        echo "FAIL $gate: $logs/$name.log"
        failed=1
    fi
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
# Chests that refuse (F92, DD-04 p2, 2026-11-30): a conditional chest says why it stays shut, and one that a set bit
# shuts for good tells its states apart (check_chest_refusals.py). check_wiring_rules.py (run below) also holds
# ask.blow (a destructible behind a Yes/No breaks only at the question, FD-04 p2), ask.typed (no typed Yes/No in
# any map's Lua, DD-16 p2) and lift.toggle_text (a button that sends a lift or mover either way says the way it goes,
# DD-17's low lift button, 2026-11-30).
for check in check_empty_prompts check_door_leaves check_chest_refusals; do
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
# The sixth pin round (2026-11-30, F89 P1 p1 / P3 p1, D-218 XD-17 p4): no steep top over an upright foot too low to stop
# the party (check_slopes.py slope.low_lip, the walks p1_skirt_walk and p3_talus_walk above) and no climbable rim
# above its room's designed floors (reach.rim), on every BLV; pending lines in check_slopes.yml.
for gate in "check_faces.py --indoor --quiet --counts $root/tools/xeen/check_faces_indoor.yml --check" \
    check_deco_facing.py check_pale_floors.py check_stairs.py deco_figures.py check_exits.py test_check_faces.py \
    "check_slopes.py --quiet"; do
    script="${gate%% *}"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/${script%.py}.log" 2>&1; then
        echo "PASS $script"
    else
        echo "FAIL $script: $logs/${script%.py}.log"
        failed=1
    fi
done

# The sixth pin round's dungeon gates (2026-11-30): a chest in a machine room is MM6's Ancient chest and no chest stands
# in another solid (D-215, DD-16 p1, DD-17 p1: check_chest_kinds.py chest.machine_wood, chest.machine_out, chest.sunk);
# no blocking floor decoration stands in a doorway (F91, XD-19 p2: check_doorway_clear.py doorway.blocked). The fit gate
# above (check_monster_fit.py) counts monsters that stand friendly at load since this round (F87, DD-24 p1).
# D-235 (2026-12-01): check_doorway_clear.py also prints the warning doorway.pinched (not failing; its PINCHED_LATER
# sites move at each map's next rebuild).
for check in check_chest_kinds check_doorway_clear; do
    if python3 "$root/tools/xeen/$check.py" > "$logs/$check.log" 2>&1; then
        echo "PASS $check.py"
    else
        echo "FAIL $check.py: $logs/$check.log"
        failed=1
    fi
done

# The sixth pin round, FD-02 and FD-03 (2026-11-30, xeen-fb8-dungeon-b): no slot beside a walked top that the party's
# centre gets over and its body does not fit down (F89, FD-03 p1: check_slots.py slot.wedge, every BLV, each mover at
# both ends; kept and pending lines in check_slots.yml); no room whose baked light sits on the bake's ceiling with its
# texture's hue lost (F95, FD-02 p1: check_bake_glare.py bake.blown; kept and pending lines in check_bake_glare.yml).
for gate in check_slots.py "check_bake_glare.py --check" "check_slots.py --self-test"; do
    script="${gate%% *}"
    log="$logs/${script%.py}$([ "$gate" = "$script" ] || echo "_${gate##*-}").log"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$log" 2>&1; then
        echo "PASS $gate"
    else
        echo "FAIL $gate: $log"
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
# The sixth pin round (2026-11-30): no arrival inside a building or a wall, in any state of the map (F90, D1 p8:
# check_arrivals_outdoor.py); door_check.py's mouths.small and mouths.choked (D-219: an entered mouth at least 384 x
# 384, its throat level with its floor; pending lines in its MOUTHS_LATER). D-239 (2026-12-01): a dungeon's return
# off its outdoor map's named arrival fails unless check_arrivals_outdoor.yml records its offset (within 16).
outdoor="xeen_d1 xeen_d2 xeen_d3 xeen_d4 xeen_d5 xeen_d6 xeen_x1 xeen_x2 xeen_x3 xeen_x4 xeen_x5 xeen_x6 xeen_x7"
for gate in "door_check.py $outdoor" "town_fit_check.py $outdoor" "check_faces.py --maps ${outdoor// /,} --check --quiet" \
    "wall_check.py $outdoor" check_cliff_feet.py check_click_clear.py check_wiring_rules.py "check_reach.py $outdoor" \
    "wall_check.py --foot-gap $outdoor" "empty_zones.py --check" "check_arrivals_outdoor.py $outdoor"; do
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

# The sixth pin round's model gate (2026-11-30, xeen-fb8-outdoor): no two parts of a decoration's model lie in one
# plane over each other, facing the same way (F88, D7 p6/p13: the sky-barge's gangway sill in its gangplank's top;
# check_model_faces.py model.coplanar over every model the decoration bindings name; kept lines in its KEPT).
# The open-air maps (D-217, 2026-11-30, xeen-fb8-outdoor2 with X8's and X9's flyers leashed): every monster's post over
# a floor, no walker over the void, every flyer leashed and posted low enough, no arrival over or near the void
# (check_open_air.py post.void, post.rim, flyer.unleashed, flyer.high, arrival.void, arrival.edge; every BLV, MAW's
# reserve copies too). The Reflectors (D-214, X1 p32 / X7 p9): the four are the kit's column, cold until their bit,
# lit, glowing and humming after it (check_reflectors.py).
for gate in "check_model_faces.py --check" check_open_air.py check_reflectors.py; do
    script="${gate%% *}"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/${script%.py}.log" 2>&1; then
        echo "PASS $script"
    else
        echo "FAIL $script: $logs/${script%.py}.log"
        failed=1
    fi
done

# The seventh pin round (2026-12-17, PLAYER_FEEDBACK_20261217.md): what props stand on (D-253: no prop over a panel an
# event hides, no prop base over a fall indoors, no chest or container across a slope, no chest over a gap of the drawn
# land; check_props_support.py, pending lines in check_props_pending.yml), no prop drawn through another
# (check_prop_overlap.py), no slot between props narrower than a walker's body (F104, pins 091-095:
# check_prop_slots.py, pending lines in check_prop_slots_allow.yml), no open interior in a container model or in the
# lying cask 7dec21 (F98, XD-27: check_open_interiors.py, --glb for the cask, a closed kind the default leaves out),
# no slit between a building's parts nor a part open at its top (F99: check_part_gaps.py, every L4 sketch) and every
# service house signed (D-252: house_signs.py, temples too). The falls (D-251, F103 X4 p088-p090): a sheet within its
# rock gap, fed by water, a stream or a spring, and no water tiles down a slope beside it (check_falls.py).
for gate in "check_props_support.py --errors-only" "check_prop_overlap.py --errors-only" \
    "check_prop_slots.py --errors-only" check_open_interiors.py \
    "check_falls.py --maps xeen_d1,xeen_d2,xeen_d3,xeen_d4,xeen_x1,xeen_x4" \
    "check_open_interiors.py --glb $root/assets_dev/engine/models/mm7_deco_7dec21.glb" check_part_gaps.py house_signs.py; do
    script="${gate%% *}"
    name="${script%.py}$([ "$gate" = "${gate#* --glb}" ] || echo _glb)"
    # shellcheck disable=SC2086
    if python3 "$root/tools/xeen/$script" ${gate#"$script"} > "$logs/$name.log" 2>&1; then
        echo "PASS $gate"
    else
        echo "FAIL $gate: $logs/$name.log"
        failed=1
    fi
done

# D-217 / RQ-1 (2026-11-30, xeen-fb8-outdoor2): the open-air maps' flyers keep near their floors with the party near and
# far: each map's playtest_flyers.yml, then gen_flyers_test.py's judge on every sample of its log (floor within 1,664,
# post floor -128 to +1,024) against the installed map. Two at a time.
run_flyers()
{
    local key="$1"
    mkdir -p "$logs/flyers_$key"
    if timeout 1500 "$game" --user-data "$logs/flyers_$key" --world xeen --map "xeen_$key.blv" \
            --headless-run-scenario "$root/devdocs/xeen/briefs/$key/L4/playtest_flyers.yml" --scenario-no-color \
            > "$logs/flyers_$key.log" 2>&1 \
        && python3 "$root/level_generation/projects/xeen/common/gen_flyers_test.py" "$key" --installed \
            --export "$logs/flyers_${key}_export.json" --judge "$logs/flyers_$key.log" > "$logs/flyers_${key}_judge.log" 2>&1; then
        echo "PASS flyers $key"
    else
        echo "FAIL flyers $key: $logs/flyers_$key.log, $logs/flyers_${key}_judge.log"
        return 1
    fi
}
pids=()
for key in d7 p1 p2 p4 x8 x9; do
    run_flyers "$key" &
    pids+=($!)
    if [ "${#pids[@]}" -ge 2 ]; then
        wait "${pids[0]}" || failed=1
        pids=("${pids[@]:1}")
    fi
done
for pid in "${pids[@]}"; do
    wait "$pid" || failed=1
done

echo "logs: $logs"
exit "$failed"
