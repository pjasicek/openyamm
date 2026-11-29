# D-213: should Map Studio stop writing indoor faces nobody can see? (decider, 2026-11-27)

Asked by xeen-fb7-dungeon and xeen-fb7-review (PLAYER_FEEDBACK_20261127.md, "Follow-up round", their REQUEST lines).
The four cases: (1) a raised level's edge on its own room's wall, (2) the shared edge of two side-by-side levels, (3) a
flight's head face against the level or platform it climbs to, (4) a platform's underside on a level or platform top.

Evidence (read-only, scratch `output/xeen_fb/p8_decider3/`): `hidden_faces.py` (per BLV: drawn faces, back-to-back
contact pairs, faces wholly covered by opposite faces of their plane; `xeen.tsv`, `hesper.tsv`, `cal.tsv`,
`cal2.tsv`), `kept_cover.py` (the 92 kept indoor findings; `kept_cover.tsv`), `pair_cover.py`. They reuse
`tools/xeen/check_faces.py`'s plane and overlap code on `oymap export` of the built maps.

## Measurements

| Maps | Drawn faces | Contact pairs | Wholly covered faces | Share by count (median / max) | Share by area (median / max) |
|---|---|---|---|---|---|
| Xeen, 69 installed BLVs (67 have some) | 113,406 | 6,265 | 5,743 (side 4,638, underside 392, top 713) | 4.4 % / 16.8 % (FD-02) | 0.4 % / 17.4 % (FD-02) |
| Hesper hive d01–d14 (`output/hesper_hive/root`) | 103,957 | 4,061 | 5,791 (side 2,122, underside 1,865, top 1,804) | 5.2 % / 8.0 % | 1.7 % / 8.1 % |
| Studio MM6–MM8 calibration rebuilds (4 of 10 still export) | Darkmoor 4,186, Lincoln 2,548, Goblinwatch 2,418, Necromancer's Lab 1,349 | 183, 349, 148, 181 | 233, 296, 152, 174 | 5.6–12.9 % | 0.4–2.5 % |
| The same ten MM6–MM8 originals | 2,230–4,439 each | 0–7 (MM8 d20: 58) | 0–3 (d20: 42) | 0 % (d20 2.7 %) | 0 % |
| LoMM | nothing built (survey only, devdocs/lomm/README.md) | | | | |

("Wholly covered" counts both faces of a mutual pair and the room-shell pieces behind a block, so it is an upper bound
on what the rule below drops. The "top" faces are floors under a block's underside; they are kept, the underside goes.)

- **The rule ends almost all of them.** A static, opaque face wholly covered (≥ 99 % of its area) by opposite faces of
  its plane, none of them moving: on Xeen 5,539 of the 6,265 contact pairs (88 %) lose a face, on Hesper 3,823 of 4,061
  (94 %). Of the **92 kept indoor findings (79 lines)**, 80 end; the 12 that stay are partial covers (D7 joints 0.89 and
  0.96, FD-02 0.94 ×2, XD-01's crate backs on the loft front 0.86 ×2, XD-03 0.86) and faces of moving parts (XD-02's
  fall and boulders ×4, XD-09's pushed block).
- **No original MM6–MM8 dungeon has them**; the studio's rebuilds of the same maps have 5–13 % of their faces so: the
  originals' editors cut contacts. Dropping them moves the studio's output towards the originals.
- **What a player sees: nothing.** Each case lies between two solids or against the map's outside; the fb7-review
  sampled 25 poses at the pairs with no visible flicker. The game draws indoor faces from both sides, and the cover
  that stays is in the same plane, so the most a missed case could show is the cover's back instead of a flicker.
- **Frame time: no measurable cost.** Indoor faces are drawn in static per-texture batches (`IndoorRenderer.cpp`), so
  4–5 % more triangles in batches of a few thousand faces. Not measured in a run (I judged it not worth a run); no FPS
  gain is claimed.
- **Lighting bake: small, real.** Every drawn face gets a lightmap chart (16 units per texel). Hidden area is 0.4 %
  (Xeen median) to 17 % (FD-02) of the drawn area, and it costs that share of bake time and page area.
- **Collision, portals, picking: unchanged.** The face dropped is only reachable from inside a solid or from outside
  the map; the cover in the same plane stays, so walls, risers and floors keep their collision. Tops (floors) are
  never dropped. Sectors, portals and room shells do not change (shell faces are never dropped). A clicked block keeps
  its event on its visible faces, and a face no one can see cannot be clicked. `evt.SetFacetBit` and `evt.SetTexture`
  work by event id (cog), not by face index, and faces with a cog are left alone.
- **Light leaks: none.** The remaining cover is coplanar and solid, so the bake's occluders are as closed as before.
  The rule refuses cut-out, translucent and liquid faces as covers (the face behind would show through them), and
  faces that move or that an event hides.
- **Saved games: face indices do change.** Every face after a dropped one moves down, and the vertex list changes. The
  map's layout identity (`game/maps/MapLayoutIdentity`, SAVED_MAP_STATE_IDENTITY.md) hashes face vertex lists, so it
  changes, and the map's saved state (doors, chests, actors, items, face flags, map variables) is reset when the map is
  next entered. A party saved inside the map starts at its start point; party-level state is never touched. This is
  the same documented path every Xeen rebuild takes already (each round rebuilds a dozen maps). No migration and no
  `LayoutIdentityAlgorithm` bump. The per-face `.lighting` is re-baked by the rebuild's normal bake step
  (`stale_bakes`).
- **MM6–MM8 cannot regress.** The change is in `openyamm-studio/core/` (studio only, not the shared top-level `core/`
  or `game/`), and no MM6, MM7 or MM8 map in `assets_dev` is built by the studio (none has a `.studio.yml`). Only the
  ten calibration rebuilds change, and they are re-measured.

## DECISION

**Drop them in the studio: one generic rule, not the four cases one by one. A static, solid block's upright side or
underside is not built when opposite faces of its own plane wholly cover it. Faces only partly covered stay (no
clipping), and so do faces of moving parts. Each map gets the change at its next rebuild, with no sweep.**

1. **Tag (A1).** `openyamm-studio/core/GlbWriter.h` `GlbFace`: `bool solidContact = false;` ("an upright side or the
   underside of a solid block that may lie flush on another solid; not written into the file"). In
   `IndoorLowering.cpp`'s box emission loop (`for (const BoxObject &box : m_boxes)`, about lines 22360–22600), set it
   on the faces of the side loop (`addWallRectangle` and the raking `addFace`, not the leaning bank sides, which are
   walked) and of the `hasBottom` underside. Leave it false for tops/lids, for a box that is `unseen`, `passable`,
   `startsHidden`, a `plate`, a chest (`chestKind`, `addChestFaces`), has `cog > 0`, or is a mover (a `MECH_` node, a
   door or mechanism leaf). This covers levels, platforms, flight steps, pillars, beams, posts and prop boxes. Room
   shell faces (walls, floors, ceilings, recesses) are never tagged.
2. **Pass (A1).** `dropCoveredContactFaces` at the end of `lowerIndoorProject`, before `writeGlb` (a small file of
   its own, e.g. `core/ContactFaces.{h,cpp}`, reusing `Coplanar.cpp`'s `projectedOverlapArea` and its tolerances:
   normals opposite within about 0.05°, every point within 1 unit of the other's plane). A tagged face goes when the
   overlaps with its covers add up to at least its area less max(1, 0.001 × area) square units. A cover is any other
   drawn face facing the other way in that plane, except: a portal, a face of a node with `invisible` or `untouchable`
   flags, a face of a node that moves, a face with a cog, and a see-through, translucent (`translucency`) or liquid
   (`attributes`) face. Judge every face against the set from before the pass, so two tagged faces that cover each
   other both go: both lie between two solids. The build report gets one line: `contact faces not built: N (A sq
   units)`. There is no opt-out and no `migrated` flag, because nothing a player sees changes.
3. **Tests (A1).** `openyamm-studio/tests/` (CoreTests.cpp, or a ContactFaces test file registered like the others),
   small fixture projects:
   - Dropped: (1) a raised level against the room's wall loses only that edge face, and the wall stays whole; (2) two
     side-by-side levels of unequal heights: the lower one's shared face goes, the higher one's stays from floor to
     top; at equal heights both go; (3) a flight climbing to a level loses its head face, and the level's edge stays;
     (4) a platform on a level, and one on a platform, lose their undersides, and the tops below stay.
   - Kept: a side half on a wall and half free; a door leaf's bottom on its sill; a block on a floor under a cut-out
     cage bar (the bar is not a cover); a `visible: false` platform; a block hidden at start; a cover with a cog.
   - Unchanged: the same walkable floors (`WalkTests`), and the build's coplanar check gives the same findings.
4. **Proof before release (A1).** Build these to scratch with the old and new oymap: FD-02, DD-25, FD-04, XD-05 (the
   densest kept lines), Hesper d05, and MM6 Darkmoor. Show: fewer faces; `check_faces.py` without kept lines gives no
   new finding and loses at least the 80 counted above, summed over the Xeen maps; `oymap audit` gives no new error;
   every playtest passes; HUD-off captures at the fb7-review poses (`output/xeen_fb/p8_review/faces/shots/`) show no
   change. Then the ten MM6–MM8 calibration dungeons: `oymap compare` scores do not drop (any drop is investigated,
   per the "wrong shape that measures better" rule in the other direction). Release the oymap at the next numbered
   merge point.
5. **Rebuilds.** Each Xeen BLV gets it at its next rebuild through its lane's normal pipeline (regen, build, gates,
   install, bake), not now. A sweep would cost 69 rebuilds and their bakes and reset every map's saved state at once,
   with nothing for the player to see. Hesper: the orchestrator tells the Hesper integrator, whose maps get it at their
   next build with a studio binary built from this source. MM6–MM8 shipped maps: none affected.
6. **Kept lines (A1, with the pass).** `tools/xeen/check_faces.py --check` also prints the indoor kept lines (and
   `areas` slots) that matched nothing, as a note, not a failure. The lane that rebuilds a map deletes its unmatched
   lines from `check_faces.yml`. The 12 that stay keep their reasons. Once at least 40 BLVs have been rebuilt on the
   new oymap, re-measure how many findings `Rays.open_share` still drops. If it is near zero, remove that rule: the
   fb7-review named its weak point (70 drops rest on front-and-back rays counting as back).

## WHY

- The faces do no visible harm, but they cost in other ways. They are why 79 kept lines exist, each needing a
  sub-agent's ray test and captures, and ending at every rebuild that moves the face ("look at it again"). They are
  why `check_faces.py` carries a heuristic (`open_share`) that could one day hide a real flicker. They add up to 17 %
  of bake area on the worst map. Fixing this at the source, where the faces are written, follows the user's rule: one
  fix, every site of its kind, with a check (the new tests and the unmatched-line note).
- One general rule instead of four cases: the four cases are all "a solid's face flush on another solid", and the
  measure shows that rule ends 88–94 % of all contact pairs, including the generator-made ones (P3/P4 step blocks,
  P1, X9, DD-14's slab ends and rail feet, XD-17's house-door leaves) that the four cases miss. Special-casing levels,
  flights and platforms in four places of a 24k-line file would take more code and still leave those.
- Partial covers are not clipped: clipping a face to its uncovered part adds polygon cutting to every block. It would
  end only 7 more findings, and they are already kept with reasons. Room shell faces are never dropped, because they
  bound sectors, collision and the BSP. Tops are never dropped, because they are floors.
- Rejected: **keep everything**. That leaves the kept-line upkeep and the heuristic for as long as maps are rebuilt.
  Also rejected: **cut the level top under a platform**, as the room floor already is (`cutsFloor`). It would also
  remove the 713/1,804 covered tops, but it touches floor resolution for no gain once the underside is gone. And
  **rebuild all maps now**: there is nothing to see, and it would mean 69 bakes and 69 save resets.
- Precedents: D-171 (old pairs fixed at each map's next rebuild), the studio's own
  floor cut under platforms (`cutsFloor`), and `drop_overlaps` on outdoor taken models (check_faces.yml header).

## WHO ACTS

- **A1 (engine and Map Studio):** the tag, the pass, the tests, the proof builds, the calibration re-measure, the
  merge-point release, and the `check_faces.py` unmatched-line note. About 250–400 lines of C++ and tests plus the
  checks: half a lane session.
- **A7/A8 and every lane that rebuilds a BLV:** nothing extra beyond deleting their map's unmatched kept lines after
  the rebuild.
- **Orchestrator:** tells the Hesper integrator; after about 40 rebuilt BLVs, asks A1 for the `open_share`
  re-measure.

## REVERSIBLE

Yes: one pass in the studio, removed or gated by reverting it, and maps rebuild as before. Confidence 85 %. The
lower part is whether some static face the tag allows turns out to be visible through a cover the exclusions miss.
The proof captures and the unchanged `check_faces` gate are there to catch that before release.

## SUMMARY ROW

| D-213 | 2026-11-27 | Should Map Studio stop writing indoor faces nobody can see (levels' edges on walls, side-by-side levels, flight heads, platform undersides; most of the 79 kept check_faces lines) (decider) | Yes, by one generic rule in the studio: a static solid block's upright side or underside wholly covered by opposite opaque, non-moving faces of its plane is not built (`GlbFace.solidContact` tag in IndoorLowering's box loop + `dropCoveredContactFaces` before writeGlb; shell faces, tops, partial covers, movers, cogs, cut-out/translucent/liquid covers excluded). Measured: 5–13 % of studio BLV faces (Xeen 5,743 of 113,406; Hesper 5,791 of 103,957; originals ~0); ends 88 % of Xeen's 6,265 contact pairs and 80 of the 92 kept findings; no visible or collision change; bake area −0.4 % median, −17 % FD-02. Face indices change → map layout identity changes → that map's saved state resets at next entry (the standard rebuild path, no migration). Tests and a six-map proof before release; each map at its next rebuild, no sweep; check_faces prints unmatched kept lines for pruning | A1 (half a session); rebuilding lanes prune lines; orchestrator tells Hesper |
