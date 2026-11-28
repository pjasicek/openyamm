# Lane KS: death clip playback speed (map 1, Kreegfall)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md). Scope: the user's note after playing Kreegfall, "check the
death animations of the stuff, likely should be 2x faster or something": measure every Hesper creature's death clip,
compare with MM6-MM8, speed up through bindings only (no clip re-export), keep scripted effects in time.

## State

2026-11-25: done. Rates in the source bindings and the root (build.py); build-hesper rebuilt; kill tours before/after
on Kreegfall; slice route passes.

## Done

- **How a death plays**: the AI's Dying state lasts the native sprite's death (`SpriteDying` row, 0.6-1.25 s for
  Hesper's rows); the model plays its death clip in real time from the blow and, when longer, finishes it in the Dead
  state (`WorldFxSystem.cpp`, `deathClipTime`), then holds the Dead clip. No binding could change the clip's rate
  (`gait_rate` is the walk/run only), so the clip length was the death length.
- **Engine** (opt-in, default 1 = every other world unchanged): actors.yml `death_rate` (0.25-4) scales the death
  clip's time in Dying and in its Dead-state continuation (also the burn path); its clip events and sounds follow.
  `game/fx/WorldFxSystem.{h,cpp}`, documented in `assets_dev/worlds/mm6/models/README.md`.
- **Measured** (clip lengths and the time by which 90 % of the joint motion is done, t90; scripts in
  `tests/ks_deaths/`): MM6-MM8's 184 installed death clips: length median 1.32 s (p10 0.75, p75 2.20, p90 3.63),
  t90 median 0.95 s (p75 1.57, max 2.93); MM sprite deaths 0.62-0.94 s. Hesper before: Drudge, Trooper, Gloamer,
  Pyre-Gog, Sin-Harvester 4.60 s (t90 2.6), Cinderling 3.17 (2.67), Gullet Maw / Ganglion 2.60, Custodian 2.00, Brood,
  Crawler, Bloat, Pit Lord 1.5-1.6, the rest 0.6-1.25.
- **Rates** in the source bindings (`level_generation/creatures/hh_*/binding.yml`, `death_rate:` lines marked
  `lane KS`): 2.0 Drudge, Trooper, Gloamer, Pyre-Gog A-C, Cinderling A-C; 1.6 High Pyre, Crucible Mother,
  Sin-Harvester (bosses keep weight); 1.5 Brood A-D, Crawler, Bile Bloat A-C; 1.25 Brood Mother, The Swollen, Pit Lord
  A-C, Drone, Grafted Custodian, Gullet Maw, Ganglion. Unchanged (already in range or timed): hounds, cerberus,
  Ashkites, Sentinels, Overseer and Vharg (burn), pods and egg clusters (0.6 s burst/husk swaps), Ossuary Tyrant.
- Effects: the Bloat's cloud, the egg's acid and the ganglion's Lua (Maw swallow) start at the blow (onDeath, kill
  hook), not on a clip event; the Bloat's burst in its clip moves from 0.30 s to 0.20 s, closer to the cloud. The
  ganglion's and Maw's glow swaps are in their clips and scale with them.

- **Check in a running game**: `tests/ks_deaths/` (make_tours.py, run.sh, sheet.py, route.sh): desktop input tours on
  Gate Mesa (arena cleared, each family summoned friendly and immobile at one spot, `actor damage last`, captures at
  nominal +0.15 to +5.2 s; capture overhead makes real times somewhat later). Sheets (before row over after row):
  `output/hesper_hive/KS/deaths/sheet_a.png` (Kreegan, hounds, Cinderling, Pyre-Gogs, machines, Ashkite) and
  `sheet_b.png` (pod, Brood, Brood Mother, crawler, Bloat, ganglion, Maw, Gloamer, Pit Lord, Tyrant, Sin-Harvester,
  egg). The 2x families lie still and turn into their satchel about 2 s sooner. The "before" run used the root with
  the rates stripped, then build.py restored them. The Ashkite's blow failed in the after run (an unchanged family).
- **Slice route** `tests/slice_route.yml`: passes (180 steps, `output/hesper_hive/KS/route/slice_route.log`).

## Next

- Seen, not changed (same before and after): the Gullet Maw, ganglion and spawn pod bodies vanish 1-2 s after
  death without a satchel; the egg cluster's hatchlings crowd its frames.

## Requests
