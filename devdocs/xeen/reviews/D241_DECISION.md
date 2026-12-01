# D-241: RQ-4's two open items (W1, 2026-12-01): opt-in or default; land shade lost while the model stands

Decider (second look), 2026-12-01. Read: W1's section in `SECOND_LOOK_WORK_20261201.md`, D-238 in
`D234_D240_DECISION.md`, `tools/lighting/bake_outdoor.py` (RQ-4: lines 206-214, 428-447, 603-604) and
`bake_assets.event_hidden_cogs`, `tools/lighting/baked_outdoors/README.md` ("Faces an event hides"),
`devdocs/INDOOR_BAKED_LIGHTING.md`, the runtime (`game/outdoor/OutdoorLightingData.h`, `OutdoorRenderer.cpp`:
`outdoorFaceHiddenByEventRuntime`, `outdoorSurfaceVisualRevision`, the terrain page binding, `bakedSunDirectTexture`,
the `.lamps` sidecar), the D2/D6 scripts and M33's hooks. Pictures, full size: `output/xeen_fb/p11_w1/shots/`
`xeen_d2_sheet.jpg`, `xeen_d6_sheet.jpg`, `out02_sheet.jpg`, `rebake_after_events.jpg`, `xeen_x3_sheet.jpg`,
`xeen_x5_sheet.jpg`; side-by-side crops at full resolution in `output/xeen_fb/p11_decider_s/` (`d2_02-*`, `d2_04-*`,
`d6_05-d6_castle_nw.jpg`). No game run, no bake.

## What the pictures show

- **After the event, RQ-4 is right everywhere.** D2's two black pits, D6's three tent squares, X3's two, X5's two,
  D5's and X7's patches are gone (`rebake_after_events.jpg`, `xeen_d2_sheet.jpg` rows 5-8). That stands.
- **Before the event, the loss is real and grows with the model.** Tents (X3, X5, D6's camp): barely visible; the
  tent's own shading carries it. D2's forts (`d2_02`, `d2_04`): the blockhouse's shade in the yard and the palisade's
  band on the grass north of it are gone; the fort reads pasted on, the yard evenly lit. D6 (`d6_05`): Castle Alamar's
  west shade across the mesa is gone; the walls stand on a flat lit plateau (the hull also changed there, D-227: look
  at the ground). out02 with the key (`out02_sheet.jpg`): Escaton's Crystal loses the dark plate under its plinth and
  floats a little.
- **The time split does not decide it.** Castle Alamar stands through all of Darkside and goes at M33's end
  (`m33.sheltem` sets 111662); the party is then sent straight out to D6 (`entrance:dd17_gate`) and the map has content
  after it (`d6.sheltem_hatch`, the hatch to FD-01, M39). So the ruin is the endgame's first shot and stays for the
  rest of the merged game. D2's forts burn in an optional quest; how long each state lasts depends on the player. Either
  baked state is wrong for part of the game, and the wrong-after state is the black field D-238 removed.

## Item 1: opt-in or default

**DECISION: kept as opt-in for now; the key is retired by item 2.** Today `"event_hidden_land_shadows": false` stays
on the 13 Xeen profiles only, and MM6-MM8 and Hesper bake exactly as before (W1's proof on out02: all 16 raw passes bit
for bit). Once item 2's land-shade states exist, the key goes: every outdoor profile whose script hides a cog bakes its
base page as before RQ-4 (every face that stands at load casts, so MM6-MM8's base bytes are unchanged) plus the states,
and the shade leaves with the model in every world. No MM6-MM8 or Hesper map is re-baked for this alone: each adopts at
its next bake, with the before/after capture of the hidden cogs' ground that D-238 asked for (out02: the crystal keeps
its shade until the end and loses it after).

WHY: flipping the default now would take Escaton's Crystal's shade for the whole of MM8 (`out02_sheet.jpg`) to fix a
state seen only after the end; that is a regression the user's rule forbids. A key that only Xeen sets is the honest
interim, cheaper to undo than the other way, and item 2 removes the reason for it, so no world keeps a different rule.

WHO ACTS: A1 (remove the key and its README paragraph when item 2 lands); nobody now.

REVERSIBLE: yes (a profile key; no installed MM6-MM8 file changed). Confidence 85 %.

## Item 2: land shade lost while the model stands

**DECISION: a second land-shade state per hide group, switched by the game at the event (engine work in the shared
outdoor lighting). Until it lands, accept today's installed bakes (no shade before the event). No keep-casting list,
no per-cog choice by time.**

The work, in one lane:
- **Bake** (`bake_outdoor.py`, `bake_assets.py`): a hide group is the cogs one event of the map's script hides together
  (`event_hidden_cogs` grows to read event bodies: D2 has two groups, west 1+2 and east 4+5; D6 has Alamar 7-14+25 and
  the archers' camp 29-31). The terrain page (sun, sky, sun_direct) and the probes bake once with every face that
  stands at load (the pre-RQ-4 base), and again per group with that group left out (about 14 s of GPU per terrain pass
  set on these maps, from W1's logs). The texels that differ, cut to the group's footprint rectangle (dilated by the
  bake margin and the sky term's reach, with a stated threshold), go into a sidecar beside the `.lighting`, tied to it
  by its content hash the way `<map>.lamps` is (`FORMAT.md` gets the section). Groups whose rectangles overlap: bake
  their combined state too, or fail naming them; never a silent sum. The recipe records the groups.
- **Runtime** (`game/outdoor`, `OutdoorLightingDataLoader` beside `loadLamps`, `OutdoorRenderer`): at map load and
  whenever `outdoorSurfaceVisualRevision` changes, a group is applied when its faces are hidden
  (`outdoorFaceHiddenByEventRuntime`); the three terrain pages are composed from the base plus the applied patches on
  the CPU (`atlasPages` already holds them; the direct page is decoded the same way as today) and their textures
  re-created (1024² at Xeen's profile, 4 MB per page, once per event: a fire or a finale, not a frame); probe values
  in the rectangles swap with them. No per-frame cost; a map with no sidecar draws exactly as today. Saves need
  nothing new: the face bits already persist in the map delta. Map Studio shows the load state (the base).
- **Checks:** a unit test for the patch compose; a scenario on D2 (burn the west fort: the fort yard keeps its shade
  before, no pit after, east fort untouched); `check_faces.py` `staged.shade` accepts a hidden cog only when the
  recipe records its group's state.
- **Then** re-bake the Xeen maps whose scripts hide cogs (D1, D2, D3, D5, D6, X3, X4, X5, X6, X7), retire the key
  (item 1), update the outdoor README.

WHY: the pictures show two failures, one on each side of the event, and only a second state removes both. A
keep-casting list (W1's "small change") or a per-cog choice by time bakes one state wrong by design: on D6 it would
put a castle-sized dark field over the ruin in the endgame's first shot and for the rest of the game, which is D-238's
fault again behind a list (the user's rule: no hack that keeps stale state). Accepting forever leaves Castle Alamar,
Darkside's landmark, on an unshaded mesa for the whole campaign, and leaves MM6-MM8 with either the crystal's lost shade
or a stale one after the end. The second state is generic (any world, any script that hides a cog), costs seconds of
bake per group and nothing per frame, follows the `.lamps` sidecar's pattern, and is the only option that also lets
item 1's rule become every world's without an MM6-MM8 regression. The interim (no shade before the event) is the
milder of the two faults, so nothing is re-baked back while the lane works.

WHO ACTS: A1 (bake tool, sidecar format, runtime, unit test, D2 scenario; the C++ build under `cpp_build.lock` and
`tools/heavy.sh 24`); A6 (the Xeen re-bakes after it lands, `bake.lock`, `tools/heavy.sh 16`); A5 (`check_faces`
`staged.shade` against the recorded groups). MM6-MM8/Hesper maps: at their next bake, by whoever bakes them.

REVERSIBLE: yes (a sidecar the game ignores when absent; base pages are the pre-RQ-4 bytes). Confidence 75 % (the
pictures make the loss clear on D2 and D6; the uncertainty is whether the user rates a modest loss on two Xeen maps and
out02 worth a medium engine lane; if not, today's installed state is the fallback, not a keep list).

**SUMMARY ROW:** `| D-241 | 2026-12-01 | RQ-4's open items: event_hidden_land_shadows opt-in or default; land shade lost while the hidden model stands (D2 forts, D6 Castle Alamar) (decider) | changed: opt-in kept for now (MM6-MM8, Hesper bake as before; out02's crystal keeps its shade); a second land-shade state per hide group: the bake writes the pre-RQ-4 base plus per-group terrain/probe patches in a sidecar (as .lamps), the game composes the terrain pages when the group's faces are hidden (on surface revision and at load; no per-frame cost); then the Xeen hide maps re-bake and the key is retired, MM6-MM8/Hesper adopt at their next bake; no keep-casting list or per-cog time choice (they bake D-238's stale shade back, e.g. over Alamar's ruin after M33); until then the installed bakes stand | A1 (bake, sidecar, runtime, tests), A6 (re-bakes), A5 (check_faces) |`
