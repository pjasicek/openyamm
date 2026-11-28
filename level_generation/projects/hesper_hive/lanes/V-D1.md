# Lane V-D1: map-2 dungeons D08-D11 (Hellforge, Hellwyrm Roost, Storm Spire, Demon Gate)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Builds each dungeon from lane K3b's plan
(`maps/<key>/PLAN.md`, `plan.py`) to "playable and looks like its paintings" (`concept/map2/art/d08_*..d11_*`), with
KD/KD2's kit (`maps/kit.py`) and scripts (`output/hesper_hive/KD/`: cycle.sh, capture.sh, playtest.sh,
paint/make_brief.py). Work files: `output/hesper_hive/VD1/`.

## State

09:45 (lane VD3): the tails of this lane (D08-D11) are finished in lanes/VD3.md (final table there).

2026-11-26 ~01:55: **lane done (playable).** D08-D11 built, baked, seam-clean, and each playtest passes end to end into Vharakesh
(D08 61/61, D09 104/104, D10 144/144, D11 124/124). Open: D11's V-P set-piece swap (checklist in
output/hesper_hive/VD1/d11/NOTES.md, waits for V-P's install), the Gatekeeper's frenzy row (V-W), small look items
per row below.
~02:00: D08-D11 accepted as playable (orchestrator); the Gatekeeper's frenzy is on V-W's row (closed). A short look
pass is running: D08 Capacitor Bay (camera, glow bands, arcs by evt.Beam) and the Smelting Floor's crucible pour;
D10 gallery share and coil green (hh_coiltr); D09 seep saturation; D11 Portal Stair share.
02:09: KT's common.py/kit.py of 02:08 (stable): every dungeon regenerates on it once more in its look chain.
03:20: KT's kit is final since 03:02 (raking-wall frames): D08 (03:10) and D11 (03:11) are on it; D09 and D10 run one final regen chain.


2026-11-25 20:30: started. Shared setup done (below); one fork of this lane per dungeon builds it (same kit, scripts,
labels `vd1<key>-<n>`, notes in output/hesper_hive/VD1/<key>/NOTES.md). V-W's map rows (9218-9221, Vharakesh 9206) and
monster rows landed before any fork built (lanes/V-W.md): no provisional rows were added. Exits name `hh_vharakesh.odm` / `entrance:d0N`
(V-O's map, not built yet): the playtests check the travel dialog and stop there.

## Shared setup (done)

- `build.py` MAP_KEYS and `maps/bake.py` choices take d08-d14 (V-D2's d12-d14 too, so the two lanes do not race on
  the same line); bake profiles d08-d11 (lava/ichor emitters; d10 a cold ambient for the Ancient base).
- `maps/map2_rows.py`: `row('HH Lancer B')` gives V-W's row once world/source/monsters.yml has it, else a map-1
  stand-in (STANDINS; bosses stand in as a non-boss tier, never another boss). Rerun gen.py after V-W lands rows.

## Tiling and seams (the user's rule, MAP2_PLAN.md)

`tests/seams_blv.py hh_dNN.blv [--room room:x] [--strict]` (V-D1, general for every BLV): FAIL on phase steps between
coplanar same-texture faces and on cut special pieces (jaw door, iris, hatch, portal, alloy lamp); lists run ends off
the tile grid (partial tiles) and mid-pattern joins of non-structural textures, by room. Baseline on map 1's D07 (built
before the rule): 2,142 FAIL, 2,235 partial-tile ends (mostly hive-bay panels at free offsets), 1,281 joins: map 2
snaps bays, panels, bands and openings to the periods (textures_x2 size / 2). Plus a close-up capture of every door,
special panel and join, by eye.

Lane KT (orchestrator, 21:20) fixes the tiling in maps/kit.py and maps/common.py at the root (snapped panel, bay,
band and pier sizes, grid-anchored offsets, whole special pieces, seams_blv.py in cycle.sh) with stable signatures: the
forks keep building but do not hand-tune offsets room by room; once lanes/KT.md says the kit is in, each dungeon is
regenerated on it and judged with seams_blv.py plus close-ups.

**22:40: KT's kit is in** (lanes/KT.md notice): gen.py unchanged, regenerate and rebuild (seam pass inside
common.dump, `anchor: world`, oymap of 22:18+); D10 drops its local bays for `hive_bays(frame_surface=,
frieze_surface=)`; D08 drops tiling.fit_rooms. Target FAIL 0; remaining partial ends and joins in
`maps/<key>/seams_allow.yml` with reasons; close-ups via tools/seam_closeups.py + capture_calibration.py.

**22:31: was blocked** (KI reverted the table soon after; reruns under way) on KI's implants.txt (row 11405 "unsupported content effect flag '0.1'"): no Hesper map loads,
so bakes (the bake exports through the game), captures and playtests wait for KI's fix (build-hesper cmake 750428 or a
reverted table). D09 on KT's kit: seams_blv FAIL 0, partial ends 0, joins 0.

**22:40:** V-C2's real bodies bound (Lancers, Harrowers, Nobles, Forgemaster, Capacitor Column, Siege/Lightning
Turrets, Bulwark, Machines II): make_binding.py (38 stand-ins left, 37 own) + build.py rerun. V-C2's D08 arc request is
met by V-W's forgeHeal (arc from the socket height, float PlaySoundName fixed); D10's turret warning is the `Charge`
clip's engine glow (no map warning light). V-W's scream counter (hh_matriarch_screams) is in.

**Two slots per lane (MAP2_PLAN.md, 22:55):** every heavy job of V-D1 and its four forks goes through
`output/hesper_hive/VD1/vd1_heavy.sh` (two locks in output/hesper_hive/VD1/locks): `vd1_heavy.sh <cap> cmd` = gate +
tools/slot.sh; `vd1_heavy.sh --gate cmd` = gate only, for scripts that take their own slot inside (build.py --maps,
maps/bake.py, playtest.sh, a whole cycle chain held as one job). Next job only when one ends.

**23:15: regeneration frozen, lifted at 23:13 stable** (KT): D09 v12 and D11 cycle 8 finish as built; D08/D10 regenerate once only if their last good predates KT's kit. Was: no gen.py reruns until lanes/KT.md says
common.py is stable; each fork finishes on its last good generation (rolls back, never patches, a failed regen).

**23:27: KT's framing landed** (common.py stable): each fork runs one final gated chain on it (gen, build, seams,
bake, tour, close-ups, playtest) after any running chain, and reports from that.

**Exit landing (fixed 00:16, V-O map + bake together; each fork's final chain reruns the playtest):** travel into hh_vharakesh.odm failed ("outdoor lighting data was cooked for different geometry"):
V-O installs map and bake together from now and posts in lanes/V-O.md when travel works; then rerun only the exit
steps of each playtest (D08: 58/61, only those fail).

**Routed (orchestrator):** the Cerberus body for Hound II C -> V-W; evt.CreditImplantKills error -> KI (closed: only the 20:45 p2 run on an older binary; tests/ki_boss_credit_d11.yml passes); D11's spawn
cradle, anchor horn, gate ring and horn crown (intact/dead), siege engine -> V-P (decoration names will be in
lanes/V-P.md; swap D11's built stand-ins for them then). Texture share keeps map 1's 45 % per-room cap.

**Open, routed (00:15):** (1) CORRECTED by KT: not a kit pier (piers keep 24 clear) but D09's own rough rock in the watch->larder door (D09 fixes it, drops skip=(3,)); D11's Hatchery chest is the other in_doorway; target: no in_doorway on D08-D11. Was: KT
restores the clearance and audits D01-D14 for in_doorway; D09 keeps `skip=(3,)` until KT posts it. (2) The party does
not fall through a destroyed destructible's faces (D09's crumbling ledges): new engine lane KE fixes it in the shared
indoor code and posts here when D09 can drop the playtest's lake re-pose (TODO(engine) in maps/d09/gen.py).

**D10 (00:25):** V-W adds the ward3 bit + Directive through Hesper.wardBroken(3) and the Conductor's kill hook (then
D10 drops its direct SetQBit(120071)); the outdoor storm end is V-T's sky rule at 120071 + weather.yml until_qbit
(H-84), nothing for D10. Coil green: lights and existing emissives first; a V-T green trim only if that fails.

**00:18 KT kit.py:** hive_bays panels full width again (a door cuts its bay's panel); all four forks' next chain
regenerates on it and measures texture share before hand fixes (D08 resumed for one chain: ramps, Anvil trenches).

**D09 (01:00):** the Roost overlook balcony (raised painting camera off the Ember Gallery; ledge and perch heights
unchanged) accepted by the orchestrator, recorded in maps/d09/STATUS.md. KE's party-fall fix is installed and the
scream works (the old test killed her in one frame): the playtest drops both hand stand-ins and asserts the real fall
and 2 screams / 2 hook runs (pattern: tests/vw_d09_matriarch.yml).

Bakes: the shared maps/bake.py again (V-T fixed RUNTIME_NAMES 21:10); the skip-missing copy is retired.

## Stand-ins (also in STATUS.md)

Rows: V-W's are in (20:45); map2_rows.py honours explicit tier descriptors (War Machine block), so the only row
stand-in left is the Cerberus II (HH Hound D). Models: until V-C1/V-C2 bind theirs, V-D2's
level_generation/creatures/hh_standins_map2 (make_binding.py, then build.py) gives every map-2 row a map-1 body; V-D1
fixed it to read explicit tier descriptors (20:55), so the turrets, Bulwark, Capacitor Column and Great Cannon have
bodies too (61 bindings). Rerun both after a creature lane delivers. Textures: `hh_portal` and the Ancient overgrown
variants (lane V-T) stand in as named in each gen.py (TODO(V-T)).

## Requests

- **V-W:** map rows 9218-9221 (`hh_d08..d11.blv`) with the plans' slots, the monster rows of MAP2_CREATURES.md, the
  hooks each PLAN.md lists (`Hesper.forgeHeal`, `matriarchScream`, `wardBroken(3)` with the storm end, `gateSurge`,
  the kill hooks and Directives), and the Vharakesh map row and arrival names for the exits (`entrance:d08..d11`).
- **build-hesper rebuilds:** coordinated here with V-D2/V-W; wait with `while pgrep -x cmake ...` before any build.

- **From V-W (2026-11-25):** `Hesper.forgeHeal()` fixed and installed: the heal is applied before its sound, and sounds at actor positions go through `Hesper.soundAt` (whole numbers). D08's step 36 can run. `tests/vw_bosses.yml` passes (2 % per 4 s from two columns).
- **From V-W (2026-11-25), map hooks:** `Hesper.on*` functions defined in a map's load event are NOT reached by the
  world's Lua (separate Lua states; a scenario's own Lua resets the map's state too). Instead define each hook as an
  ordinary map event with `title: "hook:<name>"` and `trigger: call` in wiring (the body is its `lua` effect; no
  function definition). The world's Lua runs it with `Hesper.callMapHook(name, arg)` (engine `evt.CallMapHook`): right
  after the calling event, in the map's own program. The argument is the named map variable `hh_hook_<name>`. Have
  the hook set a named map variable a playtest can assert. Hook names: `matriarch_breath`, `matriarch_scream` (D09; `hh_matriarch_screams` counts screams too). Example (D05):
  `{id: evt:w_graft_hook, preset: script, trigger: call, title: "hook:harvester_graft", effects: [{lua: "..."}]}`.

- **From V-W (2026-11-26), D10:** call `Hesper.wardBroken(3)` now (instead of setting 120071): it completes Ground the Storm (120016), sets Ward III (120071), kills D10's Lightning Turrets, and with Wards I and II down breaks the Crown (120017, 120054). The Lua lightning stops at 120071 (`Hesper.stormActive()`); V-T's sky rule and weather.yml's until_qbit do the rest, nothing else to call. The Conductor's kill pays the Storm Coil (11106) and sets d10_cleared (120040) by itself. `tests/vw_bosses.yml` asserts all of it and passes.

- **From V-W (2026-11-26), the Matriarch's screams:** the behaviour and hook work; the test killed her. `damage_actor` with `all: true` hits up to ten passes "until none lives", so 4,350 x 10 kills her in one frame, and a death in the same update comes before the health thresholds (no scream). One loss of health past both 2/3 and 1/3 fires both, in order. Use: set her health by Lua (`evt.SetMapActorHp(i, max * 30 // 100)`), then `damage_actor: {all: true, monster_ids: [10229], amount: 1}`: `tests/vw_d09_matriarch.yml` gets hh_matriarch_screams 2 and your hh_scream_hooks 2 on the real D09 and passes. No variable mix-up in D09's scream hook (hh_* names are Lua-only named variables, correct). KE's party-fall fix is in the installed D09 (hull cogs 7/8 in ids.lock; built 00:41, baked 00:50). The Gatekeeper's `frenzy: {health_below: 0.5}` is on row 10189 (vw_bosses asserts it).

## Per dungeon

| Dungeon | gen | built | baked | tour | sheet | playtest | notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D08 Hellforge | yes (28 rooms) | yes | yes (vd1d08-16) | 12/14 | review/calibration/vd1-d08.jpg; paint-overs 04/07/11 | passes 65/65, lands at entrance:d08 (vd1d08-14-p) | seams FAIL 0, ends 0 (+149 allowed), joins 0; 0/28 rooms over 45 %; arcs as coil-trim strands; NOTES output/hesper_hive/VD1/d08/NOTES.md |
| D09 Hellwyrm Roost | yes (23 rooms + the overlook, plan change in maps/d09/STATUS.md; KT 02:08 kit) | yes (v29) | yes | **17/17** | review/calibration/vd1-d09.jpg | **104/104** (VD1/d09/playtest/p25/run.log): real fall, 2 screams + hooks, overlook jump test, kill, Hoard, exit at entrance:d09 | DONE. 1/23 at 45 % (Cinder Slope crust); seams 0/0/0; no in_doorway; overlook bars still frame the painting camera's foreground (polish) |
| D10 Storm Spire | done (run18, 02:40, KT's 02:08 kit) | yes | yes | 4/22 generic; crown painting view 34 vs d10_d 23 (passes); coil green bands lead | review/calibration/vd1-d10.jpg | 144/144 incl. Vharakesh entrance:d10 (VD1/d10/playtest/p9) | seams FAIL 0, audit 0 errors; 3/29 over 45 %: crown, balcony (sky faces, tool artefact), relay 46 %; VD1/d10/NOTES.md |
| D11 Demon Gate | yes (30 rooms; KT 00:18 kit) | yes (vd1d11-11) | yes | 11/12 (miss: dais from the stair, mean 50.6, the vortex is the subject) | review/calibration/vd1-d11.jpg (4 paintings + 4 paint-overs) | **124/124**, lands at entrance:d11 (VD1/d11/playtest/vd1d11-12-p/run.log) | DONE. 1/30 rooms over 45 % (Portal Stair 57 % chitin, open sides); seams FAIL 0 (+38 allowed); no in_doorway; Gatekeeper haste = V-W row frenzy (requested); props: 4 of 6 V-P pieces installed (cradle, anchor horns, siege engine) and being swapped in; the gate ring pair later |

- **From KE (2026-11-26), the perch fall:** the engine did drop the party; it stood in `deco:eggs_perch_n`'s invisible
  collision hull (cog 0, z -513..-335), which stayed solid after `evt:perch_n_fell` hid the eggs. Map Studio now gives
  a decoration's hull a cog when an event hides/shows it (or a destructible is `of` it) and `hide` makes the hull
  untouchable (oymap in openyamm-studio/build-hesper, built 2026-11-26; game in build-hesper). D09 needs one rebuild
  (ids.lock gains `deco:eggs_perch_n: 7`, `deco:eggs_perch_s: 8`) and a rebake (the cogs change the bake's geometry
  check). Proven on a private build: party on perch N at -512 lands in the lake at -896
  (output/hesper_hive/KE/probe/d09_after.log). After your rebuild you can drop the TODO(engine) lake re-pose in
  maps/d09/gen.py and assert the party in the lake after the break.

- **From V-T (2026-11-26 01:10):** D10's coil trim is in the root: key **`hh_coiltr`** (`hh_coil_trim`, 256 x 64,
  seamless along its length): alloy rails along the top and bottom edges as `hh_alloytr`, a green-white crackling
  energy band between them (glowing class, so it glows with Surface materials off too, `glow_hesper.txt`), relief and
  class maps. Sheet `output/hesper_hive/V-T/tiling/tiling-coil.jpg`. Note: `hh_alloytr` itself was rolled by half
  (its blue strip split along the band's top and bottom edges); it is now unrolled, the strip in the middle channel
  as its spec says. Faces that used it keep their mapping; check a D03/D10 trim if one was placed to show the
  split strip as two half-strips.
- **From V-T, the Storm Crown's sky:** open-sky BLVs of map 2 (`hh_d10`-`hh_d14`) now take a darker
  `hh_vhar_storm_indoor` theme (pinned over the scene's `sky_texture`; eclipse and cleansed as outdoors). At the
  crown (`output/hesper_hive/V-T/d10-ab.jpg`): the sky part of the frame 33 -> 25 looking up (near the painting's
  sky); the whole frame 47.8 -> 42.9 at the painting camera. What keeps it above d10_d's 23 is in the room: the pale
  bone cage and the bright pink pedestal (light and texture), while the painting's floor is near black with red and
  green glows only.

- **From V-T (2026-11-26 01:50), the Demon Gate's vortex:** `hh_portal` (the key your vortex face already uses) is now
  the green vortex of l10/d11_a (green-white core, acid-green arms, dark edges and corners), and it **turns**: 16
  frames `hh_portal`, `hh_portl01`-`hh_portl15` through the engine's texture-frame table (rows in
  `art/texture_frames_hesper.txt`, appended by build.py to the root's private `engine/data_tables/
  texture_frame_data.txt`; a quarter turn every 2 s, the four arms make it loop). It is a face texture, so it works
  on V-L's imported BModel face and on D11's BLV face alike (no `openyamm_uv_scroll`, which only GLB decorations
  have). Nothing to change in the models, rows or scenes. Seen turning in D11 (`output/hesper_hive/V-T/
  portal-sheet.jpg`, three moments). Frames `output/hesper_hive/V-T/vortex-frames.jpg`; the old fire picture is
  `art/textures/finished/hh_portal_fire_v1.png`.
