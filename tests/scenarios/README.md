# Headless scenarios

`./build/game/openyamm --headless-run-scenario <scenario.yml>` runs a scenario; `--headless-validate-scenario` only
loads it. The loader is `game/scenario/ScenarioYamlLoader.cpp`, the runner `game/scenario/ScenarioRunner.cpp`.

## Unknown keys are errors (2026-10-23)

A scenario fails to load, naming the file, line, step and key, when a step uses:

- an unknown step type (`unknown scenario step 'teleport_party'`);
- a payload key its step does not know (`unknown spawn_actor key 'hostile' (known: ...)`);
- inside `assert`, an unknown assert key (`unknown assert key 'homing_endz'`), or an unknown key in the blocks checked
  field by field: `projectiles`, `homing_ends`, `party_health`, `charges`, `actor_visible`, `mechanism`,
  `runtime_event_variable`, `ruleset`; inside `wait_until.assert` anything but `mechanism`, inside `wait_until.until` an unknown assert key; in `press_action`'s `expect`
  anything but `dialogue_canceled` and in its `expect_before` anything but `dialog`.

Before this a key the runner did not read passed silently (a `homing_ends` check "passed" before it existed). The key
lists (`stepKeyTable`, `AssertKeys`, `AssertBlockKeys` in the loader) name the keys the runner reads, then, marked
"recorded:", the descriptive fields of recorded trace exports that the runner keeps but does not check (for example
`scene_kind`, `method`, `state_dump_party`, `new_game_started`). Every step may also carry `note`, `reason`,
`source_note` and `game_minutes`; `note`, `todo` and `trace_observation` steps take any keys. A `setup_shortcut` of an
unknown `kind` now fails when it runs (it was skipped).

When a runner check is added, add its key to the loader's lists in the same change.

`assert: {chest_view: {open, chest_id}}` checks whether a chest's loot screen is open now, and
`assert: {party_position: {x, y, radius, z_min, z_max}}` that the party stands within `radius` (default 64) of a point
(`mm7/barrow_downs_teleporting_chest.yml`); with `facing` (the game's direction units: 0 east, 512 north, as an
arrival's facing) also that it faces within `facing_within` (default 64) of it; with `eye_sector_current: true`
(indoors) also that the view is drawn from the sector the party's eye stands in (a lift ridden into another room in
turn-based mode: `xeen/fd01_lift_turn_based.yml`, `mm6/tsantsa_pit_floor_turn_based.yml`).

`assert: {creation_offers: {race_id, classes: [...]}}` checks the classes character creation offers a race in the
loaded tables, in order (`[]`: the race is not offered); `{continent, continent_offered}` whether the active adventure
scenario plays on that new-game continent (`kreegan/new_game_hive.yml`).

`interact_actor: {actor_index, activated: false}` checks that the actor refuses the use (no dialogue, no event).
Use `last` or `last-N` for newly spawned actors (`mm6/wisp_no_dialogue.yml`).

Checks added with this rule: `assert: {gold: N}` (the party's gold), `assert: {mechanism: {...}}` (as
`assert_mechanism`), `press_action: {action: escape|cancel_dialog, expect: {dialogue_canceled: {...}}}`, and for the
charge modifier `charge_actor: {actor_index}` and `assert: {charges: {started, hits, misses, min_started, min_hits,
min_misses}}`, `right_click_portrait: {item_id, carrier_index, member_index, inventory, release, expect}` (right-clicks
a portrait with a pack item under the cursor through the live input path; a scroll's text must close on release, or with
`release: true`, the Modern gesture of pressing on the crosshair and releasing on the portrait, stay until a left click;
`mm8_right_click_portrait_item.yml`), `left_click_portrait: {member_index, actor_index, left_action, double_click}`
(under the Classic scheme, binds a key binding, `use` by default, to the left button, stands the party so the actor is
behind the portrait and clicks it: no dialogue may open, and a double click must open the inventory;
`portrait_click_not_through_to_world.yml`), and for rulesets `assert: {ruleset: {..., rolled_items_min, report_items}}` (how
many pack items the ruleset rolled, a loot rarity on the item; `report_items: true` prints every pack item with its
ruleset fields).

For MAW's content (phase 8): `execute_event: {id}` runs a map or global event; `assert: {actor_count: {name, monster_id,
boss, min, max}}` counts living actors; `grant_item: {..., dimension_map: {map_id, affixes, active, power}}` gives a
dimension map; `ruleset_banks: {..., completed_maps: [file names], dimension_quest_done}` sets MAW state; and
`assert: {ruleset: {dimension_run: {map, power, affix_count, completed, inside, min_family_actors} | {map, none: true},
dimension_quest: {tier, given, cleared, done}}}` checks dimension maps: the open rift wherever the party is, and
`inside` whether the party stands in it (the same map file is then the rift, not the map itself). `use_item` follows a
travelling item's move, also for an item that is kept (the Dimensional Portal, 1071); `load_map` leads to the map
itself.
`equip_item: {item_id, member_index, slot}` wears an item the party already carries (any member's pack, the wearer's
first) on the member in the slot (`main_hand`, `armor`, ...) under the game's wearing rules, as dropped on the paperdoll;
what the slot held goes to the packs (`xeen/equip_carried_item.yml`).
`console: {line, expect_contains}` (and `expect_refusal: <text>`: the line must fail, saying that) runs a debug
console line in the game as typed and fails on a console error or
when the output lacks the text (`rulesets/maw_test_parties.yml` loads every MAW test party with `testparty apply`).

For MAW's combat (GAPS.md): `party_attack: {actor_index, member_index, count, conditions: [weak, ...], record,
ratio_to, damage_ratio: [min, max], applied_ratio, recovery_ratio: [min, max], min_hit_rate, max_hit_rate, min_average,
max_average, attack_spell, min_weapon_attacks, max_weapon_attacks, report}` runs a member's real attacks on an actor,
healed after each blow, and compares the average damage and recovery with a recorded run (`attack_spell` sets the
member's attack spell for the run and lets the attack cast it; the weapon-attack bounds count swings and shots, which a
spell cast is not: `maw_assassin_attack_spell.yml`); `spawn_actor: {monster_id, near_party: true}` summons beside the party;
`damage_actor: {..., expect: refused}` passes when the hit does nothing (`all: true, spare: N` kills every actor but
the first N, for a map left almost cleared: `maw_dimension_map_repeat.yml`; `by: monster` makes it a blow from no one
instead of the party's, for hurting a Summoner's pets, which the party's hits never touch outside friendly fire); and a
scenario's ruleset takes `friendly_fire: true` or `false` (option ids `friendlyfire` and `nofriendlyfire`).
It defaults to on in Standard and off in MAW. Standard always protects Summoner pets.
A ruleset also takes `bow_disabled: true`
(or the option ids `nobow` and `bow`, also for `set_ruleset`), MAW's Bow preference, which `assert: {ruleset: {...,
bow_disabled}}` checks; `assert: {projectiles: {source: party, ...}}` counts the party's live missiles instead of
the actors' (`maw_bow_disabled.yml`).
`new_game_flow: {ruleset: "standard:solo"}` is a solo run under Standard rules (a party of one, as the New Game
screen's Solo run row starts it); `"standard"` alone is the default. `new_game_flow: {ruleset: {id: maw}, lone_hero:
true}` starts MAW's Lone hero challenge (`rulesets/maw_one_hero.yml`). Scenarios play with the Gameplay setting Party
pouches off whatever settings.ini says; `new_game_flow: {party_pouches: true}` turns it on for that game (Standard's
alchemy and quest pouches: `rulesets/quest_pouch_lich_promotion.yml`).
A `new_game_flow` party member may carry `quick_spell: <table name>`, the spell its quick-cast key (`cast_ready`)
casts (`arcane/standard_missiles_solo_held_quick_cast.yml`), and `battle_orders: {fallback: weapon|hold, orders: [...]}`
(docs/BATTLE_ORDERS.md): each order is `{spell: <table name>}`, `{melee: true}`, `{shoot: true}` or, for a MAW
solo run, `{talent: <talents.yml id>}` with optional
`distance: [min, max]`, `ally_hp_below` and `keep_sp` (percent), `place: anywhere|indoors|outdoors` and `enabled`; an
optional `upkeep: [...]` beside `orders` is the member's upkeep list, spell orders that may also carry `renew_below`
(game minutes), and potion orders `{potion: <item id>, stock: <drinks>, brew_power, bottle: strongest|weakest}`. They
are saved with the party.

For spells and auras: `cast_spell: {member_index, spell_id, skill, mastery: 1-4, actor_index, target_member,
target_point, scroll, keep_recovery, expect}` casts through the party's spell system with full mana and no recovery
afterwards unless `keep_recovery: true` leaves the cast's own (`arcane/standard_missiles.yml`) (skill and mastery
set the spell's school first; `scroll: true` reads it from a scroll at that power instead; `target_point: [x, y, z]` is
the ground point of a spell cast at the ground, Meteor Shower or Starburst: `mm9/open_air_spells.yml`;
`telekinesis_chest: <index>` is the chest Telekinesis is aimed at: `coop/net_guest_telekinesis.yml`), and projectiles fly on with
`advance_runtime`; `assert: {actor_count: {..., shrunk: bool, hurt: bool}}` also filters by Shrinking Ray and by
missing HP; `assert: {buff: {spell_id, present, member_index}}` checks a party or member buff the spell set, and
`assert: {condition: {name, present, member_index}}` a member's condition by its `party_attack` name (any member
without an index; `mm7/emerald_island_cast_off_rest.yml`).
`party_charge: {actor_index, status, advance_seconds, min_moved}` runs the Knight Charge action at the actor: `status`
is the line the rules must give ("none" without a charge), then the run advances and the party must have moved at
least `min_moved` units (`maw_knight_charge.yml`). `assert: {actor_count: {..., hostile: bool}}` also filters by
hostility to the party, `visible: bool` by the Invisible monster bit a script sets, and `near: [x, y, radius]` by
where the actors stand
(`mm8/mad_necromancers_lab_entry_aggro.yml`); `assert: {ruleset: {map_cleared: bool, map_slain_min: N}}` checks the
current map's MAW clear state and slain count since its last refill; `assert: {dimension_door: {pending}}` checks a
pending Dimension Door (the towns' dimensional travel pedestals, `dimensional_travel_pedestals.yml`). Event scripts can test
`evt.CheckMonstersKilled(ActorKillCheck.Hostile, 0, 0, false)`: every actor but the party's summons and allies
(`maw_endless_arena_level.yml`). `setup_shortcut: {kind: set_global_var, name, value}` sets a named global event
variable (MM7's cross-continent vars are `MMerge.CrossContinents.<name>`). `spawn_actor: {..., party_ally: true}`
summons the monsters as a party spell's summons, fighting for the party (an outdoor summon is Enslaved, an indoor one
ally 999); `setup_shortcut: {kind: set_experience, value, member_index}` sets a member's experience, or every
member's without an index; with `assert: {runtime_event_variable: {id: 13, member_index, value | min}}` this checks
kill experience (`maw_ally_kills.yml`, `standard_ally_kills.yml`). `assert: {dialog: {text_contains}}` checks a piece
of the open dialog's text (`text_absent` one it must not hold); `assert: {dialog: {adventurers_inn: true|false}}` whether the Adventurer's Inn's roster (or a character viewed from it) is open, which `press_action: {action: escape}` and `play_lua` `close()` close as its Exit button does (`xeen/inn_roster_close.yml`). `advance_runtime: {seconds, present_dialogs: true}` opens a dialogue that a world event
queued during the step (an MM9 FoundPlayer greeting) as the game's frame does, which then stops the world; without it
a queued dialogue stays queued (`mm9/found_player_bootcamp.yml`). `assert: {journal_map_note: {map, id, text,
present}}` checks a journal map pin (`maw_bounty.yml`). `press_action: {action, seconds}` also takes any key
binding by its settings name (`attack`, `cast_ready`, `follower_1`, ...), held for one frame by default; a move within
the map that a step asks for while it is held (a plate's teleport) happens in that frame, as in the game, and the held
key walks on from there (a move to another map waits for a step that follows map moves); with `pointer: [x, y]` the
Classic controls hold it (no mouse look), the pointer resting at that point of the 640x480 view
(`mm6/leave_dungeon_trigger_pointer_away.yml`); `press_action: {action: click, pointer: [x, y]}` is a left click
there (button down one frame, up the next), for a fullscreen screen's buttons (`kreegan/hive_mind_learn.yml`) and
the Town Portal window an event opened (a gate stone, `kreegan/slice_end_to_end.yml`: it opens before the click);
`gamepad: {buttons: [back, rb],
left_stick: [x, y], right_stick, left_trigger, right_trigger, seconds}` holds a pad's state through the game's own
mapping (`game/app/GamepadMapper.cpp`, the default bindings; stick y is down positive, one frame by default), the D-pad
moving among the buttons the screen listed the frame before, so give a screen one idle `gamepad` frame first
(`gamepad/walk_look_layers.yml`, `gamepad/dialogue_topic.yml`; the menu and quick save are the application's and stay
outside it); scenarios run with Smart Click off, and `new_game_flow: {smart_click: attack | use}` turns it on with
the left mouse button bound to that action (`gamepad/attack_with_smart_click.yml`, issue 124); `movement_segment` stops
steering the camera toward `expect_stop`'s facing once an event has moved the party (`xeen/dd17_belt_forward_held.yml`);
and `setup_shortcut: {kind: hire_follower, id}` hires
an NPC as a follower (`follower_keys.yml`). `assert: {quick_item_ring: {open, member_index}}` checks the potion
radial's ring and `assert: {quick_item_popup: {kind, member_index}}` the basebar's potion or scroll popup
(`potion_slot_keys.yml`); scenarios run with the Quick item rings off, and `new_game_flow: {quick_item_rings: true}`
turns them on (`potion_list_key_with_rings.yml`, issue 193). `debug_launch: {startup_console_file: <path>}` runs a start-of-map console file as the
game does for `debug.startup_console_file`, and `debug_launch: {exit_pose: true, expect_contains: [...]}` writes the
exit pose file of `debug.exit_pose_path` into the run's folder and checks its text (`debug/play_here.yml`, the Map
Studio's Play here). Each run saves into its own temporary folder (`openyamm_scenario_saves/<id>-<random>`),
removed when it ends, so parallel runs of one scenario do not share saves.

For loads that must fail: `save_game: {name, required_package_schema: {package, schema}}` rewrites the save to need a
content package schema the game does not have, and `load_game: {name, expect_failure: true}` passes only when the
load is refused, leaving the game in progress (`cross_ruleset_load_failure.yml`, audit STD3-1). `save_game: {name,
block_with_directory: true, expect_failure: true}` puts a folder where the save file would go, so the write fails and
the step passes only then; `assert: {food: N}` checks the party's food (`maw_save_food_refund.yml`).
`save_game: {name, rebuilt_maps: [6d01.blv, ...]}` rewrites the save as if those maps were rebuilt after it (their
saved states record another layout identity), so loading it resets them (`release/rebuilt_map_save.yml`,
[saved map states](../../docs/SAVED_MAP_STATE_IDENTITY.md)).
`save_game: {name, as_ruleset: maw}` rewrites the save as one of that ruleset, and `save_game: {name, content_mods:
[ids]}` keeps only those content mods in its record, as if it were made without the others; both are for loads the
content mods must refuse (`mods/content_mod_maw_failure.yml`, [content mods](../../docs/NAMED_MODS.md)).
`assert: {game_hour: N}` checks the clock's hour of the day, 0-23 (`mm7/stone_city_inn_rest.yml`).
`assert: {music_track: N}` checks the track the map plays for the party where it stands: its world.yml
`musicAreas` area's (with their `qbit`/`until_qbit`), else the map's own; battle music aside (`GameApplication::musicTrackAt`).
`assert: {music_file: PATH}` checks the file that track plays from: a content mod's own
(`@mods/<id>/assets/music/<name>.mp3`, its `music` table) or `Music/<number>.mp3`. `assert: {loading_pictures: [NAME,
...]}` checks the loading pictures entering the current map shows, in order: a content mod's own map's
`loading_pictures` rows, else its world's and continent's pages (`mods/bloodmoon_isle.yml`).
`quick_load: {save, expect: loaded | warned, expect_status}` presses the quick load key (F10) once with a scenario save
as the quicksave, from a scratch working folder so the real `saves/quicksave.oysav` is never read
(`maw_quick_load_warning.yml`).
Scenarios read the local `settings.ini` but always run with the Immortal cheat off, so a `party_health` check gives the
same answer on every machine (`mm6/abandoned_temple_cage_trap.yml`).

`lua_event: {source}` runs the scenario's own Lua as an event of the current map, after the map's event support
(`evt.SummonMonstersById`, `evt.SetActorTarget` ...), and the world then takes its changes as after a map event (hostility, `evt.SetMonsterRelation` rows); a Lua error fails the step (`mm9/ai/lua_summon.yml`, `mm7/monster_relation_stays_with_map.yml`). The console
`destructible <id> state` reports a scene destructible's hp and whether it stands (`mm9/destructibles/`).

Long story and quest runs are not routine tests: `mm9/side_quests/` (one scenario per MM9 side quest, its own
`run.py`) and the chained `tests/playthrough/` segments take minutes each, so do not sweep them with the other
scenarios; run them only as the [Playthrough playbook](../playthrough/PLAYBOOK.md) says (when asked, before a release,
after a change that can break a story, and then only the affected ones).

For playthroughs ([MM9 playthrough](../playthrough/mm9/README.md)): `walk_to: {x, y, z | to, via: [[x, y, z] | pose],
radius, z_tolerance, timeout_seconds, clear_hostiles, clear_height, expect_map, plan, node_limit, close_dialogs, expect:
arrived|dialog}` walks the party there with the movement keys on a route from the monsters' indoor path map (when stuck
it aims further, jumps, steps aside, clicks what is ahead and plans again; it fails, naming the spot, after twelve tries
in one place) and prints its trail (`WALK` lines); a dialogue an event opens on the way (an exit's prompt) ends it,
which `expect: dialog` wants. `clear_hostiles: {radius, height, min}` kills the party's enemies near it: within `radius` across the ground and `height` above or below the party's feet (default indoors 384, less than a storey, so monsters on the floors above and below live, unless the radius is 5,000 or more: a map clear, every storey; outdoors the radius); `walk_to`'s `clear_height` and Lua's `clear_hostiles(radius, height)` take the same height, and `open_door`'s clear (1,500) uses the default. `heal_at_temple: {house, min}` buys the temple's Heal (house `house`, its prices) for every member it can treat, each selected in turn as at the counter, and prints a `HEAL` line each; it fails below `min` treated (`playthrough_tools/heal_at_temple.yml`): a segment whose party came out of its fights Weak or Petrified heals it before going on (the party stands at the temple's door in the segment's walk; the step does not walk there). `play_lua: {source,
max_seconds}` runs a player's reasoning in Lua: `click(event_id)`, `wait(seconds)`, `status()` (the status lines shown since
its last call, in this step or an earlier one: a `walk_to`'s step plate, a move within the map), `qbit(id)`, `journal_quest(qbit)` (the text of the quest note the journal shows under that qbit, nil when it shows none), `has_item(item_id)`, `ground_items(item_id)` (how many lie in the map, falling ones included), `mapvar(name)` (a number reads the numbered variable a Map Studio map uses, `MapVar(n)`: its project's ids.lock.yml `map_vars` give the numbers), `held()` (the item on the cursor, 0: none), `hover()` (the status line the hover shows for what is under the crosshair, "" when it names nothing; a usable face or decoration is named only within the click's reach, D-153), `stow()` (puts the cursor item into the packs, the active member's first, as
a player does; false when it fits nobody), `take(item_id)` (lifts a carried item onto the empty cursor as a player
does, out of the open bag of the first member that carries one or out of the party's pouch it lies in; true, or false
and the status line the refusal shows, "" when it shows none: nobody carries one, the cursor is full, or the game only
shows that pouch: `coop/net_quest_pouch_guest_readonly.yml`),
`item_count(item_id)` (in the packs), `item_identified(item_id)` (the party carries or holds it and no copy is
unidentified: `xeen/q-d7_gem_gear_identified.yml`), `pack_items()` (every pack item), `discard(item_id)` (drops one
from the packs),
`door_state(id)` (open, closed, opening, closing), `take_chest()` (the open chest's Take All), `close()` (Escape),
`classes()` (the members' class names, space-separated), `party()` (for a log line: the selected member's index and
each member's name, actual Might, condition bits and HP), `hostiles(radius[, height])` (how many of the party's enemies
live within `clear_hostiles`' reach; none harmed), `experience(index)` (a member's, from 0), `conditions(index)` (a member's condition names,
space-separated), `gold()`,
`remember(key, value)` and `recall(key)` (a value kept for the later `play_lua` steps of the run, such as the classes,
experience or gold before a reward; nil when never remembered), `clear_hostiles(radius[, height])` (kills the party's enemies
near it, returns how many), `log(text)`. Two helpers are written in Lua over these: `open_door(event_id, door_id)`
waits until a door stops moving (a click on a moving door does nothing; monsters open some doors and many close by
themselves), clicks it if it is shut and waits until it stands open, killing enemies in its swing meanwhile;
`loot_chest(event_id)` opens a chest and takes all, clicking again when a trap the party cannot disarm went off and
left it shut.
`party_defeat: {wait_seconds, knock_out, expect_map, expect_movie, expect_game_over}` waits until nobody can act (`knock_out`: every
member falls at once), then runs the game's defeat and respawn; a defeat the world counts as lost (world.yml
`partyDeath` `when`, MM9's game over) loads nothing headless (never the player's autosave), prints `DEFEAT game over`
and passes only with `expect_game_over: true` (`mm9/defeat_arslegard_rule.yml`). `expect_movie` is the
movie the game would show, `<folder>/<name>` without extension, `""` for none (`mods/content_defeat.yml`). `walk_to` goes on after a teleport
on the same map (a move over 512 in one frame, or a same-map move event) from the route point nearest to where the
party landed, so via points on the pad and the arrival as the target walk through a teleporter; when a friendly actor
holds the party up it goes round it, waits for it or backs off instead of counting the spot as stuck. `setup_shortcut: {kind: immortal, value}` is the Immortal cheat for the
run only. `save_game: {name, path}` keeps the save at a path (relative to the working folder) after the run.
`select_topic: {match_label}` without `action_id` picks the line by its text (exactly, else the one containing it) and,
when missing, lists the lines offered. `climb: {ladder, down, timeout_seconds}` walks to a scene ladder's foot (down:
its top exit, which needs `grab_at_top`), faces it and climbs with the movement keys through the game's ladder rules; it
fails unless the party takes hold within 3 s and lets go at the other end (`CLIMB` lines). `pick_up: {item_id, reach, gained,
via}` takes an item lying in the map: within `reach` (default 400) of the party's eye, the camera turned at it, the use
key (or `via: touch_button`, the touch screens' context action button); the item must reach the party (`PICKUP` lines).

For cinematics (docs/mm9_rework/MM9_CUTSCENES.md): `advance_runtime: {seconds, follow_map_move: true}` carries
out a map move an event of the step asked for (a cinematic's last event, an exit), as the game's frame does; without
it the move stays pending for later steps (`assert: {map_transition_requested: ...}`). `console: cinematic list`,
`cinematic play <id>` and `cinematic skip` drive and check a cinematic (`mm9r_isleofashes_blv/cinematic_*.yml`).

Scene and cinematics overlays on shipped maps (an overlay's ladders, actors and floor items;
`<stem>_<name>.cinematics.yml` merged by id; saves of a map made with and without an overlay): `scene_overlays/`,
whose overlays sit in its own test mount (`scene_overlays/mount/`, passed with `--extra-mount`), never in `assets_dev`.
Run them with `tests/scenarios/scene_overlays/run.sh`, which passes the mount where a scenario needs it and runs the
three save scenarios in order, in one user-data folder.

For swimming (scene `water_volumes`, docs/INDOOR_OPEN_SKY.md "Swimming"): `assert: {water: {state, eye_under,
breath_min, breath_max, drowning_ticks_min, drowning_ticks_max, foot_z_min, foot_z_max}}` checks the party's water
state (`dry`, `wading`, `falling`, `bed`, `submerged`, `surface`, `surface_jump`, `water_walk`: Water Walk carries it on
the surface, `mm9/water_walk_*.yml`), its breath (1 full, 1 with the eye out), the drowning ticks taken on this map and its feet's height; the swim keys are `movement_segment`'s `jump`,
`fly_up`, `fly_down` with the pitch from `start` (Verhoffin Ruins' `scenario_swim.yml`).
`assert: {actor_visible: {actor_index, over_water: bool}}` checks whether an outdoor walker's centre stands over deep
water with no deck under it, as the water rule tests it (`xeen/x1_bridge_walkers.yml`).
`assert: {actor_visible: {actor_index, room_matches_place: bool}}` checks indoors whether the room a monster is drawn
by is the room its place lies in (`coop/net_replica_monsters_indoor.yml`).
`assert: {actor_visible: {actor_index, got_hit: bool, dying: bool}}` checks whether a monster plays its hit reaction
or its dying clip (`arcane/standard_time_stop_held_death.yml`).
`assert: {actor_visible: {actor_index, z_min, z_max}}` checks the height a monster's feet are at, dead or alive
(`turn_based/falling_bodies_land.yml`).

For monster AI (AI arenas, [mm9/ai/README.md](mm9/ai/README.md)): `ai_arena: {path, log}` sets an arena up (the map's
actors hidden, the arena's monsters spawned, the party placed, the decision trace on), `assert: {ai_trace:
{actor_index | arena_monster, decision | event, target, latest, min_count, max_count, within_seconds, after, before,
report}}` (`decision` one name or a list, any of which matches; `target` a whole target such as `actor:12` or its kind,
`actor`, or `pet`, `beast`, `fiend`: an actor that is a Summoner's pet of that kind; `latest: true` counts only the
actor's last line of that decision or event, so `event: target, latest: true` is what it targets now) counts decision
trace lines and `ai_trace_dump: {actor_index | arena_monster, decisions_only, last}` prints them. Without an arena,
`console: {line: "arena trace on"}` records every visible actor of the map (`summoner/aggro_*.yml`).

For turn-based combat ([TURN_BASED_COMBAT_AUDIT.md](../../docs/TURN_BASED_COMBAT_AUDIT.md), `turn_based/`):
`press_action: combat` toggles turn-based mode, `turn_based_turns: {count, max_seconds, game_speed}` plays turns through
the input path (Pass whenever the party may; a turn counts when it reaches its movement phase; `game_speed` multiplies
each 1/30 s frame as fast mode and the turn-based speed settings do), and `assert: {turn_based:
{active, stage, front_member, actor_index, actor_queued, actor_effect, effect_min, effect_max, report}}` checks the turn
engine (`front_member` is the member the queue waits for, or `none`; `actor_effect: slow | stun | paralyze | fear |
control` with `effect_min`/`effect_max` checks the remaining seconds of a monster's effect, control being its charm,
berserk or enslavement; the Arcane effects are `arcane_silence | arcane_mark | spell_reaver | arcane_cage |
arcane_root | time_stop` (and `arcane_mark_percent`, `power_drawn`); `actor_index` may be `last`; `report` prints the
queue).
`assert: {recovery_progress: {member_index, min, max}}` checks how far a member's recovery has run as the solo HUD's
marks beside the cross show it (0 just begun, 1 ready, and 1 too while the recovery's length is unknown:
`coop/net_solo_guest_recovery_marks.yml`).
`assert: {member_points: {member_index, spell_points_min, spell_points_max, health_min, health_max}}` checks a member's
points, `setup_shortcut: {kind: set_member_points, member_index, health, spell_points}` sets them, and `buff` takes
`remaining_min`/`remaining_max` in game seconds. The driver applies a completed turn's game time after each gameplay
update, as the game's frame does. The `turn_based/` scenarios guard the audit's fixed findings and are part of the
release list.
`assert: {member_state: {member_index, class, skill, skill_mastery, skill_level_min, skill_level_max, knows_spells,
unknown_spells}}` checks a member's class, a skill at a mastery (1-4) or better, the skill's level as its spells read it
(trained plus item and follower bonuses: `skill_level_min`/`max`, e.g. a ring "of Summoning"), and the spells the
spellbook shows as known or not (`Character::knowsSpell`). Every game has every layer (`summoner/`: the Summoner layer under Standard and MAW, party
and solo; `every_game.yml`: offered with no choice, Sorcerers as before).
`assert: {summoned_pets: {player, member_index, kind, count, mode, attacking, recall_cooling, monster_id, bodies,
near_party, far_from_party, fighting, hp_full, hurt, report}}` checks a party's Summoner pets (the player's, the local
party by default; a member's and a kind's when given), the party's pet order (`mode`: defend, stay, follow,
aggressive; `attacking`: an Attack command runs) and their living bodies on the map (`fighting`: every body has a target, or none has);
`turn_based: {pets_queued}` counts the local pets in the turn-based queue after their summoners
(`summoner/pets_*.yml`). The pet commands are `press_action` bindings (`pet_attack`, `pet_defend`, `pet_stay`,
`pet_follow`, `pet_recall`, `pet_aggressive`, `pet_move`). Shift + right-click gives a Move To order. In a headless world use
`console: {line: "actor pets move X Y Z"}` to supply the ground point. `pet_defend` toggles Defend and Aggressive
(`summoner/aggressive_*.yml`). For a flying party (`summoner/flying_*.yml`) `summoned_pets` also takes `below_party`
(every body's feet at least that far below the party's), `level_with_party` (within that height of them) and
`on_floor` (within that height of the floor under the body).
In co-op (`coop/net_summoner_*.yml`) a guest's step without `player` checks its own pets and their bodies in the
host's world, and `summoned_pets` also takes `matches_host` (the guest's records as the host has them: order, Attack,
Recall's cooldown, each pet's HP, ward and timers, each member's Spirit Link and summons' cooldowns, timers within
`tolerance_seconds`, 1 by default), `bodies_linked` (each record knows its living body), `all_bodies` (living pet
bodies of every player on the map), `summon_cooling` (the member's summon of the kind waits for its cooldown),
`reserved_min` (spell points its pets hold, MAW), `frenzied` (the member's Feeding Frenzy runs in this game's records)
and `numbers_as_own` (each pet's numbers are those this game works out from its summoner). `assert: {pet_looks:
{appear_min, appear_max, fade_min, fade_max, death_min, ward_min, areas: {spell: min}, areas_max: {spell: max}, buffs:
{spell: min}, report}}` counts the Summoners' looks this game's world played: summoning circles, fades, deaths, wards
begun on a body, the Summoning spells' bursts (and the class abilities': Thunderclap's cone) and looks on pets by
spell. In headless runs, `pet_looks` with `damage_dealt_min` or `damage_taken_min` checks the total pet damage
queued for floating text on the current map since the last such check and consumes the queued combat events.

`wait_until: {until: {<assert>}, timeout_runtime_seconds}` runs the game in quarter seconds until the assert holds (at
most the timeout, 30 s by default), then checks it once more as an `assert` step: a wait for a condition instead of a
fixed time (`summoner/pets_standard_party.yml`'s Defend fight, whose length the pets' numbers decide).

## Mods (2026-12-20)

A scenario must explicitly approve an author-supported update with
`load_game: {path: /path/to/save.oysav, approve_mod_upgrade: true}`. Without approval the game refuses the
load and keeps the current party. Run `python3 tests/scenarios/mods/mod_save_upgrade.py` for repeated launches
on the same saves, or pass one ruleset such as `maw:solo` to check only that mode.

A save whose mods were added to or removed since needs `approve_mod_changes: true` the same way. Run
`python3 tests/scenarios/mods/mod_set_change.py` (or with `standard` or `maw`) for those launches, and
`python3 tests/scenarios/mods/mod_renumber.py` for a mod whose released topics move (`renumbered`).

A scenario plays the game's own content: no mods and no language pack, whatever the user data's `mods/` folder holds.

Run a mod scenario with a fresh user data folder of its own (review S5#8, since 2026-12-20): `--user-data <new empty
folder>` before `--headless-run-scenario`. Without it the run's user data is the working folder: the game's start
migrates the shared save slots in its `saves/`, a registry install or a restore uses that `saves/`, and its
`settings.ini` (Quest markers, Immortal and the rest) is read. With it, the scenario file and the fixtures beside it
are still found where the command named them (the game makes the scenario path absolute before it enters the user data
folder), the development assets are the build's, and the settings are the defaults. The checks
`docs/plans/modding_finish/scripts/mod_scenarios.sh` and `one_scenario.sh` give each run its own folder under their
output folder:

```sh
tools/heavy.sh 6 timeout 600 ./build/game/openyamm --user-data "$(mktemp -d)" \
    --headless-run-scenario tests/scenarios/mods/bloodmoon_isle.yml --scenario-no-color
```

A scenario's new game (`new_game_flow`) loads its first map as the New Game screen does
(`GameApplication::loadNewGameSessionMap`): its load events and a mod's `map_enter` observers see the cause
`new_game`; a map move gives `travel` and a load `load` (`mods/content_lua.yml` counts each).
The root key `mods:` (beside `id`, `world`, `mode`) gives it a mods folder, as the game reads one ([named and content
mods](../../docs/NAMED_MODS.md)): `enabled.yml` and one folder per mod (`<id>/mod.yml`, format 1 or 2).

- `mods: {fixture: <folder>}`: the folder, relative to the scenario file, is copied into a folder of the run
  (`openyamm_scenario_mods/<id>-<random>` in the temporary folder, removed when the run ends, however it ends), so a
  `mods enable` or `mods disable` in the run changes only the copy. A fixture that cannot be copied fails the run.
- `extra: [<folder>, ...]` beside `fixture`: mod folders elsewhere in the repository, each relative to the scenario
  file like the fixture (`../../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle`), copied into the run's folder
  beside the fixture's own mods under its folder name. A fixture uses it instead of a link to a mod kept elsewhere:
  the mod folder reader and the installer refuse links, and Windows checkouts break them. A missing folder fails the
  scenario's loading; one whose name the fixture already has fails the run (`mods/content_two_mods.yml`).
- `enabled: [ids]` beside `fixture`: written as the copy's `enabled.yml` in place of the fixture's; `enabled: []`
  turns every mod off (`mods/named_mod_off.yml`).
- `mods: {user_data: true}` (alone, no `fixture`, `extra` or `enabled`): the user data's own `mods/` folder (`--user-data
  <folder>` gives `<folder>/mods`, else the working folder's `mods/`), not copied. `tools/run_game.py --mods` uses it
  for its preparation run ([Desktop game runs](../../tools/RUN_GAME.md), "Mods").

The game mounts the mods at the start of the run, as at a game start: the steps cannot switch one on. What it made of
the folder is in the output (`Mods: <id> <version> is on (<name>)`, `is refused: <reason>`, `enabled.yml lists <id>,
which is not installed`) and in the console's `mods` line, which needs no setting in a scenario:

- `console: {line: mods, expect_contains: "<id> <version>: on, content mod"}` for a format 2 mod that is on
  (`<id> <version>: on (<name>)` for a format 1 mod); the other states read `<id>: refused, <reason>`,
  `<id>: off`, `<id>: listed in enabled.yml but not installed`, and after a switch in the run `off from the next
  start` or `off; listed for the next start` (`mods/named_mod_on.yml`).
- `console: {line: mods enable <id>}` and `mods disable <id>` write the copy's `enabled.yml` for the next start; the
  mods of this start stay.
- `{scenario_dir}` in a console line is the scenario file's folder, so a folder the line names does not depend on the
  run's user data folder: `mods registry fixture {scenario_dir}/../../fixtures/mod_registry/site <key>`
  (`mods/registry_install.yml`).

Saves with mods: `save_game: {name}` then `load_game: {name}` round-trips the mods' state (a content mod's records and
its items in the packs). For loads the mods must refuse, `save_game: {name, content_mods: [ids]}` keeps only those mods
in the save's record (a save made without the others), `save_game: {name, as_ruleset: maw}` rewrites it as a MAW save
(its load checks the mods under MAW before switching), and `load_game: {name, expect_failure: true}` passes only when
the load is refused and the game in progress stays (`mods/content_mod_maw_failure.yml`). `expect_status: "<text>"`
beside it (since 2026-12-20, RT) names the refusal: the load must be refused with that text in its status line (the
player's sentence, "This save was made without the mod ..."), so a damaged save or another failure does not pass for
the refusal meant; the output has a `LOAD REFUSED <name>: ...` line with the reason. Check the game in progress after a
refusal with values changed after the save (gold, an item), so that a partial load would show.

What a mod adds is checked with ordinary steps; those the mod scenarios lean on:

- `assert: {qbit_set: [ids], qbit_clear: [ids]}`: quest bits on and off (a mod's own QBits from its declared range).
- `assert: {inventory_any_member: [{item_id, count | min_count}]}`: `count` exactly that many across the party's packs,
  `min_count` at least, neither at least one; `assert: {held_item: {active, item_id}}`: the item on the cursor.
- `assert: {dialog: {active, house_dialog, source_id, action_label_present: "<label>", action_label_absent:
  "<label>", text_contains}}`: the open dialogue, an action offered or not offered by its exact label (a topic shown
  only after a quest is taken).
- `assert: {quest_marker: {npc | house, state: none | in_progress | ready, map_door, hand_ins: [{npc, qbit, state}]}}`:
  the hand-in `?` of an NPC or a house's door ([quest markers](../../docs/QUEST_MARKERS.md); a mod's `hand_ins`
  generate it), as the game draws it: read from the session's marker cache, which the frames refresh (since
  2026-12-20, review S5#10; let a frame run, `advance_runtime: {seconds: 0.1}`, after a topic changed it). A house's
  state is its door marker's; an NPC's is the marker over its placed actors and its records in the door markers.
  `hand_ins` lists exactly the door's records (an NPC's: its own), in order, as the journal map's hover shows them.
  Scenarios draw the markers whatever the local Quest markers setting.
- `play_lua`'s `journal_quest(qbit)` returns the journal line of that QBit as the journal shows it (nil when hidden).
- `assert: {music_playing: {track, file}}`: the music the audio system streams once three seconds of its fades have
  run (the last map's track out, this one's in), by track number and file; `music_track` and `music_file` are only the
  map's choice. `mods/bloodmoon_isle.yml` checks the mod's track on its isle and Evenmorn's own after the return.
- `play_lua`'s `initiative("member", index)` and `initiative("actor"[, index])`: the initiative of that entry of the
  turn-based queue (the first actor's without an index; nil when not queued), and `action("attack")`,
  `action("pass")` press the keys: a fight played through the turn queue (`mods/content_turn_based.yml`).
- `press_interact: {pose: {map, x, y, z, yaw_degrees, pitch_degrees}, expect: {kind: event_target, name: "<text>"}}`:
  the Use key from that pose must pick a clickable face or decoration whose hover text is `name` (a map addition's
  entrance), and runs its event; `expect: {kind: none}` passes when nothing is picked.
- `select_topic: {match_label: "<text>"}` picks a dialogue line by its text; `select_topic: {kind:
  map_transition_confirm, action_id: 0}` answers an entrance's "Enter ...?" prompt with its confirm line (action 0;
  `kind` names it for the reader).
- `execute_event: {id}` runs a map event (a content mod's map additions take the events from 62000 in `enabled.yml`
  order), `lua_event: {source: "evt.EnterHouse(489)"}` runs Lua as a map event, `advance_runtime: {seconds,
  present_dialogs: true, follow_map_move: true}` opens the dialogue and carries out the map move the event asked for,
  `load_map: {map}` goes to a map (a mod's new map by its file name), and `play_lua`'s `loot_chest(event_id)`,
  `take(item_id)`, `pack_items()`, `item_count(item_id)`, `remember`/`recall` play a hand-in as a player does.
- `console: {line: coop shop, expect_contains: "stock of <house>: <n> things"}` lists the open shop's stock and
  `coop shop buy <slot>` buys from it; both work in single player too, with no co-op session (a mod's shop, its
  stock saved: `mods/content_two_mods.yml`).
- `assert: {runtime_event_variable: {id, member_index, value | min}}` reads an event variable as the scripts'
  `evt.Cmp` does (`id: 39` is ActualMight: a worn item's bonus counts once).
- `play_lua`'s `shop_slot(slot)` returns the item id on that slot of the open stock screen (0 when empty) and the price
  a click on it charges, so a purchase is checked by its item and exact gold (`gold()`, `item_count()`), a refused one
  by nothing changing (`mods/content_two_mods.yml`).
- `assert: {actor_count: {monster_ids: [ids], not_monster_ids: [ids], near, min, max}}`: living actors of any of those
  monster rows (a mod family's tiers), or of none of them; with `near` and `max: 0` it shows that only the family
  stands at a spawn point (`mods/bloodmoon_isle.yml`).
- `damage_actor: {all: true, monster_ids, name, limit: <n>}` hurts at most `n` of the actors it selects, the first by
  index: one actor of a spawn, to check that a kill credit waits for the last one (`mods/content_map_operations.yml`).

A short one, a mod's new boat route and its quest topic:

```yaml
id: mods.my_mod_route
world: mm7
mode: faithful
tags: [mods]
mods:
  fixture: fixtures/my_mods        # enabled.yml + my_mod/mod.yml
steps:
  - new_game_flow: {start_map: out09.odm}
  - advance_runtime: {seconds: 0.5}
  - console: {line: mods, expect_contains: "my_mod 1.0.0: on, content mod"}
  - lua_event: {source: "evt.EnterHouse(489)"}
  - advance_runtime: {seconds: 1, present_dialogs: true}
  - select_topic: {match_label: "to My Isle"}
  - advance_runtime: {seconds: 1, follow_map_move: true}
  - assert: {map: myisle.odm}
  - save_game: {name: arrived}
  - load_game: {name: arrived}
  - assert: {map: myisle.odm}
```

The full example is `mods/bloodmoon_isle.yml`: the example content mod (`examples/mods/bloodmoon_isle/mods`, as its
fixture) played from Evenmorn's boat and a map addition's brazier to the quest's hand-in, with markers, a chest in the
mod's dungeon, a save and a load. The others: `mods/content_map_additions.yml` (two mods add to one shipped map),
`mods/content_mod_maw_failure.yml` (refused loads), `mods/named_mod_on.yml` and `named_mod_off.yml` (format 1 mods,
a refused and a missing one), and the two-mod milestone on `fixtures/content_two_mods` (`fc_trader`, which requires the
example, copied in by `extra`): `mods/content_two_mods.yml` (a mod's shop, NPC and hand-in on the other mod's map, a
ring's `item_effects` on the sheet and in ActualMight, saves with and without the second mod),
`content_two_mods_order.yml` and `content_two_mods_required_off.yml` (a required mod listed after its dependant, or
off: the dependant refused) and `content_kill_credit.yml` (`kill_credits` on a mod's own map, once per kill). Run
them each through `tools/heavy.sh 6` with a fresh user data folder: `./build/game/openyamm --user-data "$(mktemp -d)"
--headless-run-scenario tests/scenarios/mods/<name>.yml --scenario-no-color`, or all of them with
`docs/plans/modding_finish/scripts/mod_scenarios.sh`. `mods/content_journal_lines.yml` fails on purpose until a
known bug is fixed (a mod's journal lines show before their QBit is set; its header says where).

## A party down fails a playthrough step (D-82, 2026-11-21)

A scenario tagged `playthrough` or `side_quest` fails at any step (except `party_defeat`) after which no member can
act (all Dead, Eradicated, Petrified, Paralyzed or Unconscious: `Party::hasActableMember`, the game's defeat rule in
`GameApplication::shouldTriggerPartyDefeat`). Headless runs never run the defeat themselves, so before this a story
went on with a party the game would already have defeated. The failure names the step and each member's conditions:
`PARTY DOWN after step 12 (the game would run its defeat here): member 0 Dead | member 1 Paralyzed | ...`. Other
scenarios, among them those that test a defeat, are not checked.

## Co-op scenarios (2026-11-19)

`coop/` holds the scenarios for several players in one game with no network (slice D of
`docs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`, "Two players as built"). They are not in the release list.
The local player is player 0; the console adds the others.

- `console: {line: "coop on"}` starts a session and `coop add [dx dy]` adds a player with a copy of the local party
  beside it. `coop pose <p> x y z` places a player, `coop damage <p> <amount>` hurts every member, `coop mark <p>`
  notes its hit points for a later `coop check <p> hp_lost`, `coop remove <p>` takes the player out and `coop show`
  lists everyone (a player in the air by Fly is marked `flying`) and a waiting travel proposal.
- `coop check <p> <hp|max_hp|hurt|xp|skill_points|actions|gold|food|down|day|auras|followers|quest_items|bag_items|
  pouch_items> <op> <value>` fails the step when the comparison does not hold (`day` is the game day counted from the
  start, the same for every player; `auras` the number of auras the ruleset keeps for that party; `followers` the
  NPCs following it (`net_guest_turns_in_dwarves.yml`); `quest_items` what lies in the world's quest pouch as that
  party sees it; `bag_items` what lies in its members' open bags; `pouch_items` what lies in the party's own pouches,
  where MAW keeps potions; `skill_points` its members' unspent ones; `actions`, for player 0 in a network session
  only, the swings, shots, casts and talents the game's own character has begun, as the other games' bodies of it
  show them: `net_solo_guest_swing_rate.yml`).
- `coop targets [radius] [most switches]` (a host's console) lists every living monster hostile to the party, within
  the radius of the local party when one is given, with the player whose party it fights and how often it has turned
  from one player's party to another's ("actor 5 Grey Wolf fights player 0, 0 switches"). With the third word the
  line fails when a monster turned more often than that (`net_aggro_two_attackers.yml` and its indoor twin).
- `coop net` ends each other player's line with the member of its party that stands for it and the party's gear
  tier ("member 2 gear 3"), then the last thing its body showed doing ("action 3 cast": the count of its actions
  and melee, shot or cast). `coop avatar [member]` picks the member of the game's own party the others see (1 the
  first), or says who it is.
- `coop propose <map file>` proposes a trip to the other players as an exit taken would; the vote's window is then
  answered with `select_topic: {match_label: "Travel"}` and the like (a host's needs
  `advance_runtime: {present_dialogs: true}` first). `coop sync [player]` gathers the players for a test.
- `coop stepout` (a guest's game) leaves for its own game with the seat kept, `coop stepback` joins that session
  again where the game can by itself (a scenario joins again with `coop_join`, which takes the seat as well), and
  `coop away` says what this game is away from, or how many seats a host keeps.
- `coop chest <p> [show|take|close]` reports the chest that player has open, takes everything from it or closes it.
- `coop petattack <p> <actor|last>` runs that player's pet Attack order on the host as its game would send it, even
  one its game refuses, and fails when the host refuses it (`net_summoner_hud_live.yml`).
- `coop vote <p> yes|no` answers a travel proposal, `coop vote force` forces it and `coop return <p>` brings a
  downed player back.
- Steps for another player: `party_attack: {player}` (with `kill: true` the step ends on the kill and the target is
  not healed between blows), `cast_spell: {player, target_player}` (`target_player` names whose character
  `target_member` is), `lua_event: {player, source}` and `spawn_actor: {near_player}`.
- A scripted move out of a dungeon opens the transition prompt, in a single-player game too, so a travel vote is
  tested from an outdoor map.
- `item sort <quest|alchemy|crafting|loot>` (any game's console) presses a pouch's Sort button
  (`InventoryBags::sortPouch`). A guest's game only shows the world's quest pouch: its `item sort quest` and its
  `play_lua` `take(item_id)` of a quest-pouch item are refused with the status line the player gets, which
  `console: {line, expect_refusal}` and `take`'s second result check (`net_quest_pouch_guest_readonly.yml`).
- `coop dialog <p> [<choice>|close]` shows the dialogue the host keeps for that player, makes a choice by its place
  or closes it. `coop rest [<p> yes|no]` shows the rest that is asked or answers it for a player; the console's own
  `rest heal <minutes>` asks. `coop shop [buy <slot>]` shows the stock screen the local player has open and buys.

Two games in one scenario (slice E, "The replica as built"): the step `coop_guest: {}` makes a second game in the
same process, and a step with the key `game: guest` beside its kind runs in that game (its own new game, console,
asserts, casts). `coop_join: {expect: joined}` lets the first game host and the second join it through the real
messages. From then on every frame of one game is a frame of the other: the frames of `advance_runtime` and, since
2026-11-28, of a key held by `press_action` (before, a held key ran its own game alone, the session and the line
standing still, so a guest holding Attack struck once). `coop net` in either game reports the connection and the
traffic, on the host also how many states of its character each guest was sent. The harness holds two games: what
needs two guests (one guest's changes not adding to the states another is sent) is checked with real games,
`tools/coop_local/run.py maw_3_solo`. The `net_*.yml` scenarios are the examples.

- `coop_join: {expect: joined, character: <name>}` joins with the character file of that name
  (`saves/characters/<name>.oychar` in the run's user data folder) and not with the guest game's own character. The
  console's `coop character save <name>` writes such a file from the game in progress, `coop character` lists the
  files and `coop character write` writes a joined guest's file now (`net_character_file.yml`).
- `coop say <words>` says a line to the other players, `coop ping [x y z]` points them at a place and `coop chat`
  lists what was said and what is pointed at (`net_chat_and_ping.yml`).
- `coop keep <name> [replace]` in a guest's game saves a copy of the host's whole world with the guest's character
  as `saves/<name>.oysav`; `load_game: {path: saves/<name>.oysav}` loads it (`net_world_copy.yml`).
- `coop_network: {delay_ms, jitter_ms, loss_permille, seed}` (a host step, after `coop_guest`) makes the line between
  the two games bad both ways, from then on and for a join that follows: everything is late by `delay_ms` and up to
  `jitter_ms` more; what must arrive still does, in order; of the messages where only the newest counts (where
  monsters, missiles and players are) `loss_permille` in a thousand are lost and an overtaken one is dropped. An empty
  map makes the line good again (`net_bad_line.yml`).
- `tools/coop_bad_line/run.sh [delay_ms] [jitter_ms] [loss_permille]` runs every `net_*.yml` over such a line (a copy
  of each gets the step). The scenarios' waits are written for a good line, so much more than 100 ms each way fails
  them for being late.

**Shared skills, shared pouch, gifts, Cover and horseshoes (2026-12-23).**

- `coop/net_session_rules.yml` (all on in both games of a session, nothing alone; `coop rule`, for tests, is the host's),
  `coop/net_shared_skills.yml` (a guest without Merchant pays the host's price, its own while the rule is off),
  `net_shared_skills_guest_lends.yml` (the other way round, MAW with Solo Run, and after the guest left),
  `net_shared_skills_map.yml` (after a change of the map) and `net_shared_skills_host_stops.yml` (the rule switched during
  a travel vote, and the session ended, with a shop open). A scenario that checks what a guest pays beside a host with
  Merchant (the fixtures' cleric knows every skill) turns the sharing off first, `coop rule skills off`, as
  `net_guest_buys_ride.yml` and `net_guest_house_services*.yml` do.
- `coop/net_shared_pouch.yml` (and `_maw_solo`, `_maw_party`): one sword from the guest through the pouch to the host
  and back, counted in both games at every step; the chat's lines; the rule switched off while the pouch holds things.
- `coop/net_shared_pouch_two_takers.yml`: a 400 ms line; two takers of one item, and requests sent twice.
- `coop/net_shared_pouch_kept.yml`: the pouch after the guest left and came back, after a save and a load, and not in a
  world copy.
- `coop/net_shared_pouch_clicks.yml`: the same by clicks in a guest's game, on the inventory page and beside a chest.
- `coop/net_shared_pouch_sale.yml`: sales by a guest and by the host at a shop's Sell screen, the gold in both games, one chat line for two sales, and no sale without that screen.
- `coop/net_shared_pouch_sale_waiting.yml`: a 400 ms line; a sale of the guest's own sword while its shared sale waits.
- `coop/net_shared_pouch_loot.yml`: a guest's Share loot, and one chat line for two takes.
- `coop/net_shared_pouch_look.yml`: an unidentified thing in the pouch, looked at without the skill and then with it.
- `coop/net_shared_pouch_leave_early.yml`, `_dead_line`, `_host_stops`, `_map_refused`: a request under way when the
  guest leaves or steps out, the line dies, the host ends the game, or the next map does not load.
- `coop/net_shared_pouch_trash_mixed.yml`: Sell trash with own and shared things in one go.
- Console, for testing: `coop refuse_map` (the host's next map does not load in this guest's game).
- Console: `coop pouch show|hold|put|loot|take|look|sell|find [item id]` (`find`: a thing as if picked up, in the new loot pouch), `coop check <player> shared_items`.
- `combat_log` has a key `cover_max`. `coop/net_maw_cover_*.yml` and `net_maw_guest_retaliation.yml`: Cover between players and what it earns.
- `read_letter(item_id)` in `play_lua` is a click on a letter in a pouch the game only shows: true when it opened, stayed
  after the click was let go, and closed with the next one (`net_guest_reads_letter.yml`).
- `escape()` in `play_lua` presses and releases Escape over play: it calls off a spell that waits for its target, or closes
  the open window (`net_guest_scroll.yml`).

**Running them all, and the line (2026-11-28).** `tests/scenarios/coop/run.sh [name pattern ...]` runs the folder (or
the scenarios a pattern names: `'net_mm9_*'`) one after another, each through `tools/heavy.sh` with a user data
folder of its own, and prints a line each; `OPENYAMM_BIN=<binary>` picks the game, logs go to `output/coop_suite/`.
`COOP_LINE="40 10 0" tests/scenarios/coop/run.sh` runs them over a line of 40 ms each way with 10 ms of jitter and no
loss. Run it both ways after any change to `game/coop/`, a world runtime's replica side or `Party`'s mirror: two games
in one process answer each other within the frame, and a fault that needs an answer to be late never shows there (a
guest's recovery frozen by its own changes, a gain counted twice: `net_solo_*.yml` and
`net_guest_gains_once_slow_line.yml`, which therefore set their own line). When a report comes from people who play
together:

- Reproduce it on the kind of map they play. MM9 is all indoor maps (rooms, people without click events, breakable
  walls, sliding and turning movers); Dagger Wound outdoors, where most of these scenarios play, has none of that
  (`net_mm9_*.yml`, `net_destructible_*.yml`, `net_quest_pouch_*.yml`, `net_aggro_two_attackers_indoor.yml`).
- Check the same thing in a game of one first. Two of the seven reports of 2026-11-27 were not co-op's
  (`mm9/maw_artifact_weapons.yml`, `mm9/traininghall_pushers_push.yml`).
- Write the scenario so that it states what is right and fails; then fix; a late join, a rejoin and a slow line
  are cases of their own.
- For what is only drawn (the solo HUD's marks), `tools/coop_local/run.py <session> --hidden --then ... --capture`
  starts real games on this PC and saves each one's picture ([Co-op on one PC](../../tools/coop_local/README.md);
  the MM9 sessions are `mm9_2_parties_maw_solo_play` and `mm9_2_parties_solo_play_standard`).
