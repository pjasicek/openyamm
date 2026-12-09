# Web of Worlds, planet 2: proposal brief (2026-12-04)

The user asked for a second Web of Worlds planet in the manner of Hesper, but not a Kreegan "dark" world. Three
proposals are drafted in parallel, then one winner is developed into a full concept page.

## The user's constraints

- Scope: 2-3 big outdoor maps (ODM), 10-15 dungeons (BLV). Built in Map Studio like Hesper.
- Difficulty like Hesper: for parties that finished a main story (MM6, MM7 or MM8), reached through the Web of Worlds.
- No friendly faction, no towns, shops or quest NPCs. The Lantern (the Ancient seeker AI follower) gives Directives
  that complete themselves. Small interactables are welcome, for example machinery that processes drops into
  permanent stat or skill gains.
- A new skill or item slot is optional and must not convolute the game; recommend for or against, with reasons.
- What matters most: atmosphere, setting, tile sets, dungeons, weather, skies, visual attractiveness, use of the
  engine's newer features, and a real "why" for the world and for the party being there.
- HoMM2/3/4 factions are a welcome anchor (Hesper was closest to Inferno).

## Facts to build on

- Every MM6, MM7, MM8, MM9, Xeen and Hesper monster is already a rigged 3D model; a new world can reuse bodies with
  new skins and tiers and adds a handful of new families (Hesper added about eight).
- Engine features available: sky presets with cloud bands and a world-state swap by QBit, weather (rain, snow, ash,
  wind, lightning), ground mist and coloured fog volumes, terrain materials and liquids, grass and meadow plants,
  surface materials (relief, metal, glass, glow), indoor baked lighting, pulsing lights, destructibles, rotating
  movers and ladders, cinematics and camera shake, actor scripting, energy shields, relations and modifiers,
  animated decorations, 3D projectiles, ambient sounds, translucent indoor faces, indoor open sky.
- Hesper's star chart already shows "Signal II · a frozen moon" with the line "A faint answer from far out on the
  web, beyond any gate the Ancients built." A proposal may honour, reinterpret or replace that hint.
- Canon: the Ancients seeded the worlds and linked them by the Web of Worlds; the Silence cut them off; VARN, CRON
  and XEEN are nacelles (flat experimental worlds carried in giant ships); Escaton (MM8) is a planeswalker sent to
  destroy Kreegan-tainted worlds; the MM7 good ending leads to Webstation Beta-5.

## Deliverables per proposal (folder `proposals/<key>/`)

1. `PROPOSAL.md` with these sections, about 1,800-2,600 words:
   Name and epithet · One-paragraph pitch · Why this world exists (canon used, invention marked as invention) ·
   Why the party goes and what they take home · The look (sky, light, ground, air, architecture, sound; palette of
   8-10 named hex colours) · Regions (each ODM: key colour, landmarks, terrain materials, sky, weather, outdoor
   encounters, a paragraph describing its top-down layout) · Dungeons (10-15 rows: name, region, size S/M/L, tileset,
   what happens, boss) · Tile sets (4-6 named sets and their materials) · Bestiary (each family: role, reused 3D body
   or new) · The interactable or mechanic (and the verdict on a new skill or slot) · Directives (10-18 one-liners) ·
   Finale and what changes in the world after it · Engine features used and any new engine work · Production notes
   (new creature families, props, risks) · Honest weaknesses.
2. `art/`: six concept paintings from Codex image generation, 1536x1024, as WebP (quality about 82) with the PNGs in
   `art/raw/`: arrival key art, two regions, one dungeon interior, a bestiary line-up, and the signature machine or
   the planet from space. A `STYLE.md` shared by the six.
3. A reply of at most 300 words: the name, the pitch in three sentences, strongest point, weakest point, file list.

Rules: write only inside the proposal folder; no git commands; no Meshy or other paid service; no game builds.
Codex runs go through `level_generation/creatures/claude_shared/codex_slot.sh` with
`-c model_reasoning_effort=medium`. Look at every image and regenerate an off-brief one once at most.
