# Triangle reduction, lead D's five characters (25 Dec 2026)

User, 25 Dec, after the repairs: "ok reduce tris, mainly lod1-lod3". Looks, clips and textures stay as they are: change nothing else.

**Install (user, 25 Dec, later): allowed after the reduction.** The lead installs, one character at a time, after approving its candidate. Workers put nothing into `assets_dev` or `assets_source`.

Read: [REDUCTION_BRIEF.md](REDUCTION_BRIEF.md) (what the game shows at which size, method, test, rules, disk space), the lessons in [REDUCTION_BATCH2.md](REDUCTION_BATCH2.md), your project's `README.md` and `HANDOFF.md`.
[REDUCTION_BATCH3.md](REDUCTION_BATCH3.md) is the same job of lead C; where this file is silent, its "Targets" rules hold.

## Now, triangles LOD0 / 1 / 2 / 3 (counted in `ready/`)

| Character | Body | Shadow | Held things |
|---|---|---|---|
| `mm7_m174` cleric | 11,732 / 4,795 / 2,249 / 1,299 | 1,599 / 1,249 / 849 / 499 | - |
| `mm6_mfp` cutpurse | 11,967 / 5,199 / 2,299 / 1,200 | 1,700 / 1,250 / 800 / 449 | knife 263, no LODs |
| `mm6_dwa1` dwarf | 11,927 / 4,887 / 2,199 / 1,300 | 1,600 / 1,250 / 850 / 500 | axe 940 / 460 / 256 / 132 |
| `mm6_bar1` swordswoman | 11,888 / 4,999 / 2,200 / 1,250 | 1,599 / 1,249 / 799 / 450 | sword 650, no LODs |
| `mm6_natm` cannibal | 11,990 / 4,895 / 2,242 / 1,189 | 1,600 / 1,250 / 849 / 499 | spear 336, buckler 352, no LODs |

## Targets

| Level | First candidate | Second, if the first is clean |
|---|---|---|
| LOD3 | 900 | 700 |
| LOD2 | 1,600 | 1,350 |
| LOD1 | 4,000 | 3,400 |
| Shadows | 1,200 / 1,000 / 600 / 350 | - |
| Axe LOD1 / 2 / 3 | 280 / 130 / 66 | - |
| Sword, spear, buckler, knife: new LOD1 / 2 / 3 | about 50 % / 25 % / 12 % of LOD0, outline and tip first | - |
| LOD0 | about 10 % less, one attempt | - |

- Order: LOD3, LOD2, LOD1, held things, shadows, LOD0 last.
- **The user asked for fewer triangles, so "kept" needs a picture of the fault that stopped it.** Judge at the size the game shows; a difference found only in the three times enlarged sheet does not stop a level. These do: a hole or see-through line,
  a lost or smeared face, a lost weapon tip or grip, a strap or belt that breaks up, a changed outline of head, hands or weapon, a jump at the level switch.
- If one part stops a level, give that part its triangles back and take them elsewhere (torso, skirt, sleeves, boots, hidden surface). At most three candidates per level.
- LOD0: only surface nobody sees and flat cloth or plate. Face, eyes, ears, hair outline, neck seam, hands, armholes, grip and everything that bends in the repaired clips stay exact. Under 8 % gain, or any visible difference in close-up: keep it.
- **Cloth must still move as repaired.** The weights of the new vertices come from LOD0. On each changed level run a hole test on all frames of all clips, and film the widest Attack, Cast, Running and Death frames. Look especially at: cleric: robe between the legs, right sleeve,
  collar, sun headgear; cutpurse: layers of the wrap, free corner, braid (LOD2/3 looks golden in Attack today: no worse), jewellery; dwarf: beard against chest and belt, helmet band, elbow; swordswoman: fur over plates, belt, armpit, scale pieces;
  cannibal: feather tips of the cape, loincloth, arm in the armpit, spear tassels.
- Clips, skeleton, sockets, bounds, variants on every level, LOD0's textures and the row patches stay as they are; far levels with their own textures may be unwrapped and baked again from LOD0. Prove it by a direct comparison of old and new file.

## Files and work

- First: copies of today's `ready/*.glb` with `sha256.txt` into `work/before_reduce/`. Work in `work/reduce/`, candidate at `work/reduce/<name>.glb`. **Leave `ready/` and `export/` alone until the lead approves:** the user's viewer loads `ready/`.
- In the game only through your project's private copy (`candidate.sh`, `private_game.sh`), never through `assets_dev`.
- Heavy jobs only through `heavy3.sh`, one at a time per worker; small ones may go through `on_server.sh`. The disk is 99 % full (62 GB free): one reused run folder for films, and delete your own frames as soon as the sheet is made (full literal paths, look first).
- Split slow checks by level or clip and run the parts together, own scripts in about a minute; leave no frames out.
- No git changes, no builds, no shared files, no other agents, no donor clip names in tracked files, no Meshy, no Codex.

## Report (one stop, then wait)

Table old and new per level (body, shadow, held things); what stopped each level, with its picture; difference numbers; gates as printed; proof that the rest is unchanged; candidate paths with sha256; one sheet per changed level (old left, new right, at the shown size and
enlarged; front, side, back, widest attack frame; every colour tier once); one picture of the level switches; what was not checked.

After the approval: candidate into `ready/` and `export/`, new sha256 and counts in `README.md` (also how the lighter levels are built, so that a rebuild does not bring the heavy ones back) and `HANDOFF.md`.

## Install (lead)

- Turns with lead C: a line before and after each install, nobody installs in between. Release session: free to install, but the five stay out of v3.30; it wants the list of changed files at the end.
- **Old clip names** (a mod that binds a missing clip no longer loads its maps): on the approved candidate, before the install, `claude_shared/add_clip_alias.py <in> <out> <clip> <old name>`:

| Model | Clip | also answers to |
|---|---|---|
| `mm7_m174` | Walking / Running | Walk2 / Jog |
| `mm6_mfp` | Walk2 / Jog | Walking / Running |
| `mm6_dwa1` | Walk2 / Run2 | Walking / Running |
| `mm6_bar1` | Jog | Running |
| `mm6_natm` | Walk2 / Jog | Walking / Running |

- The published mods Bloodmoon Isle, MM6 NPCs and The Exiles do not use these five (searched 25 Dec). Regression cases: `mm6_barbarian_…`, `mm6_peasant_m4_…`, `mm6_peasant_f3_…`, `mm6_dwarf_…`, run after the install; a build only if one must change, agreed with lead C.

## Private game copy: links, not 9.7 GB copies

- `private_game.sh` makes a full copy (9.7 GB, the disk has no reflinks). Make it with `cp -al` instead of `cp -r --reflink=auto` for the big files; then give `.yml`, `.txt`, `.lua` and the character's own files real copies.
- A linked file shares its content with `assets_dev`: never write into it. New temporary file, then rename over the old one.

- **Way back of an installed character:** `tools/install_model.py <name>_opus/work/before_install/source_<name>.glb --world <world> --name <name>.glb`, then its old rows from `before_install/actors.yml`. Do not copy the runtime file back: every normal game build (`OPENYAMM_COOK_ON_BUILD`) cooks all models and deletes textures that no source GLB names, so the old model's cooked textures may be gone.
- The same clean-up can hit an install that runs at the same time (it did, `mm7_m222`, 25 Dec 10:48): `install_leadd.sh` holds `cmake_build.lock`, waits for running builds and ends with `cooked_check.py` ("missing textures 0").
